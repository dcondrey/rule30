/* Per-width cost B_L(r) of the left period-two obligation (L1) on the zero-wall half-line.

   Zero-wall half-line: cells -1, -2, ...; Rule 30 s(t+1,-m) = s(t,-m-1) ^ (s(t,-m) | s(t,-m+1)),
   s(t,0) = 0.  Seed x_m = s(0,-m), width w: x_w = 1, x_m = 0 for m > w.
   (L1) at step k: s(2k+1,-1) = 1, equivalently s(2k,-2) != s(2k,-1).
   K(x) = min{k : s(2k+1,-1) = 0}.  S3: K(x) < infinity for every finite x.

   Exhaustive enumeration over the rho-prefix tree (halving lemma, r30-fhl-halving-theorem):
   anti-diagonal d = m + t holds the cells (t, -(d-t)), t = 0..d-1, and is computed from
   diagonals d-1, d-2 and the seed bit x_d as  a[0] = x_d,  a[t+1] = a[t] ^ (D1[t] | D2[t])
   (D2[d-2] is the wall, 0).  C_k = s(2k+1,-1) is the last bit (t = 2k+1) of diagonal 2k+2,
   and flipping x_d complements diagonal d, so at each level the bit x_(2k+2) keeping C_k = 1
   is unique.  A width-w seed passing the controllable phase is a tree node of level
   floor((w-1)/2) (bits x_1..x_(2j), C_0..C_(j-1) = 1) completed by the leftmost one and zeros.

   Conventions follow r-structure/theory-s3/scripts/hunt_s3.py: N_w = #width-w seeds with
   K >= ceil(w/2); free(w) = max K - ceil(w/2); profile n_f = #{K >= ceil(w/2) + f}.
   Hard-core variant K_hc5 = min(K, first k with s(2k,-4) = 1, first k ending five consecutive
   even times with s(2j,-1) = 1).

   usage: bl_census WMIN WMAX NTHREADS SPLIT > out.txt
     every width WMIN..WMAX (WMAX <= 120); SPLIT = tree level at which work is distributed. */
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define NWD 4                  /* 256-bit diagonals: K up to 126 */
#define MAXD (NWD * 64)
#define MAXF 64
typedef struct { uint64_t w[NWD]; } bits;

static int WMIN, WMAX, JMAX, SPLIT, NTH;

static inline int getb(const bits *b, int t) { return (b->w[t >> 6] >> (t & 63)) & 1; }

/* diagonal d from D1 = diag d-1, D2 = diag d-2 and seed bit x */
static inline void diag(bits *out, const bits *D1, const bits *D2, int d, int x) {
    /* b[t] = D1[t] | D2[t] for t = 0..d-2 ; D2 has cells t = 0..d-3, wall at t = d-2 is 0 */
    uint64_t par = (uint64_t)x;    /* running parity entering word */
    for (int q = 0; q < NWD; q++) {
        uint64_t b = D1->w[q] | D2->w[q];
        /* mask to t <= d-2 */
        int lo = q * 64;
        if (d - 2 < lo) b = 0;
        else if (d - 2 < lo + 63) b &= (d - 1 - lo >= 64) ? ~0ULL : ((1ULL << (d - 1 - lo)) - 1);
        /* a[t] = x ^ XOR_{s<t} b[s] : exclusive prefix xor */
        uint64_t p = b << 1;
        p ^= p << 1; p ^= p << 2; p ^= p << 4; p ^= p << 8; p ^= p << 16; p ^= p << 32;
        if (par) p = ~p;
        /* mask to t <= d-1 */
        if (d - 1 < lo) p = 0;
        else if (d - 1 < lo + 63) p &= ((1ULL << (d - lo)) - 1);
        out->w[q] = p;
        par ^= (uint64_t)__builtin_parityll(b);
    }
}

typedef struct {
    long long N[121];
    int maxK[121], maxKhc5[121];
    long long prof[121][MAXF];
    long long nmax[121];
    unsigned char arg[121][128];   /* one argmax seed per width, x_1..x_w */
    long long capped;
} stats;

static stats *ST;

static bits Dg[MAXD + 4];      /* per thread copies are made below */

typedef struct { int tid; int lo, hi; } job;

static void leaf(stats *S, bits *D, unsigned char *x, int w, int j, int hcfirst) {
    /* nodes: diagonals 1..2j valid, x_1..x_2j set. complete with x_(2j+1..) */
    int kc = (w + 1) / 2;                 /* ceil(w/2) */
    int d = 2 * j;
    int K = -1;
    for (;;) {
        d++;
        int xd = (d == w) ? 1 : 0;
        if (d >= MAXD - 1) { S->capped++; return; }
        diag(&D[d], &D[d - 1], &D[d - 2], d, xd);
        if (d % 2 == 0) {
            int k = (d - 2) / 2;
            if (!getb(&D[d], d - 1)) { K = k; break; }
        }
    }
    if (K < kc) return;
    /* hard-core: s(2k,-4) on diag 2k+4 at t = 2k; s(2k,-1) on diag 2k+1 at t = 2k */
    int need = 2 * K + 4;
    for (int dd = d + 1; dd <= need && dd < MAXD - 1; dd++) diag(&D[dd], &D[dd - 1], &D[dd - 2], dd, 0);
    int Kh = K;
    if (hcfirst < Kh) Kh = hcfirst;
    int run = 0;
    for (int k = 0; k < Kh; k++) {
        int c1 = getb(&D[2 * k + 1], 2 * k);
        run = c1 ? run + 1 : 0;
        if (getb(&D[2 * k + 4], 2 * k) || run >= 5) { Kh = k; break; }
    }
    S->N[w]++;
    int f = K - kc;
    for (int q = 0; q <= f && q < MAXF; q++) S->prof[w][q]++;
    if (K > S->maxK[w]) { S->maxK[w] = K; S->nmax[w] = 0; memcpy(S->arg[w], x, 128); S->arg[w][w] = 1; for (int m = w + 1; m < 128; m++) S->arg[w][m] = 0; }
    if (K == S->maxK[w]) S->nmax[w]++;
    if (Kh > S->maxKhc5[w]) S->maxKhc5[w] = Kh;
}

static void dfs(stats *S, bits *D, unsigned char *x, int j) {
    /* at level j: x_1..x_2j fixed, C_0..C_(j-1) = 1, diagonals 1..2j valid */
    for (int w = 2 * j + 1; w <= 2 * j + 2; w++) {
        if (w < WMIN || w > WMAX) continue;
        if (w == 2 * j + 1) { x[2 * j + 1] = 1; leaf(S, D, x, w, j, 1 << 30); }
        else {
            for (int b = 0; b < 2; b++) { x[2 * j + 1] = b; x[2 * j + 2] = 1;
                /* leaf builds diag 2j+1 with x_(2j+1)=b: handled by writing seed bit through x */
                int d = 2 * j + 1;
                diag(&D[d], &D[d - 1], &D[d - 2], d, b);
                /* continue from level j with diag 2j+1 precomputed: emulate by a custom loop */
                int kc = (w + 1) / 2, K = -1, dd = d;
                for (;;) {
                    dd++;
                    if (dd >= MAXD - 1) { S->capped++; break; }
                    diag(&D[dd], &D[dd - 1], &D[dd - 2], dd, dd == w ? 1 : 0);
                    if (dd % 2 == 0 && !getb(&D[dd], dd - 1)) { K = (dd - 2) / 2; break; }
                }
                if (K < kc) continue;
                int need = 2 * K + 4;
                for (int e = dd + 1; e <= need && e < MAXD - 1; e++) diag(&D[e], &D[e - 1], &D[e - 2], e, 0);
                int Kh = K, run = 0;
                for (int k = 0; k < Kh; k++) {
                    int c1 = getb(&D[2 * k + 1], 2 * k);
                    run = c1 ? run + 1 : 0;
                    if (getb(&D[2 * k + 4], 2 * k) || run >= 5) { Kh = k; break; }
                }
                S->N[w]++;
                int f = K - kc;
                for (int q = 0; q <= f && q < MAXF; q++) S->prof[w][q]++;
                if (K > S->maxK[w]) { S->maxK[w] = K; S->nmax[w] = 0; memset(S->arg[w], 0, 128); memcpy(S->arg[w], x, w + 1); }
                if (K == S->maxK[w]) S->nmax[w]++;
                if (Kh > S->maxKhc5[w]) S->maxKhc5[w] = Kh;
            }
        }
    }
    if (2 * j + 3 > WMAX) return;
    for (int b = 0; b < 2; b++) {
        int d = 2 * j + 1;
        x[d] = b;
        diag(&D[d], &D[d - 1], &D[d - 2], d, b);
        diag(&D[d + 1], &D[d], &D[d - 1], d + 1, 0);
        int keep = getb(&D[d + 1], d);
        if (!keep) { for (int q = 0; q < NWD; q++) D[d + 1].w[q] = ~D[d + 1].w[q];
                     /* re-mask beyond t = d */
                     for (int q = 0; q < NWD; q++) { int lo = q * 64; if (d < lo) D[d + 1].w[q] = 0; else if (d < lo + 63) D[d + 1].w[q] &= ((1ULL << (d + 1 - lo)) - 1); } }
        x[d + 1] = keep ? 0 : 1;
        dfs(S, D, x, j + 1);
    }
}

/* enumerate the 2^SPLIT nodes at level SPLIT; thread tid takes nodes with index % NTH == tid */
static void *worker(void *arg) {
    int tid = *(int *)arg;
    stats *S = &ST[tid];
    bits *D = calloc(MAXD + 4, sizeof(bits));
    unsigned char x[130];
    long long nn = 1LL << SPLIT;
    for (long long idx = tid; idx < nn; idx += NTH) {
        memset(D, 0, (MAXD + 4) * sizeof(bits));
        memset(x, 0, sizeof x);
        int ok = 1;
        for (int j = 0; j < SPLIT; j++) {
            int b = (idx >> j) & 1, d = 2 * j + 1;
            x[d] = b;
            diag(&D[d], &D[d - 1], d >= 2 ? &D[d - 2] : &D[0], d, b);
            diag(&D[d + 1], &D[d], &D[d - 1], d + 1, 0);
            int keep = getb(&D[d + 1], d);
            if (!keep) { for (int q = 0; q < NWD; q++) D[d + 1].w[q] = ~D[d + 1].w[q];
                         for (int q = 0; q < NWD; q++) { int lo = q * 64; if (d < lo) D[d + 1].w[q] = 0; else if (d < lo + 63) D[d + 1].w[q] &= ((1ULL << (d + 1 - lo)) - 1); } }
            x[d + 1] = keep ? 0 : 1;
        }
        (void)ok;
        dfs(S, D, x, SPLIT);
    }
    free(D);
    return NULL;
}

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: bl_census WMIN WMAX NTHREADS SPLIT\n"); return 2; }
    WMIN = atoi(argv[1]); WMAX = atoi(argv[2]); NTH = atoi(argv[3]); SPLIT = atoi(argv[4]);
    if (WMAX > 120 || WMIN < 2 * SPLIT + 1) { fprintf(stderr, "need WMAX <= 120 and WMIN >= 2*SPLIT+1\n"); return 2; }
    ST = calloc(NTH, sizeof(stats));
    pthread_t th[256]; int ids[256];
    for (int i = 0; i < NTH; i++) { ids[i] = i; pthread_create(&th[i], NULL, worker, &ids[i]); }
    for (int i = 0; i < NTH; i++) pthread_join(th[i], NULL);
    long long capped = 0;
    for (int i = 0; i < NTH; i++) capped += ST[i].capped;
    for (int w = WMIN; w <= WMAX; w++) {
        long long N = 0, nmax = 0; int mK = -1, mKh = -1, a = -1;
        for (int i = 0; i < NTH; i++) {
            N += ST[i].N[w];
            if (ST[i].maxK[w] > mK) { mK = ST[i].maxK[w]; a = i; }
            if (ST[i].maxKhc5[w] > mKh) mKh = ST[i].maxKhc5[w];
        }
        for (int i = 0; i < NTH; i++) if (ST[i].maxK[w] == mK) nmax += ST[i].nmax[w];
        int kc = (w + 1) / 2;
        printf("w=%d N=%lld maxK=%d free=%d K-w=%d nmax=%lld maxKhc5=%d free_hc5=%d argmax=", w, N, mK, mK - kc, mK - w, nmax, mKh, mKh - kc);
        for (int m = w; m >= 1; m--) putchar('0' + ST[a].arg[w][m]);
        printf(" profile=");
        for (int q = 0; q < MAXF; q++) { long long s = 0; for (int i = 0; i < NTH; i++) s += ST[i].prof[w][q]; if (!s) break; printf("%s%lld", q ? "," : "", s); }
        printf("\n");
    }
    printf("capped=%lld\n", capped);
    return capped ? 1 : 0;
}
