/* Windows of Rule 30 rows. ./rows OUTDIR  -> for t = 2^k, k = 14,16,18,20 writes OUTDIR/row_<k>_{left,mid,right}.bin:
 * left = cells x = -t .. -t+2^k-1, mid = x = -2^(k-1) .. 2^(k-1)-1, right = x = t-2^k+1 .. t, read left to right, MSB-first packed. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static void dump(const char *dir, int k, const char *name, const uint64_t *row, long T, long x0, long n) {
    uint8_t *o = calloc((n + 7) / 8, 1);
    for (long i = 0; i < n; i++) { long p = x0 + i + T; if ((row[p / 64] >> (p % 64)) & 1) o[i >> 3] |= 1 << (7 - (i & 7)); }
    char path[512]; snprintf(path, sizeof path, "%s/row_%d_%s.bin", dir, k, name);
    FILE *f = fopen(path, "wb"); fwrite(o, 1, (n + 7) / 8, f); fclose(f); free(o);
}
int main(int argc, char **argv) {
    const char *dir = argv[1]; long T = 1L << 20, W = (2 * T + 2) / 64 + 3;
    uint64_t *row = calloc(W, 8), *nw = calloc(W, 8); row[T / 64] |= 1ULL << (T % 64);
    for (long t = 0; t <= T; t++) {
        for (int k = 14; k <= 20; k += 2) if (t == (1L << k)) {
            long n = 1L << k;
            dump(dir, k, "left", row, T, -t, n); dump(dir, k, "mid", row, T, -n / 2, n); dump(dir, k, "right", row, T, t - n + 1, n);
        }
        if (t == T) break;
        long lo = (T - t - 2) / 64; if (lo < 0) lo = 0; long hi = (T + t + 2) / 64 + 1; if (hi > W - 1) hi = W - 1;
        for (long w = lo; w <= hi; w++) {
            uint64_t c = row[w], l = (row[w] << 1) | (w > 0 ? row[w - 1] >> 63 : 0);
            uint64_t r = (c >> 1) | (w + 1 < W ? row[w + 1] << 63 : 0);
            nw[w] = l ^ (c | r);
        }
        uint64_t *tmp = row; row = nw; nw = tmp;
    }
    return 0;
}
