/* Independent bit-parallel Rule 30 single-seed centre column, light-cone trimmed.
   Writes T centre bits, MSB-first packed (np.unpackbits order), to argv[2]. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(int argc, char **argv) {
    if (argc != 3) { fprintf(stderr, "usage: %s T out.bin\n", argv[0]); return 2; }
    long long T = atoll(argv[1]);
    if (T <= 0 || T % 8) { fprintf(stderr, "T must be a positive multiple of 8\n"); return 2; }
    long long half = T / 2 + 130;
    long long nw = (2 * half) / 64 + 4;
    long long off = nw * 32;                 /* bit index of cell x=0 */
    uint64_t *a = calloc(nw, 8), *b = calloc(nw, 8);
    uint8_t *out = calloc(T / 8, 1);
    if (!a || !b || !out) { fprintf(stderr, "alloc failed\n"); return 1; }
    a[off / 64] |= 1ULL << (off % 64);
    for (long long t = 0; t < T; t++) {
        if ((a[off / 64] >> (off % 64)) & 1) out[t / 8] |= (uint8_t)(0x80 >> (t % 8));
        long long w = t + 1 < T - t ? t + 1 : T - t;  /* cells needed at t+1 lie in [-w, w] */
        long long lo = (off - w) / 64 - 1, hi = (off + w) / 64 + 1;
        if (lo < 1) lo = 1;
        if (hi > nw - 2) hi = nw - 2;
        for (long long i = lo; i <= hi; i++) {
            uint64_t c = a[i];
            uint64_t l = (c << 1) | (a[i - 1] >> 63);   /* cell p-1 */
            uint64_t r = (c >> 1) | (a[i + 1] << 63);   /* cell p+1 */
            b[i] = l ^ (c | r);
        }
        uint64_t *s = a; a = b; b = s;
    }
    FILE *f = fopen(argv[2], "wb");
    if (!f || fwrite(out, 1, T / 8, f) != (size_t)(T / 8) || fclose(f)) { perror("write"); return 1; }
    return 0;
}
