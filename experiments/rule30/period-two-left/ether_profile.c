/* Junction-profile class tables for seeds v E[1..L]: a word v on the far left of a truncated ether.

   E is a wall-compatible periodic row (ether_table.py): s_E(t, m) is TAB[t mod P2][m-1] for
   m < m0 and periodic in m with period q from m0 on, s_E(t, 0) = 0 (wall); E keeps (L1) forever.  The seed x = v E[1..L] has cells
   1..L equal to E and cells L+1.. equal to v read from its right end.  As in junction_profile.c
   (RESULTS.md section 4): cells m <= L - t equal s_E(t, m); the junction m_F(t) = L + 1 - t; the
   profile Q_t(delta) = s(t, m_F(t) + delta) obeys
        Q_(t+1)(delta) = Q_t(delta) ^ (Q_t(delta-1) | Q_t(delta-2)),
        Q_t(-1) = s_E(t, L - t),  Q_t(-2) = s_E(t, L - 1 - t),
   for t <= L - 2, and with phi = L mod q the inputs depend on t only through t mod lcm(P2, q).
   The step is a bijection of the truncated profile for each input, so (Q_t|[0,D], t mod lcm) is
   purely periodic; Per_phi is its return time.  For L = t1 + U0 (U0 = max(2, m0)), the row at time t1 is
   E's cells 1..U0 at time t1 followed by Q_(t1)|[0,D]; plain zero-wall steps from it decide every
   (L1) test while the test's light cone stays inside the U0 + D + 1 known cells, which covers
   e(L) = K - floor(L/2) up to TAU (D = 2 TAU + 1).  Tests at even times <= L - 2 read E's cells and
   pass, so K >= floor(L/2).  With m0 > 2, U0 = m0, so the inputs used by the orbit (cells >= U0)
   are always in the periodic part.  The table over L in [U0, U0 + Per_phi) with L = phi mod q, for every
   phi, gives e(L) for every L >= U0; L < U0 is simulated directly.

   usage: ether_profile TABLE TAU NTHREADS (LMAX | -l v1 v2 ...)
          ether_profile TABLE TAU -d LMAX v      (gate: e(L) for L < LMAX, one profile run per L)
   prints per word: v max_e n_exceptional L* n_classes max_period hist
   (with the environment variable PHASES set, also the period and histogram of each phase phi)  */
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef unsigned __int128 u128;
static int P2, Q, M0, TAU, D, U0 = 2;
static long T0;
static unsigned char TAB[64][1024];
static uint64_t MASK;
static char **WORDS;
static long NW, next_word = 0;
static pthread_mutex_t mu = PTHREAD_MUTEX_INITIALIZER;

static inline long md(long a, long b) { long r = a % b; return r < 0 ? r + b : r; }
static inline int sE(long t, long m) {
    if (m <= 0) return 0;
    if (m < M0) return TAB[t % P2][m - 1];
    return TAB[t % P2][M0 - 1 + md(m - M0, Q)];
}

static inline uint64_t pstep(uint64_t p, long t, int phi) {
    /* inputs s_E(t, L - t), s_E(t, L - 1 - t); both cells are >= M0 here, so they depend on
       L only through phi = L mod Q */
    uint64_t a1 = TAB[t % P2][M0 - 1 + md(phi - t - M0, Q)];
    uint64_t a2 = TAB[t % P2][M0 - 1 + md(phi - t - 1 - M0, Q)];
    uint64_t s1 = (p << 1) | a1, s2 = (p << 2) | (a1 << 1) | a2;
    return (p ^ (s1 | s2)) & MASK;
}

static inline u128 zstep(u128 x) { return (x >> 1) ^ (x | (x << 1)); }

/* outcome from the row at time t1 = L - U0 */
static int outcome(uint64_t q, long t1, long L) {
    int ncell = U0 + D + 1;
    u128 x = 0;
    for (int m = 1; m <= U0; m++) if (sE(t1, m)) x |= (u128)1 << (m - 1);
    x |= (u128)q << U0;
    u128 msk = (((u128)1) << ncell) - 1;
    for (long T = t1;; T++) {
        if ((T & 1) == 0) {
            if (2 + (T - t1) > ncell) return TAU + 1;
            int c1 = (int)(x & 1), c2 = (int)((x >> 1) & 1);
            if (c1 == c2) { long e = T / 2 - L / 2; return e > TAU ? TAU + 1 : (int)e; }
        }
        x = zstep(x) & msk;
    }
}

static int direct_small(const char *v, long L) {
    /* seed v E[1..L] for tiny L, plain simulation in 128 bits */
    int lv = (int)strlen(v);
    u128 x = 0;
    for (long m = 1; m <= L; m++) if (sE(0, m)) x |= (u128)1 << (m - 1);
    for (int i = 0; i < lv; i++) if (v[lv - 1 - i] == '1') x |= (u128)1 << (L + i);
    for (long T = 0; T < 120; T++) {
        if ((T & 1) == 0 && (int)(x & 1) == (int)((x >> 1) & 1)) { long e = T / 2 - L / 2; return e > TAU ? TAU + 1 : (int)e; }
        x = zstep(x);
    }
    return TAU + 1;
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
        int lv = (int)strlen(v);
        uint64_t q0 = 0;
        for (int d = 0; d < lv && d <= D; d++) if (v[lv - 1 - d] == '1') q0 |= 1ULL << d;
        memset(hist, 0, (TAU + 2) * sizeof(long));
        int emax = -1; long Lstar = -1, nclass = 0, maxper = 0;
        for (long L = 0; L < U0; L++) { int e = direct_small(v, L); hist[e]++; nclass++; if (e <= TAU && e > emax) { emax = e; Lstar = L; } }
        long *ph = calloc(TAU + 2, sizeof(long));
        char phbuf[1 << 14]; int phlen = 0;
        for (int phi = 0; phi < Q; phi++) {
            uint64_t p = q0;
            long t = 0;
            memset(ph, 0, (TAU + 2) * sizeof(long));
            for (;;) {
                if (md(t + U0 - phi, Q) == 0) {
                    long L = t + U0;
                    int e = outcome(p, t, L);
                    hist[e]++; nclass++; ph[e]++;
                    if (e <= TAU && e > emax) { emax = e; Lstar = L; }
                }
                p = pstep(p, t, phi);
                t++;
                if (p == q0 && t % T0 == 0) break;
                if (t > (1L << 40)) { fprintf(stderr, "no period\n"); exit(1); }
            }
            if (t > maxper) maxper = t;
            if (getenv("PHASES") && phlen < (1 << 14) - 200) {
                phlen += snprintf(phbuf + phlen, sizeof phbuf - phlen, " | phi=%d per=%ld", phi, t);
                for (int e = 0; e <= TAU + 1; e++) if (ph[e]) phlen += snprintf(phbuf + phlen, sizeof phbuf - phlen, " %d:%ld", e, ph[e]);
            }
        }
        free(ph);
        pthread_mutex_lock(&mu);
        printf("%s %d %ld L*=%ld classes=%ld maxper=%ld", v, emax, hist[TAU + 1], Lstar, nclass, maxper);
        for (int e = 0; e <= TAU + 1; e++) if (hist[e]) printf(" %d:%ld", e, hist[e]);
        if (phlen) printf("%s", phbuf);
        printf("\n");
        fflush(stdout);
        pthread_mutex_unlock(&mu);
    }
    free(hist);
    return NULL;
}

static long gcd(long a, long b) { while (b) { long r = a % b; a = b; b = r; } return a; }

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: ether_profile TABLE TAU NTHREADS (LMAX | -l v1 v2 ...)\n"); return 2; }
    FILE *f = fopen(argv[1], "r");
    if (!f || fscanf(f, "%d %d %d", &P2, &Q, &M0) != 3 || P2 > 64 || M0 < 1 || M0 - 1 + Q > 1024) { fprintf(stderr, "bad table\n"); return 2; }
    for (int t = 0; t < P2; t++) {
        char buf[2048];
        if (fscanf(f, "%2047s", buf) != 1 || (int)strlen(buf) != M0 - 1 + Q) { fprintf(stderr, "bad row\n"); return 2; }
        for (int m = 0; m < M0 - 1 + Q; m++) TAB[t][m] = buf[m] - '0';
    }
    if (M0 > U0) U0 = M0;
    fclose(f);
    T0 = (long)P2 / gcd(P2, Q) * Q;
    TAU = atoi(argv[2]);
    D = 2 * TAU + 1;
    if (D > 63 || U0 + D + 1 > 127) { fprintf(stderr, "TAU <= 31\n"); return 2; }
    MASK = D == 63 ? ~0ULL : ((1ULL << (D + 1)) - 1);
    if (!strcmp(argv[3], "-d")) {
        long lmax = atol(argv[4]);
        const char *v = argv[5];
        int lv = (int)strlen(v);
        uint64_t q0 = 0;
        for (int d = 0; d < lv && d <= D; d++) if (v[lv - 1 - d] == '1') q0 |= 1ULL << d;
        for (long L = 0; L < lmax; L++) {
            int e;
            if (L < U0) e = direct_small(v, L);
            else {
                int phi = (int)(L % Q);
                uint64_t p = q0;
                for (long t = 0; t < L - U0; t++) p = pstep(p, t, phi);
                e = outcome(p, L - U0, L);
            }
            printf("%ld %d\n", L, e);
        }
        return 0;
    }
    int nth = atoi(argv[3]);
    if (!strcmp(argv[4], "-l")) { NW = argc - 5; WORDS = argv + 5; }
    else {
        int lmax = atoi(argv[4]);
        NW = (1L << lmax) - 1;
        WORDS = malloc(NW * sizeof(char *));
        long n = 0;
        for (int L = 1; L <= lmax; L++)
            for (long vb = 1L << (L - 1); vb < (1L << L); vb++) {
                char *s = malloc(L + 1);
                for (int k = 0; k < L; k++) s[k] = '0' + (int)((vb >> (L - 1 - k)) & 1);
                s[L] = 0;
                WORDS[n++] = s;
            }
    }
    pthread_t th[256];
    for (int i = 0; i < nth; i++) pthread_create(&th[i], NULL, worker, NULL);
    for (int i = 0; i < nth; i++) pthread_join(th[i], NULL);
    return 0;
}
