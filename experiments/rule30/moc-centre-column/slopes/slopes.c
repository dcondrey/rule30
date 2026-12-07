/* Bit sequences along the lines x = floor(j t / Q) of the Rule 30 triangle, j = -Q..Q, rows t = 0..T-1.
 *   cc -O3 -o slopes slopes.c ; ./slopes T Q OUTDIR     (writes OUTDIR/s_<j+Q>.bin, MSB-first packed, T bits each) */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static long fdiv(long a, long b) { long q = a / b; if ((a % b != 0) && ((a < 0) != (b < 0))) q--; return q; }
int main(int argc, char **argv) {
    long T = atol(argv[1]), Q = atol(argv[2]); const char *dir = argv[3];
    long nb = 2 * Q + 1, W = (2 * T + 2) / 64 + 3;
    uint64_t *row = calloc(W, 8), *nw = calloc(W, 8);
    uint8_t **out = malloc(nb * sizeof(uint8_t *));
    for (long j = 0; j < nb; j++) out[j] = calloc((T + 7) / 8, 1);
    long p0 = T; row[p0 / 64] |= 1ULL << (p0 % 64);
    for (long t = 0; t < T; t++) {
        for (long j = 0; j < nb; j++) {
            long x = fdiv((j - Q) * t, Q), p = x + T;
            if ((row[p / 64] >> (p % 64)) & 1) out[j][t >> 3] |= 1 << (7 - (t & 7));
        }
        long lo = (T - t - 2) / 64; if (lo < 0) lo = 0; long hi = (T + t + 2) / 64 + 1; if (hi > W - 1) hi = W - 1;
        for (long w = lo; w <= hi; w++) {
            uint64_t c = row[w], l = (row[w] << 1) | (w > 0 ? row[w - 1] >> 63 : 0);
            uint64_t r = (c >> 1) | (w + 1 < W ? row[w + 1] << 63 : 0);
            nw[w] = l ^ (c | r);
        }
        uint64_t *tmp = row; row = nw; nw = tmp;
    }
    for (long j = 0; j < nb; j++) {
        char path[512]; snprintf(path, sizeof path, "%s/s_%ld.bin", dir, j);
        FILE *f = fopen(path, "wb"); fwrite(out[j], 1, (T + 7) / 8, f); fclose(f);
    }
    return 0;
}
