/* Direct simulation, independent of the junction-profile method: K(v (01)^j) on the zero-wall
   half-line for a list of j, by plain multiword Rule 30 steps.  Bit m-1 of the row is cell -m.
   Step: s'(-m) = s(-m-1) ^ (s(-m) | s(-m+1)), cell 0 = 0  ->  x' = (x >> 1) ^ (x | (x << 1)).
   K = min{k : cells -1, -2 equal at time 2k}.
   usage: cb_direct v JMIN JMAX STRIDE        (prints "j K K-j" per line)
          cb_direct v list j1 j2 ...                                                         */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static long long Kof(const char *v, long long j) {
    long long w = (long long)strlen(v) + 2 * j;
    long long T = 2 * w + 400;                /* generous: K - j is small in every case seen */
    long long nb = w + T + 64, nw = nb / 64 + 2;
    uint64_t *x = calloc(nw, 8), *y = calloc(nw, 8);
    /* spatial string v (01)^j: last char is cell -1 */
    long long L = (long long)strlen(v);
    for (long long m = 1; m <= w; m++) {
        int bit;
        if (m <= 2 * j) bit = (m & 1);        /* (01)^j: cell -1 = 1, -2 = 0, ... */
        else bit = v[L - 1 - (m - 2 * j - 1)] - '0';
        if (bit) x[(m - 1) >> 6] |= 1ULL << ((m - 1) & 63);
    }
    long long top = (w + 63) / 64 + 1;        /* words in use */
    for (long long t = 0;; t++) {
        if ((t & 1) == 0) {
            int c1 = x[0] & 1, c2 = (x[0] >> 1) & 1;
            if (c1 == c2) { free(x); free(y); return t / 2; }
        }
        if (t > T) { free(x); free(y); return -1; }
        if (top + 1 < nw) top++;
        for (long long q = 0; q < top; q++) {
            uint64_t r = (x[q] >> 1) | (q + 1 < nw ? x[q + 1] << 63 : 0);   /* x >> 1 */
            uint64_t l = (x[q] << 1) | (q > 0 ? x[q - 1] >> 63 : 0);         /* x << 1 */
            y[q] = r ^ (x[q] | l);
        }
        uint64_t *s = x; x = y; y = s;
    }
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: cb_direct v JMIN JMAX STRIDE | cb_direct v list j...\n"); return 2; }
    const char *v = argv[1];
    if (!strcmp(argv[2], "list")) {
        for (int i = 3; i < argc; i++) { long long j = atoll(argv[i]); long long K = Kof(v, j); printf("%lld %lld %lld\n", j, K, K - j); fflush(stdout); }
        return 0;
    }
    long long a = atoll(argv[2]), b = atoll(argv[3]), s = argc > 4 ? atoll(argv[4]) : 1;
    for (long long j = a; j <= b; j += s) { long long K = Kof(v, j); printf("%lld %lld %lld\n", j, K, K - j); }
    return 0;
}
