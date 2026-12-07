/* Lone-seed Rule 30, full rows. Writes T records of 25 bytes, little endian:
   int64 P_t, int64 K_t, uint64 W_31(t) (bit k = cell k-31), uint8 c_t.
   P = sum_(m>=0) x_(4m+1) - x_(4m+3);
   K = sum_(m>=0) q_(4m) - q_(4m+2), q_i = 2 x_i (x_(i+1) OR x_(i+2)) + x_(i+1) x_(i+2).
   K is computed from q directly, not from the identity c = P' - P + K. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#define M0 0x1111111111111111ULL
#define M1 0x2222222222222222ULL
#define M2 0x4444444444444444ULL
#define M3 0x8888888888888888ULL

int main(int argc, char **argv) {
    if (argc != 3) { fprintf(stderr, "usage: %s T out.bin\n", argv[0]); return 2; }
    long long T = atoll(argv[1]);
    if (T <= 0) { fprintf(stderr, "T must be positive\n"); return 2; }
    long long off = 64 * ((T + 200) / 64 + 1);
    long long nw = 2 * off / 64 + 4;
    long long w0 = off / 64;
    uint64_t *a = calloc(nw, 8), *b = calloc(nw, 8);
    FILE *f = fopen(argv[2], "wb");
    if (!a || !b || !f) { perror("setup"); return 1; }
    a[w0] = 1;
    for (long long t = 0; t < T; t++) {
        long long hi = (off + t + 3) / 64 + 1;
        if (hi > nw - 2) hi = nw - 2;
        int64_t P = 0, K = 0;
        for (long long i = w0; i <= hi; i++) {
            uint64_t c = a[i], n = a[i + 1];
            uint64_t x1 = (c >> 1) | (n << 63), x2 = (c >> 2) | (n << 62);
            uint64_t qa = c & (x1 | x2), qb = x1 & x2;
            P += __builtin_popcountll(c & M1) - __builtin_popcountll(c & M3);
            K += 2 * (__builtin_popcountll(qa & M0) - __builtin_popcountll(qa & M2))
               + __builtin_popcountll(qb & M0) - __builtin_popcountll(qb & M2);
        }
        uint64_t win = 0;
        for (int k = 0; k < 63; k++) {
            long long p = off + k - 31;
            win |= ((a[p / 64] >> (p % 64)) & 1ULL) << k;
        }
        uint8_t cbit = a[w0] & 1;
        if (fwrite(&P, 8, 1, f) != 1 || fwrite(&K, 8, 1, f) != 1 ||
            fwrite(&win, 8, 1, f) != 1 || fwrite(&cbit, 1, 1, f) != 1) {
            perror("write"); return 1;
        }
        long long lo = (off - t - 2) / 64 - 1;
        if (lo < 1) lo = 1;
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
