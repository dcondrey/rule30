/* Exhaustive tape census of legal Z-frontiers of one initial length r.
 *
 * Every legal start (a_0=1, 2^(2r-1) starts) is evolved with the update of
 * panel/cert33.py direct_step, 64 starts per machine word, until it dies.
 * Output: one line per distinct full successful tape, "key count", where
 * key = (1<<N) | bits and bit t is the scalar emitted at update t.
 * A lifetime past MAXN updates aborts; a tape is never truncated.
 *
 * Build: cc -O3 -march=native -o tape_census tape_census.c -lpthread
 * Run:   ./tape_census r threads > tapes_r.txt
 */
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXN 63
#define MAXL (64 + MAXN + 2)

typedef struct { uint64_t *key, *cnt; uint64_t cap, used; } table;

static void tinit(table *t, uint64_t cap) {
    t->cap = cap; t->used = 0;
    t->key = calloc(cap, 8); t->cnt = calloc(cap, 8);
    if (!t->key || !t->cnt) { fprintf(stderr, "out of memory\n"); exit(2); }
}

static void tadd(table *t, uint64_t k, uint64_t c);

static void tgrow(table *t) {
    table n; tinit(&n, t->cap * 2);
    for (uint64_t i = 0; i < t->cap; i++) if (t->key[i]) tadd(&n, t->key[i], t->cnt[i]);
    free(t->key); free(t->cnt); *t = n;
}

static void tadd(table *t, uint64_t k, uint64_t c) {
    if (2 * (t->used + 1) > t->cap) tgrow(t);
    uint64_t h = (k * 0x9E3779B97F4A7C15ULL) & (t->cap - 1);
    while (t->key[h] && t->key[h] != k) h = (h + 1) & (t->cap - 1);
    if (!t->key[h]) { t->key[h] = k; t->used++; }
    t->cnt[h] += c;
}

static int R, THREADS;
static uint64_t NBLOCKS, NSTARTS;
static table TABLES[64];

static const uint64_t LANEBIT[6] = {
    0xAAAAAAAAAAAAAAAAULL, 0xCCCCCCCCCCCCCCCCULL, 0xF0F0F0F0F0F0F0F0ULL,
    0xFF00FF00FF00FF00ULL, 0xFFFF0000FFFF0000ULL, 0xFFFFFFFF00000000ULL};

/* Free bit f: f<r is b_f, f>=r is a_(f-r+1). Lane holds the low 6 bits of the start index. */
static uint64_t freebit(uint64_t blk, int f) {
    if (f < 6) return LANEBIT[f];
    return ((blk >> (f - 6)) & 1) ? ~0ULL : 0ULL;
}

static void *work(void *arg) {
    int id = (int)(intptr_t)arg;
    table *t = &TABLES[id];
    tinit(t, 1 << 16);
    uint64_t a[MAXL], b[MAXL], zs[MAXN + 1], al[MAXN + 1];
    int nfree = 2 * R - 1;
    uint64_t valid_all = NSTARTS >= 64 ? ~0ULL : ((1ULL << NSTARTS) - 1);
    for (uint64_t blk = id; blk < NBLOCKS; blk += THREADS) {
        a[0] = ~0ULL;
        for (int f = 0; f < nfree; f++) {
            uint64_t w = freebit(blk, f);
            if (f < R) b[f] = w; else a[f - R + 1] = w;
        }
        int L = R, T = 0;
        uint64_t alive = valid_all;
        for (;;) {
            uint64_t u = 0, v = 0, pa = 0;
            for (int k = 0; k < L; k++) {
                v ^= pa | b[k];
                u ^= v | a[k];
                pa = a[k];
                a[k] = u;
                b[k] = v;
            }
            a[L] = ~0ULL;
            b[L] = ~v;
            L++;
            alive &= ~(u ^ v);
            if (!alive) break;
            if (T >= MAXN) { fprintf(stderr, "lifetime exceeds %d at r=%d block %llu\n", MAXN, R, (unsigned long long)blk); exit(3); }
            zs[T] = v; al[T] = alive; T++;
        }
        for (int lane = 0; lane < 64; lane++) {
            if (!((valid_all >> lane) & 1)) continue;
            uint64_t bits = 0; int n = 0;
            while (n < T && ((al[n] >> lane) & 1)) { bits |= ((zs[n] >> lane) & 1) << n; n++; }
            tadd(t, (1ULL << n) | bits, 1);
        }
    }
    return NULL;
}

int main(int argc, char **argv) {
    if (argc != 3) { fprintf(stderr, "usage: %s r threads\n", argv[0]); return 1; }
    R = atoi(argv[1]); THREADS = atoi(argv[2]);
    if (R < 1 || R > 20 || THREADS < 1 || THREADS > 64) { fprintf(stderr, "bad arguments\n"); return 1; }
    NSTARTS = 1ULL << (2 * R - 1);
    NBLOCKS = NSTARTS >= 64 ? NSTARTS / 64 : 1;
    pthread_t th[64];
    for (int i = 0; i < THREADS; i++) pthread_create(&th[i], NULL, work, (void *)(intptr_t)i);
    for (int i = 0; i < THREADS; i++) pthread_join(th[i], NULL);
    for (int i = 1; i < THREADS; i++)
        for (uint64_t j = 0; j < TABLES[i].cap; j++)
            if (TABLES[i].key[j]) tadd(&TABLES[0], TABLES[i].key[j], TABLES[i].cnt[j]);
    uint64_t total = 0;
    for (uint64_t j = 0; j < TABLES[0].cap; j++)
        if (TABLES[0].key[j]) { total += TABLES[0].cnt[j]; printf("%llx %llu\n", (unsigned long long)TABLES[0].key[j], (unsigned long long)TABLES[0].cnt[j]); }
    if (total != NSTARTS) { fprintf(stderr, "count mismatch %llu != %llu\n", (unsigned long long)total, (unsigned long long)NSTARTS); return 4; }
    fprintf(stderr, "r=%d starts=%llu distinct=%llu\n", R, (unsigned long long)NSTARTS, (unsigned long long)TABLES[0].used);
    return 0;
}
