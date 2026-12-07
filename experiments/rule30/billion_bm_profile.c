/* billion_bm_profile.c -- Berlekamp-Massey linear-complexity PROFILE of a packed
 * bitstream, bit-parallel over 64-bit limbs.
 *
 * The a18 arm ran the same profile in Python bigints to n = 2^18 = 262,144.
 * This is the identical recurrence over uint64 limbs so the depth is bounded by
 * the O(n^2) work rather than by bigint overhead.
 *
 * Statistics, at every checkpoint n:
 *   L(n)     linear complexity of the first n bits
 *   J(n)     number of profile jumps in [1,n]
 *   Hbar(n)  mean jump height
 *   Sdef(n)  sum_{m<=n} (ceil(m/2) - L(m)), an exact non-negative integer
 *
 * Sdef is reported in place of the a18 statistic D(n) = (1/n) sum (L(m) - m/2).
 * For even n the two are the same number: sum_{m<=n} (ceil(m/2) - m/2) = n/4,
 * so D(n) = 1/4 - Sdef(n)/n identically. D = 0.25 therefore says only that the
 * profile is the exact staircase L(m) = ceil(m/2); it is an integer indicator
 * rescaled by 1/n, not a statistic with a spread. Sdef states the same content
 * without the rescaling that hides it.
 *
 * Input is a packed bitstream, LSB-first within each byte, matching
 * experiments/rule30-subword-extended/rule30_center_8388608.bin.
 *
 * Build: cc -O3 -march=native -o billion_bm_profile billion_bm_profile.c
 * Usage: ./billion_bm_profile <bits.bin> <n_max> <label>
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

static double now(void) {
    struct timespec ts; clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec + ts.tv_nsec * 1e-9;
}

static inline int getbit(const unsigned char *d, uint64_t i) {
    return (d[i >> 3] >> (i & 7)) & 1;
}

/* dst ^= src << s, over `nl` limbs of dst. */
static void xor_shifted(uint64_t *dst, const uint64_t *src, uint64_t s, uint64_t nl) {
    uint64_t w = s >> 6, b = s & 63;
    if (b == 0) {
        for (uint64_t i = nl; i-- > w; ) dst[i] ^= src[i - w];
    } else {
        for (uint64_t i = nl; i-- > w; ) {
            uint64_t lo = src[i - w] << b;
            uint64_t hi = (i - w >= 1) ? (src[i - w - 1] >> (64 - b)) : 0;
            dst[i] ^= lo | hi;
        }
    }
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: %s <bits.bin> <n_max> <label>\n", argv[0]); return 2; }
    const char *path = argv[1];
    uint64_t N = strtoull(argv[2], NULL, 10);
    const char *label = argv[3];

    FILE *f = fopen(path, "rb");
    if (!f) { perror("fopen"); return 1; }
    fseek(f, 0, SEEK_END); long fsz = ftell(f); fseek(f, 0, SEEK_SET);
    uint64_t need = (N + 7) / 8;
    if ((uint64_t)fsz < need) { fprintf(stderr, "file holds %lld bits, need %llu\n",
                                        (long long)fsz * 8, (unsigned long long)N); return 1; }
    unsigned char *data = malloc(need);
    if (fread(data, 1, need, f) != need) { perror("fread"); return 1; }
    fclose(f);

    /* deg(C) <= L <= n/2 + 1 throughout, and only the low L+1 bits of R are read. */
    uint64_t nl_max = N / 2 / 64 + 4;
    uint64_t *C = calloc(nl_max, 8), *B = calloc(nl_max, 8);
    uint64_t *R = calloc(nl_max, 8), *Tp = calloc(nl_max, 8);
    if (!C || !B || !R || !Tp) { fprintf(stderr, "alloc failed\n"); return 1; }
    C[0] = 1; B[0] = 1;

    uint64_t L = 0, J = 0, Hsum = 0, Sdef = 0;
    int64_t m = -1;
    double t0 = now();

    printf("{\n \"label\": \"%s\",\n \"source\": \"%s\",\n \"n_max\": %llu,\n \"rows\": [\n",
           label, path, (unsigned long long)N);
    int first = 1;
    uint64_t next_ckpt = 1024;

    for (uint64_t n = 0; n < N; n++) {
        uint64_t nl = L / 64 + 2;
        if (nl > nl_max) nl = nl_max;

        /* R <<= 1 | bit, over nl limbs (high limb first so the carry chain is correct). */
        for (uint64_t i = nl; i-- > 1; ) R[i] = (R[i] << 1) | (R[i - 1] >> 63);
        R[0] = (R[0] << 1) | (uint64_t)getbit(data, n);

        /* d = parity(popcount(C & R)); parity is XOR-linear, so fold then count once. */
        uint64_t acc = 0;
        for (uint64_t i = 0; i < nl; i++) acc ^= C[i] & R[i];
        int d = __builtin_popcountll(acc) & 1;

        if (d) {
            uint64_t nl2 = (n + 1) / 64 + 3;
            if (nl2 > nl_max) nl2 = nl_max;
            memcpy(Tp, C, nl2 * 8);
            xor_shifted(C, B, (uint64_t)((int64_t)n - m), nl2);
            if (2 * L <= n) {
                J++; Hsum += (n + 1 - 2 * L);
                L = n + 1 - L;
                uint64_t *sw = B; B = Tp; Tp = sw;
                m = (int64_t)n;
            }
        }
        Sdef += ((n + 2) / 2) - L;   /* ceil((n+1)/2) - L(n+1) */

        if (n + 1 == next_ckpt || n + 1 == N) {
            uint64_t k = n + 1;
            printf("%s  {\"n\": %llu, \"L\": %llu, \"L_over_half_n\": %.9f, \"J\": %llu, "
                   "\"Hbar\": %.9f, \"Sdef\": %llu, \"D\": %.12f, \"elapsed_s\": %.1f}",
                   first ? "" : ",\n", (unsigned long long)k, (unsigned long long)L,
                   (double)L / ((double)k / 2.0), (unsigned long long)J,
                   J ? (double)Hsum / (double)J : 0.0, (unsigned long long)Sdef,
                   0.25 - (double)Sdef / (double)k, now() - t0);
            fflush(stdout);
            first = 0;
            if (n + 1 == next_ckpt) next_ckpt <<= 1;
        }
    }
    printf("\n ],\n \"seconds\": %.1f\n}\n", now() - t0);
    fprintf(stderr, "%s: n=%llu L=%llu J=%llu Sdef=%llu (%.1fs)\n",
            label, (unsigned long long)N, (unsigned long long)L,
            (unsigned long long)J, (unsigned long long)Sdef, now() - t0);
    return 0;
}
