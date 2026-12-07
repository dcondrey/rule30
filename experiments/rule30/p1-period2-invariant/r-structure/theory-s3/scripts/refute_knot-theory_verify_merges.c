/* Collision-free check of section merges. Reads lines "u v" (prefixes of length N, bit j-1 = x_j)
 * and prints "u v equal" iff F^n(u y)_(1..2n) = F^n(v y)_(1..2n) for every y in {0,1}^(2n)
 * (exact section criterion), else "u v differ y" with the first separating y.
 * Build: cc -O3 -o verify_merges refute_knot-theory_verify_merges.c
 * Usage: verify_merges N < pairs.txt
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv) {
    if (argc != 2) {
        fprintf(stderr, "usage: verify_merges N < pairs\n");
        return 2;
    }
    int n = atoi(argv[1]);
    if (n < 1 || n > 20) {
        fprintf(stderr, "N must be in 1..20\n");
        return 2;
    }
    const uint64_t wmask = (1ULL << (3 * n)) - 1;
    const uint64_t omask = (1ULL << (2 * n)) - 1;
    const uint64_t ny = 1ULL << (2 * n);
    unsigned long long u, v;
    while (scanf("%llu %llu", &u, &v) == 2) {
        uint64_t y;
        for (y = 0; y < ny; y++) {
            uint64_t X = (y << n) | u, Z = (y << n) | v;
            for (int s = 0; s < n; s++) {
                X = ((X >> 1) ^ (X | (X << 1))) & wmask;
                Z = ((Z >> 1) ^ (Z | (Z << 1))) & wmask;
            }
            if ((X ^ Z) & omask)
                break;
        }
        if (y == ny)
            printf("%llu %llu equal\n", u, v);
        else
            printf("%llu %llu differ %llu\n", u, v, (unsigned long long)y);
    }
    return 0;
}
