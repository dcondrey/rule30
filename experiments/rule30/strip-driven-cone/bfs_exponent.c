/* Lemma-S strips of period exponent at most E over every seed width, and their exact 0001 last events: the
 * enumeration of bfs_exponent.py / bfs_exponent_int.py in C, for R_7 (143 million strips), where a Python
 * visited set no longer fits in memory.
 *
 * State (d_k, d_(k-1)) of the diagonal cascade d_k(t+1) = d_k(t) ^ (d_(k-1)(t) | d_(k-2)(t)), d_0 = 1, d_(-1) = 0,
 * each diagonal stored as its W = 2^E-bit expansion (every period divides W).  Successor with seed bit b:
 * s = A | B, prefix XOR of s by shift doubling, d = b ^ (prefix XOR shifted by one); its minimal period is 2L
 * (L = max parent period) when s has odd weight over L, else the period of s, found by halving; a successor whose
 * period would exceed W is not generated.  States are appended to one array in BFS order (each level a contiguous
 * range, so a state's index gives its least seed width) with a parent index, and deduplicated through an
 * open-addressing hash index.  Every transition is checked for a period decrease (the count is printed).
 * Then every strip's cone is driven under the 0001 drive until family entry under the window condition of
 * Lemma E, exactly as in bfs_exponent.py (cells 1..t at time t from the strip and the drive; event = 0111 in
 * cells 1..4 at a block boundary; entry = D^m Z or 0 D^m Z fits in the available cells), on NT threads.
 *
 * Output: one line per exponent to stdout, the per-exponent extremal strips as JSON to <out>_args.json, and a
 * per-state binary record file <out>.bin (uint16 width, uint8 exponent, int16 last, int16 entry, uint16 events,
 * in state order) for bfs_exponent_post.py to aggregate.
 *
 * Build: cc -O2 -o bfs_exponent bfs_exponent.c -lpthread
 * Usage: ./bfs_exponent E NT BLOCKS LOG2_TABLE out_prefix
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <pthread.h>
#include <time.h>
#include "zs_table.h"

typedef unsigned __int128 u128;
typedef struct { u128 A, B; } state_t;

static int E, W, NT, BLOCKS, T;
static u128 MW;
static state_t *S;            /* states in BFS order */
static uint32_t *PAR;         /* parent index */
static uint64_t NS, CAP;      /* number of states, capacity */
static uint32_t *H;           /* hash index: 0 empty, else state index + 1 */
static uint64_t HMASK;
static unsigned char ZSET[1 << LZ];

static inline int pop128(u128 x) { return __builtin_popcountll((uint64_t)x) + __builtin_popcountll((uint64_t)(x >> 64)); }
static inline u128 lowmask(int n) { return n >= 128 ? MW : (((u128)1 << n) - 1); }
static inline int period(u128 d, int P) {
    while (P > 1) { int h = P >> 1; u128 m = lowmask(h); if ((d & m) != ((d >> h) & m)) break; P = h; }
    return P;
}
static inline int successor(u128 A, u128 B, int pa, int pb, int bit, u128 *dout, int *pout) {
    int L = pa > pb ? pa : pb;
    u128 s = A | B;
    int sigma = pop128(s & lowmask(L)) & 1;
    if (sigma && L == W) return 0;
    u128 px = s;
    for (int sh = 1; sh < W; sh <<= 1) px ^= (px << sh) & MW;
    u128 d = ((px << 1) & MW) ^ (bit ? MW : 0);
    *pout = period(d, sigma ? 2 * L : L); *dout = d; return 1;
}
static inline uint64_t hash_state(u128 A, u128 B) {
    uint64_t h = 0x9E3779B97F4A7C15ull;
    uint64_t w[4] = { (uint64_t)A, (uint64_t)(A >> 64), (uint64_t)B, (uint64_t)(B >> 64) };
    for (int i = 0; i < 4; i++) { h ^= w[i] + 0x9E3779B97F4A7C15ull + (h << 6) + (h >> 2); h *= 0xBF58476D1CE4E5B9ull; h ^= h >> 31; }
    return h;
}
/* insert (A, B) if absent; returns 1 if inserted */
static int insert(u128 A, u128 B, uint32_t parent) {
    uint64_t i = hash_state(A, B) & HMASK;
    for (;;) {
        uint32_t v = H[i];
        if (v == 0) {
            if (NS >= CAP) { fprintf(stderr, "capacity %llu exceeded\n", (unsigned long long)CAP); exit(2); }
            S[NS].A = A; S[NS].B = B; PAR[NS] = parent; H[i] = (uint32_t)(NS + 1); NS++;
            return 1;
        }
        if (S[v - 1].A == A && S[v - 1].B == B) return 0;
        i = (i + 1) & HMASK;
    }
}

/* ---- cone ---- */
#define MAXWORDS 130
static inline int getbits(const uint64_t *r, int off, int n) {   /* n <= 15 bits of r starting at bit off */
    int w = off >> 6, b = off & 63;
    uint64_t v = r[w] >> b;
    if (b + n > 64) v |= r[w + 1] << (64 - b);
    return (int)(v & ((1u << n) - 1));
}
static int member(const uint64_t *row, int avail) {
    for (int pre0 = 0; pre0 < 2; pre0++) {
        if (pre0 && (row[0] & 1)) continue;
        int m = 0;
        while (LZ + 7 * m + pre0 + 4 <= avail) {
            int off = pre0 + 7 * m;
            if (ZSET[getbits(row, off, LZ)]) return m;
            if (getbits(row, off, 7) != DPAT) break;
            m++;
        }
    }
    return -1;
}
static void cone(u128 A, u128 B, int16_t *last, int16_t *entry, uint16_t *nev) {
    uint64_t row[MAXWORDS], nxt[MAXWORDS];
    memset(row, 0, sizeof row);
    row[0] = (uint64_t)(A & 1) | ((uint64_t)(B & 1) << 1);
    int lst = -1, ev = 0, wm = W - 1;
    static const int drive[4] = {0, 0, 0, 1};
    for (int t = 1; t <= T; t++) {
        int nw = (t + 2) / 64 + 1;                 /* words holding bits 0 .. t+1 */
        int c = drive[(t - 1) & 3];
        /* nxt = ((row << 1) | c) ^ (row | (row >> 1)), bits above t-1 cleared */
        uint64_t carry = (uint64_t)c;
        for (int i = 0; i < nw; i++) {
            uint64_t sl = (row[i] << 1) | carry; carry = row[i] >> 63;
            uint64_t sr = (row[i] >> 1) | (i + 1 < nw ? row[i + 1] << 63 : 0);
            nxt[i] = sl ^ (row[i] | sr);
        }
        /* keep bits 0..t-1, then set bit t = A(t mod W), bit t+1 = B(t mod W) */
        int tw = t >> 6, tb = t & 63;
        for (int i = tw + 1; i < nw; i++) nxt[i] = 0;
        nxt[tw] &= (tb == 0) ? 0 : ((~0ull) >> (64 - tb));
        int tm = t & wm;
        if ((A >> tm) & 1) nxt[tw] |= 1ull << tb;
        if ((B >> tm) & 1) { int t1 = t + 1; nxt[t1 >> 6] |= 1ull << (t1 & 63); }
        memcpy(row, nxt, nw * sizeof(uint64_t));
        if ((t & 3) == 0) {
            if ((row[0] & 15) == 0xE) { lst = t / 4; ev++; }
            if (member(row, t + 2) >= 0) { *last = (int16_t)lst; *entry = (int16_t)(t / 4); *nev = (uint16_t)ev; return; }
        }
    }
    *last = (int16_t)lst; *entry = -1; *nev = (uint16_t)ev;
}

typedef struct { int id; int16_t *last, *entry; uint16_t *nev; } job_t;
static void *worker(void *arg) {
    job_t *j = (job_t *)arg;
    for (uint64_t i = j->id; i < NS; i += NT) cone(S[i].A, S[i].B, &j->last[i], &j->entry[i], &j->nev[i]);
    return NULL;
}
static void bits_str(u128 x, int n, char *out) { for (int i = 0; i < n; i++) out[i] = ((x >> i) & 1) ? '1' : '0'; out[n] = 0; }

int main(int argc, char **argv) {
    if (argc < 6) { fprintf(stderr, "usage: %s E NT BLOCKS LOG2_TABLE out_prefix\n", argv[0]); return 1; }
    E = atoi(argv[1]); NT = atoi(argv[2]); BLOCKS = atoi(argv[3]); int lg = atoi(argv[4]); const char *out = argv[5];
    W = 1 << E; MW = (W == 128) ? ~(u128)0 : (((u128)1 << W) - 1); T = 4 * BLOCKS;
    if (T + 2 > 64 * (MAXWORDS - 2)) { fprintf(stderr, "BLOCKS too large\n"); return 1; }
    for (int i = 0; i < NZS; i++) ZSET[ZS[i]] = 1;
    HMASK = (1ull << lg) - 1; CAP = (uint64_t)((1ull << lg) * 0.6);
    H = calloc(1ull << lg, sizeof(uint32_t)); S = malloc(CAP * sizeof(state_t)); PAR = malloc(CAP * sizeof(uint32_t));
    if (!H || !S || !PAR) { fprintf(stderr, "allocation failed\n"); return 2; }
    clock_t t0 = clock();
    NS = 0; insert(MW, 0, 0);                      /* d_0 = 1, d_(-1) = 0 */
    uint64_t lo = 0, hi = 1, depth = 0, drops = 0; uint64_t *lvl = malloc(1 << 16); size_t nlvl = 0;
    lvl[nlvl++] = 0;
    while (lo < hi) {
        for (uint64_t i = lo; i < hi; i++) {
            u128 A = S[i].A, B = S[i].B; int pa = period(A, W), pb = period(B, W);
            for (int bit = 0; bit < 2; bit++) {
                u128 d; int p;
                if (!successor(A, B, pa, pb, bit, &d, &p)) continue;
                if (p < pa) drops++;
                insert(d, A, (uint32_t)i);
            }
        }
        lo = hi; hi = NS; depth++; lvl[nlvl++] = lo;
        if (depth % 100 == 0) fprintf(stderr, "  depth %llu: %llu total\n", (unsigned long long)depth, (unsigned long long)NS);
    }
    nlvl--;                                        /* last entry equals NS (empty level) */
    printf("E=%d: %llu reachable strips (periods <= %d), BFS %.1f s; max depth %zu; transitions with a period decrease: %llu\n",
           E, (unsigned long long)NS, W, (double)(clock() - t0) / CLOCKS_PER_SEC, nlvl - 1, (unsigned long long)drops);
    fflush(stdout);
    free(H);
    /* cones */
    int16_t *last = malloc(NS * sizeof(int16_t)), *entry = malloc(NS * sizeof(int16_t)); uint16_t *nev = malloc(NS * sizeof(uint16_t));
    pthread_t th[64]; job_t jobs[64]; struct timespec w0, w1; clock_gettime(CLOCK_MONOTONIC, &w0);
    for (int k = 0; k < NT; k++) { jobs[k].id = k; jobs[k].last = last; jobs[k].entry = entry; jobs[k].nev = nev; pthread_create(&th[k], NULL, worker, &jobs[k]); }
    for (int k = 0; k < NT; k++) pthread_join(th[k], NULL);
    clock_gettime(CLOCK_MONOTONIC, &w1);
    printf("  cones in %.0f s\n", (w1.tv_sec - w0.tv_sec) + 1e-9 * (w1.tv_nsec - w0.tv_nsec)); fflush(stdout);
    /* per-exponent summary and args */
    uint64_t strips[16] = {0}, never[16] = {0}; int maxlast[16], maxentry[16]; uint64_t arg[16];
    for (int e = 0; e < 16; e++) { maxlast[e] = -2; maxentry[e] = -2; arg[e] = 0; }
    uint16_t *width = malloc(NS * sizeof(uint16_t)); uint8_t *expo = malloc(NS * sizeof(uint8_t));
    { size_t L = 0; for (uint64_t i = 0; i < NS; i++) { while (L + 1 < nlvl && lvl[L + 1] <= i) L++; width[i] = (uint16_t)(L + 1); } }
    for (uint64_t i = 0; i < NS; i++) {
        int e = __builtin_ctz(period(S[i].A, W)); expo[i] = (uint8_t)e; strips[e]++;
        if (entry[i] < 0) never[e]++;
        if (last[i] > maxlast[e]) { maxlast[e] = last[i]; arg[e] = i; }
        if (entry[i] > maxentry[e]) maxentry[e] = entry[i];
    }
    char fn[1024]; snprintf(fn, sizeof fn, "%s_args.json", out); FILE *fa = fopen(fn, "w"); fprintf(fa, "{\n");
    int first = 1;
    for (int e = 0; e <= E; e++) {
        if (!strips[e]) continue;
        uint64_t i = arg[e]; int pa = period(S[i].A, W), pb = period(S[i].B, W);
        char sa[130], sb[130]; bits_str(S[i].A, pa, sa); bits_str(S[i].B, pb, sb);
        /* path: seed bits along the parent chain, d_(j+1)(0) = bit 0 of A at depth j+1 */
        int k = width[i] - 1; char *path = malloc(k + 1); path[k] = 0;
        for (uint64_t j = i, d = k; d > 0; d--) { path[d - 1] = (S[j].A & 1) ? '1' : '0'; j = PAR[j]; }
        printf("  exponent %d: %llu strips, never entered %llu, E(%d) = max last event %d (entry %d, width %d, A=%s B=%s), max entry over exponent %d\n",
               e, (unsigned long long)strips[e], (unsigned long long)never[e], e, maxlast[e], entry[i], width[i], sa, sb, maxentry[e]);
        fprintf(fa, "%s \"%d\": {\"strips\": %llu, \"never\": %llu, \"max_last\": %d, \"max_entry\": %d, \"arg\": {\"A\": \"%s\", \"B\": \"%s\", \"width\": %d, \"path\": \"%s\", \"entry\": %d, \"events\": %d}}",
                first ? "" : ",\n", e, (unsigned long long)strips[e], (unsigned long long)never[e], maxlast[e], maxentry[e], sa, sb, width[i], path, entry[i], nev[i]);
        first = 0; free(path);
    }
    fprintf(fa, "\n}\n"); fclose(fa); fflush(stdout);
    snprintf(fn, sizeof fn, "%s.bin", out); FILE *fb = fopen(fn, "wb");
    for (uint64_t i = 0; i < NS; i++) { fwrite(&width[i], 2, 1, fb); fwrite(&expo[i], 1, 1, fb); fwrite(&last[i], 2, 1, fb); fwrite(&entry[i], 2, 1, fb); fwrite(&nev[i], 2, 1, fb); }
    fclose(fb);
    printf("  wrote %s (%llu records of 9 bytes) and %s_args.json\n", fn, (unsigned long long)NS, out);
    return 0;
}
