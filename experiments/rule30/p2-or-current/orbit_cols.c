/* Singleton orbit of an elementary rule (30, 90, 150, 210), bit-packed.
 * Writes, for 0 <= t < T, one byte per time: bit0 x_0, bit1 x_-1, bit2 x_1,
 * bit3 x_2 (cols.bin), and for t < Kmax the int32 quarter-wave potential
 * P_t = sum_m (x_(4m+1) - x_(4m+3)) and current K_t = sum_m (q_(4m) - q_(4m+2)),
 * q_i = 2 x_i (x_(i+1) OR x_(i+2)) + x_(i+1) x_(i+2)  (Rule 30 definition,
 * computed for every rule but meaningful only for Rule 30) to PK.bin.
 * Usage: orbit_cols RULE T KMAX OUTPREFIX
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define M0 0x1111111111111111ULL
#define M1 0x2222222222222222ULL
#define M2 0x4444444444444444ULL
#define M3 0x8888888888888888ULL

static inline int bit(const uint64_t *w, long Wh, long pos) {
    long p = pos + Wh * 64;
    return (int)((w[p >> 6] >> (p & 63)) & 1ULL);
}

int main(int argc, char **argv) {
    if (argc != 5) { fprintf(stderr, "usage: %s RULE T KMAX OUT\n", argv[0]); return 2; }
    int rule = atoi(argv[1]);
    long T = atol(argv[2]), Kmax = atol(argv[3]);
    if (rule != 30 && rule != 90 && rule != 150 && rule != 210) { fprintf(stderr, "rule\n"); return 2; }
    if (T < 1 || Kmax < 0 || Kmax > T) { fprintf(stderr, "range\n"); return 2; }
    long Wh = (T + 2) / 64 + 3, N = 2 * Wh + 2;
    uint64_t *a = calloc(N, 8), *b = calloc(N, 8);
    unsigned char *cols = malloc(T);
    int32_t *PK = Kmax ? malloc(Kmax * 8) : NULL;
    if (!a || !b || !cols || (Kmax && !PK)) { fprintf(stderr, "oom\n"); return 1; }
    a[Wh] = 1ULL; /* x_0 = 1 at bit 0 of word Wh */
    for (long t = 0; t < T; t++) {
        cols[t] = (unsigned char)(bit(a, Wh, 0) | bit(a, Wh, -1) << 1 | bit(a, Wh, 1) << 2 | bit(a, Wh, 2) << 3);
        long klo = Wh - (t + 2 + 63) / 64 - 1, khi = Wh + (t + 2) / 64 + 1;
        if (klo < 1) klo = 1;
        if (khi > N - 2) khi = N - 2;
        if (t < Kmax) {
            long P = 0, K = 0;
            for (long k = Wh; k <= khi; k++) {
                uint64_t w = a[k];
                uint64_t r1 = (w >> 1) | (a[k + 1] << 63), r2 = (w >> 2) | (a[k + 1] << 62);
                uint64_t G = w & (r1 | r2), N1 = r1 & r2;
                P += __builtin_popcountll(w & M1) - __builtin_popcountll(w & M3);
                K += 2 * (__builtin_popcountll(G & M0) - __builtin_popcountll(G & M2))
                     + __builtin_popcountll(N1 & M0) - __builtin_popcountll(N1 & M2);
            }
            PK[2 * t] = (int32_t)P; PK[2 * t + 1] = (int32_t)K;
        }
        for (long k = klo; k <= khi; k++) {
            uint64_t w = a[k];
            uint64_t L = (w << 1) | (a[k - 1] >> 63), R = (w >> 1) | (a[k + 1] << 63), y;
            switch (rule) {
                case 30: y = L ^ (w | R); break;
                case 90: y = L ^ R; break;
                case 150: y = L ^ w ^ R; break;
                default: y = L ^ (R & ~w); break; /* 210 */
            }
            b[k] = y;
        }
        uint64_t *tmp = a; a = b; b = tmp;
        if ((t & ((1L << 18) - 1)) == 0) { fprintf(stderr, "t=%ld\n", t); fflush(stderr); }
    }
    char fn[1024];
    snprintf(fn, sizeof fn, "%s_cols.bin", argv[4]);
    FILE *f = fopen(fn, "wb");
    if (!f || fwrite(cols, 1, T, f) != (size_t)T || fclose(f)) { fprintf(stderr, "write cols\n"); return 1; }
    if (Kmax) {
        snprintf(fn, sizeof fn, "%s_PK.bin", argv[4]);
        f = fopen(fn, "wb");
        if (!f || fwrite(PK, 8, Kmax, f) != (size_t)Kmax || fclose(f)) { fprintf(stderr, "write PK\n"); return 1; }
    }
    fprintf(stderr, "done T=%ld\n", T);
    return 0;
}
