/* Prefix language of the alternating-drive response, exact by enumeration of every seed.
 *
 * Phase 0: x_0(t) = t mod 2. A seed R occupies positions 1..w (bit i of a word is x_i(0)), zeros beyond.
 * Rule 30 on the half-line: new = (R << 1) ^ (R | (R >> 1)), then bit 0 := boundary. The response is
 * h(s) = x_1(2s). The prefix h(0..n-1) depends on x_1..x_{2n-1}(0) only (light cone), so the set
 * P_n = { h_R(0..n-1) : R finite } equals L_n(w) = { h_R(0..n-1) : R in [1, w] } for every w >= 2n-1,
 * and L_n(w) is non-decreasing in w. For each w in [wmin, wmax] this program enumerates all 2^w seeds,
 * simulates 2(nmax-1) steps on 64-bit words (positions 0..63 suffice: the cone of x_1(2nmax-2) is
 * positions 1..2nmax-1 <= 31 at time 0 and the far cells never reach column 1 in time), and records the
 * realised nmax-bit prefixes (bit s = h(s)) in a bitmap. The bitmap of w also gives L_n(w) for n < nmax
 * by projection. Output: a text table |L_n(w)| and one bitmap file per w (2^nmax bits).
 * Usage: response_prefixes nmax wmin wmax outprefix [threads]
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <pthread.h>

static int NMAX, W;
static uint64_t TOTAL;
typedef struct { uint64_t lo, hi; uint8_t *bm; } job_t;

static void *work(void *arg) {
    job_t *j = (job_t *)arg;
    int steps = 2 * (NMAX - 1);
    for (uint64_t R0 = j->lo; R0 < j->hi; R0++) {
        uint64_t R = R0 << 1;            /* x_0(0) = 0, seed at positions 1..w */
        uint64_t p = 0;
        for (int t = 0; t < steps; t++) {
            if ((t & 1) == 0) p |= ((R >> 1) & 1ULL) << (t >> 1);
            uint64_t nw = (R << 1) ^ (R | (R >> 1));
            R = (nw & ~1ULL) | (uint64_t)((t + 1) & 1);
        }
        p |= ((R >> 1) & 1ULL) << (steps >> 1);   /* h(nmax-1) at time 2(nmax-1) */
        j->bm[p >> 3] |= (uint8_t)(1u << (p & 7));
    }
    return NULL;
}

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: %s nmax wmin wmax outprefix [threads]\n", argv[0]); return 2; }
    NMAX = atoi(argv[1]); int wmin = atoi(argv[2]), wmax = atoi(argv[3]); const char *out = argv[4];
    int nth = argc > 5 ? atoi(argv[5]) : 8;
    if (NMAX > 20 || NMAX < 1 || wmax > 40) { fprintf(stderr, "nmax <= 20, wmax <= 40\n"); return 2; }
    size_t bmbytes = ((size_t)1 << NMAX) / 8;
    printf("# nmax=%d prefixes as %d-bit integers (bit s = h(s)), phase 0, seeds on positions 1..w\n", NMAX, NMAX);
    printf("# w");
    for (int n = 1; n <= NMAX; n++) printf(" |L_%d|", n);
    printf("\n");
    for (W = wmin; W <= wmax; W++) {
        TOTAL = 1ULL << W;
        pthread_t th[64]; job_t jobs[64];
        int T = nth; if (TOTAL < (uint64_t)T) T = 1;
        for (int i = 0; i < T; i++) {
            jobs[i].lo = TOTAL * i / T; jobs[i].hi = TOTAL * (i + 1) / T;
            jobs[i].bm = calloc(bmbytes, 1);
            pthread_create(&th[i], NULL, work, &jobs[i]);
        }
        uint8_t *bm = calloc(bmbytes, 1);
        for (int i = 0; i < T; i++) { pthread_join(th[i], NULL); for (size_t b = 0; b < bmbytes; b++) bm[b] |= jobs[i].bm[b]; free(jobs[i].bm); }
        /* counts |L_n(w)| for n = 1..NMAX by projection of the nmax-bit prefixes */
        printf("%d", W);
        for (int n = 1; n <= NMAX; n++) {
            size_t cnt = 0; uint8_t *proj = calloc(((size_t)1 << n) / 8 + 1, 1);
            for (uint64_t p = 0; p < (1ULL << NMAX); p++) if (bm[p >> 3] & (1u << (p & 7))) {
                uint64_t q = p & ((1ULL << n) - 1);
                if (!(proj[q >> 3] & (1u << (q & 7)))) { proj[q >> 3] |= (uint8_t)(1u << (q & 7)); cnt++; }
            }
            free(proj); printf(" %zu", cnt);
        }
        printf("\n"); fflush(stdout);
        char fn[512]; snprintf(fn, sizeof fn, "%s_w%d.bm", out, W);
        FILE *f = fopen(fn, "wb"); fwrite(bm, 1, bmbytes, f); fclose(f); free(bm);
    }
    return 0;
}
