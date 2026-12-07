/* Factor complexity p(n) of the empty seed's response h_0 (phase 0) for comparison with |P_n| (addendum 4).
 * Half-line from the empty seed under x_0(t) = t mod 2, bit-parallel as in cone.c; h_0(s) = x_1(2s) for s < S.
 * Prints p(n) = number of distinct length-n factors of h_0(0..S-1) for the n given, and writes h_0 to a text file.
 * Usage: h0_factors S outfile n1 n2 ... */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
static int cmp(const void *a, const void *b) { uint64_t x = *(const uint64_t *)a, y = *(const uint64_t *)b; return x < y ? -1 : x > y; }
int main(int argc, char **argv) {
    long S = atol(argv[1]); const char *out = argv[2];
    long T = 2 * S; int nw = (int)((T + 2) / 64 + 2);
    uint64_t *r = calloc(nw, 8), *n = calloc(nw, 8);
    uint8_t *h = malloc(S);
    for (long t = 0; t < T; t++) {
        if ((t & 1) == 0) h[t >> 1] = (uint8_t)((r[0] >> 1) & 1);
        int lim = (int)((T - t) / 64 + 2); if (lim > nw) lim = nw;   /* cells beyond T - t never reach column 1 */
        uint64_t carry = 0;
        for (int k = 0; k < lim; k++) {
            uint64_t w = r[k], left = (w << 1) | carry, right = (w >> 1) | ((k + 1 < nw) ? (r[k + 1] << 63) : 0);
            n[k] = left ^ (w | right); carry = w >> 63;
        }
        n[0] = (n[0] & ~1ULL) | (uint64_t)((t + 1) & 1);
        uint64_t *tmp = r; r = n; n = tmp;
    }
    FILE *f = fopen(out, "w"); for (long s = 0; s < S; s++) fputc('0' + h[s], f); fputc('\n', f); fclose(f);
    long ones = 0; for (long s = 0; s < S; s++) ones += h[s];
    printf("h_0 to %ld samples, density %.6f\n", S, (double)ones / S);
    uint64_t *win = malloc(S * 8);
    for (int a = 3; a < argc; a++) {
        int nn = atoi(argv[a]); uint64_t v = 0, mask = (nn == 64) ? ~0ULL : ((1ULL << nn) - 1); long cnt = 0;
        for (long s = 0; s < S; s++) { v = ((v << 1) | h[s]) & mask; if (s >= nn - 1) win[cnt++] = v; }
        qsort(win, cnt, 8, cmp); long d = cnt ? 1 : 0; for (long i = 1; i < cnt; i++) if (win[i] != win[i - 1]) d++;
        printf("p(%d) = %ld\n", nn, d);
    }
    return 0;
}
