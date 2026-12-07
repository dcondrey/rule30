/* Bit sequences along the lines x = floor(j t / Q), j = -Q..Q, for an elementary rule from a single black cell on a white background.
 * The background evolves by the rule (odd rules flip it); cells outside the window are the background.
 *   cc -O3 -o slopes_rule slopes_rule.c ; ./slopes_rule T Q RULE OUTDIR */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
static long fdiv(long a, long b) { long q = a / b; if ((a % b != 0) && ((a < 0) != (b < 0))) q--; return q; }
int main(int argc, char **argv) {
    long T = atol(argv[1]), Q = atol(argv[2]); int R = atoi(argv[3]); const char *dir = argv[4];
    long nb = 2 * Q + 1, W = (2 * T + 2) / 64 + 3;
    uint64_t *row = calloc(W, 8), *nw = calloc(W, 8); int bg = 0;
    uint8_t **out = malloc(nb * sizeof(uint8_t *)); for (long j = 0; j < nb; j++) out[j] = calloc((T + 7) / 8, 1);
    row[T / 64] |= 1ULL << (T % 64);
    for (long t = 0; t < T; t++) {
        for (long j = 0; j < nb; j++) { long num = (j - Q) * t; long xx = getenv("TRUNC") ? (num >= 0 ? num / Q : -((-num) / Q)) : fdiv(num, Q); long p = xx + T; if ((row[p / 64] >> (p % 64)) & 1) out[j][t >> 3] |= 1 << (7 - (t & 7)); }
        uint64_t B = bg ? ~0ULL : 0;
        for (long w = 0; w < W; w++) {
            uint64_t c = row[w], l = (c << 1) | (w > 0 ? row[w - 1] >> 63 : (B & 1));
            uint64_t r = (c >> 1) | (w + 1 < W ? row[w + 1] << 63 : (B & 1) << 63), o = 0;
            for (int p = 0; p < 8; p++) if ((R >> p) & 1)
                o |= ((p & 4) ? l : ~l) & ((p & 2) ? c : ~c) & ((p & 1) ? r : ~r);
            nw[w] = o;
        }
        bg = (R >> (bg ? 7 : 0)) & 1;
        uint64_t *tmp = row; row = nw; nw = tmp;
    }
    for (long j = 0; j < nb; j++) { char path[512]; snprintf(path, sizeof path, "%s/s_%ld.bin", dir, j); FILE *f = fopen(path, "wb"); fwrite(out[j], 1, (T + 7) / 8, f); fclose(f); }
    return 0;
}
