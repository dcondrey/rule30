/*
 * Exhaustive same-orbit census for every nonzero row with support in [-W,W]
 * and every period p <= P, bit-sliced over 64 rows per machine word.
 *
 * For each row y and period p it finds a_p(y) = min{t : c_t != c_(t+p)} with
 * c_t = F^t(y)_0, searching t+p <= N.  A row with no violation through N is
 * reported as UNRESOLVED (a candidate counterexample or a planted control).
 *
 * usage: all_periods_census RULE W P N PB THREADS BLOCKFILE
 *   PB: per-block maxima of a_p are written to BLOCKFILE for p <= PB
 *       (block = c_0..c_(p-1), bit t = c_t).
 */
#include <inttypes.h>
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXP 256
#define MAXPB 16
#define MAXEX 8

static int RULE, W, P, N, PB, THREADS;
static uint64_t NBATCH, NSEEDS;

typedef struct {
    int amax[MAXP + 1];
    uint64_t amax_seed[MAXP + 1];
    int anc[MAXP + 1]; /* nonconstant first block only; -1 if none */
    uint64_t anc_seed[MAXP + 1];
    uint64_t unresolved[MAXP + 1];
    uint64_t unres_ex[MAXP + 1][MAXEX];
    int8_t *blockmax[MAXPB + 1];
    uint64_t hist[MAXP + 1][MAXP * 2 + 2]; /* first-violation time counts */
    uint64_t lo, hi;
} Stats;

static inline uint64_t eca(uint64_t l, uint64_t c, uint64_t r) {
    if (RULE == 30) return l ^ (c | r);
    uint64_t out = 0;
    for (int n = 0; n < 8; n++) {
        if (!(RULE >> n & 1)) continue;
        uint64_t m = ((n & 4) ? l : ~l) & ((n & 2) ? c : ~c) & ((n & 1) ? r : ~r);
        out |= m;
    }
    return out;
}

static const uint64_t LANE[6] = {
    0xAAAAAAAAAAAAAAAAULL, 0xCCCCCCCCCCCCCCCCULL, 0xF0F0F0F0F0F0F0F0ULL,
    0xFF00FF00FF00FF00ULL, 0xFFFF0000FFFF0000ULL, 0xFFFFFFFF00000000ULL};

static void *worker(void *arg) {
    Stats *S = (Stats *)arg;
    int off = W + N + 2, len = 2 * off + 1;
    uint64_t *a = calloc(len, 8), *b = calloc(len, 8), *c = calloc(N + 1, 8);
    int width = 2 * W + 1;
    for (uint64_t batch = S->lo; batch < S->hi; batch++) {
        memset(a, 0, len * 8);
        memset(b, 0, len * 8);
        for (int i = 0; i < width; i++) {
            uint64_t v = i < 6 ? LANE[i] : (((batch >> (i - 6)) & 1) ? ~0ULL : 0);
            a[off + i - W] = v;
        }
        uint64_t valid = 0;
        for (int j = 0; j < 64; j++) {
            uint64_t s = batch * 64 + j;
            if (s != 0 && s < NSEEDS) valid |= 1ULL << j;
        }
        if (!valid) continue;
        uint64_t *cur = a, *nxt = b;
        c[0] = cur[off];
        for (int t = 0; t < N; t++) {
            int R = W + t + 1 < N - t - 1 ? W + t + 1 : N - t - 1;
            for (int x = -R; x <= R; x++)
                nxt[off + x] = eca(cur[off + x - 1], cur[off + x], cur[off + x + 1]);
            uint64_t *tmp = cur; cur = nxt; nxt = tmp;
            c[t + 1] = cur[off];
        }
        uint32_t lanebits[64];
        int nb = PB < N + 1 ? PB : N + 1;
        for (int j = 0; j < 64; j++) {
            uint32_t v = 0;
            for (int t = 0; t < nb; t++) v |= (uint32_t)((c[t] >> j) & 1) << t;
            lanebits[j] = v;
        }
        for (int p = 1; p <= P && p <= N; p++) {
            uint64_t alive = valid, orb = 0, andb = ~0ULL;
            for (int t = 0; t < p; t++) { orb |= c[t]; andb &= c[t]; }
            uint64_t nonconst = orb & ~andb;
            for (int t = 0; t + p <= N && alive; t++) {
                uint64_t nw = alive & (c[t] ^ c[t + p]);
                if (!nw) continue;
                alive &= ~nw;
                S->hist[p][t] += (uint64_t)__builtin_popcountll(nw);
                if (t > S->amax[p]) {
                    S->amax[p] = t;
                    S->amax_seed[p] = batch * 64 + __builtin_ctzll(nw);
                }
                uint64_t nn = nw & nonconst;
                if (nn && t > S->anc[p]) {
                    S->anc[p] = t;
                    S->anc_seed[p] = batch * 64 + __builtin_ctzll(nn);
                }
                if (p <= PB) {
                    uint32_t bm = (1u << p) - 1;
                    for (uint64_t m = nw; m; m &= m - 1) {
                        int j = __builtin_ctzll(m);
                        int8_t *slot = &S->blockmax[p][lanebits[j] & bm];
                        if (t > *slot) *slot = (int8_t)(t > 127 ? 127 : t);
                    }
                }
            }
            for (uint64_t m = alive; m; m &= m - 1) {
                if (S->unresolved[p] < MAXEX)
                    S->unres_ex[p][S->unresolved[p]] = batch * 64 + __builtin_ctzll(m);
                S->unresolved[p]++;
            }
        }
    }
    free(a); free(b); free(c);
    return NULL;
}

static void print_seed(uint64_t s) {
    printf("[");
    int first = 1;
    for (int i = 0; i < 2 * W + 1; i++)
        if (s >> i & 1) { printf(first ? "%d" : ",%d", i - W); first = 0; }
    printf("]");
}

int main(int argc, char **argv) {
    if (argc != 8) { fprintf(stderr, "usage: RULE W P N PB THREADS BLOCKFILE\n"); return 2; }
    RULE = atoi(argv[1]); W = atoi(argv[2]); P = atoi(argv[3]); N = atoi(argv[4]);
    PB = atoi(argv[5]); THREADS = atoi(argv[6]);
    if (RULE < 0 || RULE > 255 || (RULE & 1) || W < 0 || W > 28 || P < 1 || P > MAXP ||
        N < P || PB < 0 || PB > MAXPB || THREADS < 1 || THREADS > 64) {
        fprintf(stderr, "bad arguments\n"); return 2;
    }
    NSEEDS = 1ULL << (2 * W + 1);
    NBATCH = NSEEDS <= 64 ? 1 : NSEEDS / 64;
    Stats *st = calloc(THREADS, sizeof(Stats));
    pthread_t th[64];
    for (int k = 0; k < THREADS; k++) {
        for (int p = 0; p <= MAXP; p++) { st[k].amax[p] = -1; st[k].anc[p] = -1; }
        for (int p = 1; p <= PB; p++) {
            st[k].blockmax[p] = malloc((size_t)1 << p);
            memset(st[k].blockmax[p], -1, (size_t)1 << p);
        }
        st[k].lo = NBATCH * k / THREADS;
        st[k].hi = NBATCH * (k + 1) / THREADS;
        pthread_create(&th[k], NULL, worker, &st[k]);
    }
    for (int k = 0; k < THREADS; k++) pthread_join(th[k], NULL);
    Stats *T = &st[0];
    for (int k = 1; k < THREADS; k++) {
        for (int p = 1; p <= P; p++) {
            if (st[k].amax[p] > T->amax[p]) { T->amax[p] = st[k].amax[p]; T->amax_seed[p] = st[k].amax_seed[p]; }
            if (st[k].anc[p] > T->anc[p]) { T->anc[p] = st[k].anc[p]; T->anc_seed[p] = st[k].anc_seed[p]; }
            uint64_t have = T->unresolved[p] < MAXEX ? T->unresolved[p] : MAXEX;
            uint64_t add = st[k].unresolved[p] < MAXEX ? st[k].unresolved[p] : MAXEX;
            for (uint64_t e = 0; e < add && have < MAXEX; e++) T->unres_ex[p][have++] = st[k].unres_ex[p][e];
            T->unresolved[p] += st[k].unresolved[p];
        }
        for (int p = 1; p <= PB; p++)
            for (uint32_t v = 0; v < (1u << p); v++)
                if (st[k].blockmax[p][v] > T->blockmax[p][v]) T->blockmax[p][v] = st[k].blockmax[p][v];
        for (int p = 1; p <= P; p++)
            for (int t = 0; t + p <= N; t++) T->hist[p][t] += st[k].hist[p][t];
    }
    printf("{\"rule\":%d,\"W\":%d,\"P\":%d,\"N\":%d,\"rows\":%" PRIu64 ",\"periods\":[\n", RULE, W, P, N, NSEEDS - 1);
    for (int p = 1; p <= P; p++) {
        printf("{\"p\":%d,\"A\":%d,\"A_row\":", p, T->amax[p]);
        print_seed(T->amax_seed[p]);
        printf(",\"A_nonconst\":%d,\"A_nonconst_row\":", T->anc[p]);
        if (T->anc[p] >= 0) print_seed(T->anc_seed[p]); else printf("null");
        printf(",\"unresolved\":%" PRIu64 ",\"unresolved_examples\":[", T->unresolved[p]);
        uint64_t shown = T->unresolved[p] < MAXEX ? T->unresolved[p] : MAXEX;
        for (uint64_t e = 0; e < shown; e++) { if (e) printf(","); print_seed(T->unres_ex[p][e]); }
        printf("],\"hist\":[");
        for (int t = 0; t + p <= N; t++) printf(t ? ",%" PRIu64 : "%" PRIu64, T->hist[p][t]);
        printf("]}%s\n", p < P ? "," : "");
    }
    printf("]}\n");
    FILE *bf = fopen(argv[7], "w");
    if (!bf) { perror(argv[7]); return 1; }
    for (int p = 1; p <= PB; p++)
        for (uint32_t v = 0; v < (1u << p); v++)
            fprintf(bf, "%d %u %d\n", p, v, T->blockmax[p][v]);
    fclose(bf);
    return 0;
}
