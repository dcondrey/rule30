/* Lone-seed Rule 30, light-cone trimmed. Writes T rows of 23 bytes: columns
   0, +2^j, -2^j for j = 0..10, one byte each, in that order. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv) {
    if (argc != 3) { fprintf(stderr, "usage: %s T out.bin\n", argv[0]); return 2; }
    long long T = atoll(argv[1]);
    if (T <= 0) { fprintf(stderr, "T must be positive\n"); return 2; }
    long long half = T + 130;
    long long nw = (2 * half) / 64 + 4;
    long long off = nw * 32;
    uint64_t *a = calloc(nw, 8), *b = calloc(nw, 8);
    FILE *f = fopen(argv[2], "wb");
    if (!a || !b || !f) { perror("setup"); return 1; }
    a[off / 64] |= 1ULL << (off % 64);
    uint8_t rec[23];
    for (long long t = 0; t < T; t++) {
        rec[0] = (a[off / 64] >> (off % 64)) & 1;
        for (int j = 0; j <= 10; j++) {
            long long p = off + (1LL << j), m = off - (1LL << j);
            rec[1 + 2 * j] = (a[p / 64] >> (p % 64)) & 1;
            rec[2 + 2 * j] = (a[m / 64] >> (m % 64)) & 1;
        }
        if (fwrite(rec, 1, 23, f) != 23) { perror("write"); return 1; }
        long long w = t + 2;
        long long lo = (off - w) / 64 - 1, hi = (off + w) / 64 + 1;
        if (lo < 1) lo = 1;
        if (hi > nw - 2) hi = nw - 2;
        for (long long i = lo; i <= hi; i++) {
            uint64_t c = a[i];
            uint64_t l = (c << 1) | (a[i - 1] >> 63);
            uint64_t r = (c >> 1) | (a[i + 1] << 63);
            b[i] = l ^ (c | r);
        }
        uint64_t *s = a; a = b; b = s;
    }
    if (fclose(f)) { perror("close"); return 1; }
    return 0;
}
