/* Junction-profile class tables for the seeds v (01)^j, all j >= 0 at once (C version of
   checkerboard_tail.py, same conventions; see RESULTS.md section 4).

   Profile P_t(delta), delta = 0..D, D = 2 tau + 1 <= 63, packed in a uint64 (bit delta).
   Free step (junction at cell m_F(t), parity of m_F(t) = parity of 1 - t since m_F(0) = 2j+1):
       P' = P ^ ((P << 1 | a1) | (P << 2 | a1 << 1 | a2)),  a1 = b(m_F - 1), a2 = b(m_F - 2),
   b(m) = m mod 2.  The map is a triangular bijection of {0,1}^(D+1) (depth delta of P is recovered
   from depth delta of P' and depths < delta of P), so every orbit is purely periodic: the class
   table needs only the return time Per of (P_0, parity 0).
   For each j in [0, Per/2): from P_(2j) run the walled system (wall at depth t - 2j - 1, forced 0,
   shallower depths dead) and record e(j) = min(K - j, tau + 1).  Since P_(2j) depends on j only
   through 2j mod Per, e(j + Per/2) = e(j) for all j >= 0, so the table covers every j.

   usage: junction_profile TAU NTHREADS (LMAX | -l v1 v2 ...)
   prints per word: v period max_excess n_exceptional j*=first j attaining max_excess
   jx=first j of an exceptional class (-1 if none) histogram
   (the histogram counts j in [0, period/2); excess TAU+1 means "> TAU", an exceptional class)                             */
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int TAU, D;
static uint64_t MASK;
static char **WORDS;
static long NW;
static long next_word = 0;
static pthread_mutex_t mu = PTHREAD_MUTEX_INITIALIZER;

static inline uint64_t fstep(uint64_t p, long t) {
    int mpar = (int)((1 - t) & 1);         /* parity of m_F(t) */
    uint64_t a1 = (uint64_t)((mpar + 1) & 1);   /* b(m_F - 1) */
    uint64_t a2 = (uint64_t)(mpar & 1);         /* b(m_F - 2) */
    uint64_t s1 = (p << 1) | a1, s2 = (p << 2) | (a1 << 1) | a2;
    return (p ^ (s1 | s2)) & MASK;
}

static int walled(uint64_t p, long t, long j) {
    for (;;) {
        long dw = t - 2 * j - 1;
        if ((t & 1) == 0) {
            long k = t / 2, d1 = t - 2 * j, d2 = d1 + 1;
            int c1 = d1 >= 0 ? (int)((p >> d1) & 1) : 1;
            int c2 = d2 >= 0 ? (int)((p >> d2) & 1) : 0;
            if (c1 == c2) { long e = k - j; return e > TAU ? TAU + 1 : (int)e; }
            if (k - j > TAU) return TAU + 1;
        }
        if (dw < 0) p = fstep(p, t);
        else {
            uint64_t keep = dw + 1 >= 64 ? 0 : (MASK >> (dw + 1)) << (dw + 1);
            uint64_t q = p & keep;
            p = (q ^ ((q << 1) | (q << 2))) & MASK;
            p &= dw + 2 >= 64 ? 0 : (MASK >> (dw + 2)) << (dw + 2);
        }
        t++;
    }
}

static void *worker(void *arg) {
    (void)arg;
    long *hist = calloc(TAU + 2, sizeof(long));
    for (;;) {
        pthread_mutex_lock(&mu);
        long i = next_word++;
        pthread_mutex_unlock(&mu);
        if (i >= NW) break;
        const char *v = WORDS[i];
        int L = (int)strlen(v);
        uint64_t p0 = 0;
        for (int d = 0; d < L && d <= D; d++) if (v[L - 1 - d] == '1') p0 |= 1ULL << d;
        memset(hist, 0, (TAU + 2) * sizeof(long));
        uint64_t p = p0;
        long t = 0, per = -1, jarg = -1, jexc = -1; int emax = -1;
        for (;;) {
            if ((t & 1) == 0) { int e = walled(p, t, t / 2); hist[e]++; if (e <= TAU && e > emax) { emax = e; jarg = t / 2; } if (e > TAU && jexc < 0) jexc = t / 2; }
            p = fstep(p, t);
            t++;
            if (p == p0 && (t & 1) == 0) { per = t; break; }
            if (t > (1L << 40)) break;
        }
        int mx = -1; long nexc = hist[TAU + 1];
        for (int e = 0; e <= TAU; e++) if (hist[e]) mx = e;
        pthread_mutex_lock(&mu);
        printf("%s %ld %d %ld j*=%ld jx=%ld", v, per, mx, nexc, jarg, jexc);
        for (int e = 0; e <= TAU + 1; e++) if (hist[e]) printf(" %d:%ld", e, hist[e]);
        printf("\n");
        fflush(stdout);
        pthread_mutex_unlock(&mu);
    }
    free(hist);
    return NULL;
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: junction_profile TAU NTHREADS (LMAX | -l v1 v2 ...)\n"); return 2; }
    TAU = atoi(argv[1]);
    int nth = atoi(argv[2]);
    D = 2 * TAU + 1;
    if (D > 63) { fprintf(stderr, "TAU <= 31\n"); return 2; }
    MASK = D == 63 ? ~0ULL : ((1ULL << (D + 1)) - 1);
    if (!strcmp(argv[3], "-l")) {
        NW = argc - 4;
        WORDS = argv + 4;
    } else {
        int lmax = atoi(argv[3]);
        NW = (1L << lmax) - 1;
        WORDS = malloc(NW * sizeof(char *));
        long n = 0;
        for (int L = 1; L <= lmax; L++)
            for (long vb = 1L << (L - 1); vb < (1L << L); vb++) {
                char *s = malloc(L + 1);
                for (int q = 0; q < L; q++) s[q] = '0' + (int)((vb >> (L - 1 - q)) & 1);
                s[L] = 0;
                WORDS[n++] = s;
            }
    }
    pthread_t th[256];
    for (int i = 0; i < nth; i++) pthread_create(&th[i], NULL, worker, NULL);
    for (int i = 0; i < nth; i++) pthread_join(th[i], NULL);
    return 0;
}
