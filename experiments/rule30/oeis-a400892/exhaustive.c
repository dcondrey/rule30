/* Exhaustive count of the traces of A400892 for one length n: every initial row x(0,1..2n-1) is run
 * through Rule 30 with the cell x(t,0) = t mod 2, and the word x(0,1), x(2,1), ..., x(2n-2,1) is recorded.
 * Bit j of a row is cell j+1.  Word bit k is x(2k,1).  No SAT, no pruning, no assumption about the language.
 *
 *   cc -O3 -march=native -o exhaustive exhaustive.c
 *   ./exhaustive n part parts out.bin      (rows r with r mod parts == part; out.bin is a 2^n-bit bitmap)
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define B 16
int main(int argc, char **argv) {
    if (argc != 5) { fprintf(stderr, "usage: n part parts out.bin\n"); return 2; }
    int n = atoi(argv[1]);
    uint64_t part = strtoull(argv[2], 0, 10), parts = strtoull(argv[3], 0, 10);
    if (n < 1 || n > 30) return 2;
    uint64_t total = 1ULL << (2 * n - 1);
    uint64_t nwords = 1ULL << n;
    uint8_t *bm = calloc(nwords / 8 + 1, 1);
    uint64_t x[B], w[B];
    for (uint64_t base = part * B; base < total; base += parts * B) {
        for (int j = 0; j < B; j++) { x[j] = base + j; w[j] = 0; }
        for (int t = 0; t <= 2 * n - 2; t++) {
            uint64_t b = t & 1;
            if (!b) { int k = t >> 1; for (int j = 0; j < B; j++) w[j] |= (x[j] & 1) << k; }
            if (t < 2 * n - 2) for (int j = 0; j < B; j++) x[j] = ((x[j] << 1) | b) ^ (x[j] | (x[j] >> 1));
        }
        for (int j = 0; j < B; j++) if (base + j < total) bm[w[j] >> 3] |= 1 << (w[j] & 7);
    }
    FILE *f = fopen(argv[4], "wb"); fwrite(bm, 1, nwords / 8 + 1, f); fclose(f);
    return 0;
}
