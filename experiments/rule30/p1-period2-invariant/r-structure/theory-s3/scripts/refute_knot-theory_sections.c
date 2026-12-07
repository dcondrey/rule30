/* Exact section signatures for the zero-wall Rule 30 trace automorphism, independent of the
 * numpy oracle in refute_knot-theory_recheck.py.
 *
 * For each prefix u (bit j-1 = x_j) read from stdin, prints "u h1 h2": two independent 64-bit
 * hashes of the table y -> F^n(u y)_(1..2n), y in {0,1}^(2n). Equal sections iff equal tables
 * (exact section criterion, refute-knot-theory.md item 4).
 * Optional L < 2n: table y -> F^n(u y)_(1..L), y in {0,1}^L (y beyond L zero). Distinct tables
 * still mean distinct sections, so distinct counts are rigorous lower bounds; equal tables do not
 * certify equal sections.
 * Build: cc -O3 -o sections refute_knot-theory_sections.c
 * Usage: sections N [L] < prefixes.txt
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

static uint64_t mix(uint64_t z) {
    z += 0x9e3779b97f4a7c15ULL;
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    return z ^ (z >> 31);
}

int main(int argc, char **argv) {
    if (argc != 2 && argc != 3) {
        fprintf(stderr, "usage: sections N [L] < prefixes\n");
        return 2;
    }
    int n = atoi(argv[1]);
    if (n < 1 || n > 40) {
        fprintf(stderr, "N must be in 1..40\n");
        return 2;
    }
    int L = argc == 3 ? atoi(argv[2]) : 2 * n;
    if (L < 1 || L > 2 * n || n + L > 62) {
        fprintf(stderr, "L must be in 1..2N with N+L <= 62\n");
        return 2;
    }
    const uint64_t wmask = (1ULL << (n + L)) - 1;
    const uint64_t omask = (1ULL << L) - 1;
    const uint64_t ny = 1ULL << L;
    unsigned long long u;
    while (scanf("%llu", &u) == 1) {
        if (u >> n) {
            fprintf(stderr, "prefix %llu wider than %d\n", u, n);
            return 2;
        }
        uint64_t h1 = 0x243f6a8885a308d3ULL, h2 = 0x13198a2e03707344ULL;
        for (uint64_t y = 0; y < ny; y++) {
            uint64_t X = (y << n) | u;
            for (int s = 0; s < n; s++)
                X = ((X >> 1) ^ (X | (X << 1))) & wmask;
            X &= omask;
            h1 = mix(h1 ^ X) + y;
            h2 = (h2 ^ X) * 0x100000001b3ULL ^ (h2 >> 29);
        }
        printf("%llu %016llx %016llx\n", u, (unsigned long long)h1, (unsigned long long)h2);
    }
    return 0;
}
