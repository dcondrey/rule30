/* Rule 30 singleton to time N: checks Theorem A's run bounds and counting inequalities,
 * and checks the fiber/stripe formula for run lengths at every time T (second implementation).
 * Usage: theorem_a_check N   (N <= 2^20 tested). Output: summary lines on stdout,
 * centre column written to centre_N.bin (one byte per time) if argv[2] given. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int getbit(const uint64_t *r, long p) { return (int)((r[p >> 6] >> (p & 63)) & 1); }

static long fl_log2(long v) { long k = -1; while (v) { v >>= 1; k++; } return k; }

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: %s N [centre_out]\n", argv[0]); return 2; }
    long N = atol(argv[1]);
    long EXTRA = 4096; /* simulate past N so run lengths from T <= N are complete */
    long M = N + EXTRA;
    long off = M + 64;                  /* position i stored at bit i + off */
    long nbits = 2 * off + 64;
    long nw = (nbits >> 6) + 2;
    uint64_t *a = calloc(nw, 8), *b = calloc(nw, 8);
    unsigned char *c = malloc(M + 1);
    /* per-time stripe predictions (0 = not computed) */
    long *pred = calloc(M + 1, sizeof(long));
    long *mpos = calloc(M + 1, sizeof(long));
    if (!a || !b || !c || !pred || !mpos) { fprintf(stderr, "alloc\n"); return 1; }
    a[off >> 6] |= 1ULL << (off & 63);
    for (long t = 0; t <= M; t++) {
        c[t] = (unsigned char)getbit(a, off);
        if (t <= N) {
            /* support check: row at t lies in [-t, t] with both edges 1 */
            if (!getbit(a, off - t) || !getbit(a, off + t) ||
                (t + 1 <= M && (getbit(a, off - t - 1) || getbit(a, off + t + 1)))) {
                printf("SUPPORT-FAIL t=%ld\n", t); return 1;
            }
            if (c[t] == 0) {
                long m = 1; while (!getbit(a, off + m)) m++;
                mpos[t] = m;
                long j = 1;
                for (;; j++) {
                    int pj = (j < m) ? 0 : (j == m ? 1 : (int)(j & 1));
                    if (getbit(a, off - j) != pj) break;
                }
                pred[t] = j;
            } else {
                long j = 1;
                for (;; j++) {
                    int pj = (j % 2 == 0) ? 1 : 0;
                    if (getbit(a, off - j) != pj) break;
                }
                pred[t] = j;
            }
        }
        if (t == M) break;
        long lo = ((off - t - 2) >> 6) - 1, hi = ((off + t + 2) >> 6) + 1;
        if (lo < 0) lo = 0;
        if (hi > (long)nw - 1) hi = nw - 1;
        for (long w = lo; w <= hi; w++) {
            uint64_t x = a[w];
            uint64_t prev = w > 0 ? a[w - 1] : 0, next = w + 1 < (long)nw ? a[w + 1] : 0;
            uint64_t xl = (x << 1) | (prev >> 63);   /* bit p holds x[p-1] */
            uint64_t xr = (x >> 1) | (next << 63);   /* bit p holds x[p+1] */
            b[w] = xl ^ (x | xr);
        }
        uint64_t *tmp = a; a = b; b = tmp;
    }
    /* run length from each T (consecutive equal symbols starting at T) */
    long *run = malloc((M + 1) * sizeof(long));
    run[M] = 1;
    for (long t = M - 1; t >= 0; t--) run[t] = (c[t] == c[t + 1]) ? run[t + 1] + 1 : 1;
    long viol0 = 0, viol1 = 0, viol1sharp = 0, predbad = 0, cnt0 = 0, cnt1 = 0;
    long vN1 = 0, vN0 = 0, maxrun0 = 0, maxrun1 = 0, maxrun0T = -1, maxrun1T = -1;
    long slack0min = 1L << 60, slack1min = 1L << 60;
    long n1 = 0, n0 = 0;
    for (long T = 0; T <= N; T++) {
        if (c[T]) n1++; else n0++;
        if (T >= 1) {
            if (n1 < fl_log2(T + 4) - 1) vN1++;
            if (n0 < fl_log2(T + 6) - 2) vN0++;
        }
        if (run[T] > M - T - 2) { printf("RUN-TRUNCATED T=%ld\n", T); return 1; }
        if (pred[T] != run[T]) { if (predbad < 10) printf("PRED-MISMATCH T=%ld pred=%ld run=%ld\n", T, pred[T], run[T]); predbad++; }
        if (c[T] == 0) {
            cnt0++;
            long bound = 2 * ((T + 1) / 2) + 1; /* 2*ceil(T/2)+1 */
            if (run[T] > bound) viol0++;
            if (bound - run[T] < slack0min) slack0min = bound - run[T];
            if (run[T] > maxrun0) { maxrun0 = run[T]; maxrun0T = T; }
        } else {
            cnt1++;
            long bound = 2 * ((T + 2) / 2) + 2;  /* 2*ceil((T+1)/2)+2 */
            long sharp = (T % 2 == 0) ? T + 2 : T + 1; /* least even q > T */
            if (run[T] > bound) viol1++;
            if (run[T] > sharp) viol1sharp++;
            if (sharp - run[T] < slack1min) slack1min = sharp - run[T];
            if (run[T] > maxrun1) { maxrun1 = run[T]; maxrun1T = T; }
        }
    }
    printf("N=%ld zero_times=%ld one_times=%ld N1(N)=%ld N0(N)=%ld\n", N, cnt0, cnt1, n1, n0);
    printf("viol_0run_bound=%ld viol_1run_bound_stated=%ld viol_1run_bound_sharp=%ld\n", viol0, viol1, viol1sharp);
    printf("viol_N1=%ld viol_N0=%ld\n", vN1, vN0);
    printf("stripe_formula_mismatches=%ld (checked at all %ld times)\n", predbad, N + 1);
    printf("max_zero_run_from_T<=N=%ld at T=%ld (m=%ld) ; max_one_run=%ld at T=%ld\n", maxrun0, maxrun0T, mpos[maxrun0T], maxrun1, maxrun1T);
    printf("min_slack_0bound=%ld min_slack_1sharp=%ld\n", slack0min, slack1min);
    /* singleton-specific bounds: 1-runs L <= floor((3T+14)/5) for T >= 4 (stripe corollary);
       0-runs: 5*len <= 3T + 2m + 16 whenever len > m; max m at maximal run starts */
    long v1new = 0, v0cond = 0, maxm = 0, maxmT = -1, mdom = 0, starts = 0;
    for (long T = 4; T <= N; T++) {
        if (c[T] == 1 && run[T] > (3 * T + 14) / 5) v1new++;
        if (c[T] == 0 && run[T] > mpos[T] && 5 * run[T] > 3 * T + 2 * mpos[T] + 16) v0cond++;
        if (c[T] == 0 && c[T - 1] == 1) {
            starts++;
            if (mpos[T] > maxm) { maxm = mpos[T]; maxmT = T; }
            if (run[T] <= mpos[T]) mdom++;
        }
    }
    printf("viol_1run_stripe_bound(3T+14)/5 for 4<=T<=N: %ld\n", v1new);
    printf("viol_0run_conditional 5len<=3T+2m+16 (len>m): %ld\n", v0cond);
    printf("maximal zero-run starts=%ld max m=%ld at T=%ld; starts with len<=m: %ld\n", starts, maxm, maxmT, mdom);
    printf("one-runs for T<4: ");
    for (long T = 0; T < 4; T++) if (c[T]) printf("T=%ld len=%ld (3T+14)/5=%ld; ", T, run[T], (3 * T + 14) / 5);
    printf("\n");
    /* record per-run-start data for maximal zero runs above 12 */
    for (long T = 1; T <= N; T++)
        if (c[T] == 0 && c[T - 1] == 1 && run[T] >= 15)
            printf("ZRUN T=%ld len=%ld m=%ld alt_depth=%ld\n", T, run[T], mpos[T], run[T] - mpos[T]);
    if (argc > 2) { FILE *f = fopen(argv[2], "wb"); fwrite(c, 1, N + 1, f); fclose(f); }
    return 0;
}
