/* billion_subword.c -- exact factor complexity p(n) for n = 1..64 and the exact
 * longest repeated factor L of a packed bitstream, at 10^9 bits.
 *
 * Extends experiments/rule30-subword-extended/analyze.c in the two places that
 * block a 10^9-bit run:
 *
 *  1. analyze.c reports `L_is_only_a_lower_bound` when the longest repeat
 *     reaches the 64-bit window width. The repo's own fit is L(N) ~ 2 log2 N,
 *     which is ~59.8 at N = 10^9, so the cap is one to three bits of headroom
 *     and a hit turns the headline exclusion from a value into a lower bound.
 *     Widening the key to 128 bits would double 16 GB to 32 GB and not fit, so
 *     instead a 64-bit collision is ESCALATED: the duplicated window values are
 *     collected, their start positions recovered in one O(N) rescan, and each
 *     colliding pair extended bit by bit in the source. Exact L at any length,
 *     O(1) extra memory.
 *
 *  2. analyze.c takes 64 masked passes over the sorted array to get p(1..64).
 *     Here one pass builds the histogram of adjacent common-prefix lengths
 *     cp[i] = clz(w[i-1] XOR w[i]). Distinct top-n-bit values = 1 + #{i : cp[i] < n},
 *     so a single 65-bin histogram answers every n at once, and its maximum
 *     occupied bin IS L. Eight times less memory traffic over an 8 GB array.
 *
 * Input is packed LSB-first within each byte, matching
 * experiments/rule30-subword-extended/rule30_center_8388608.bin.
 *
 * Build: cc -O3 -march=native -o billion_subword billion_subword.c
 * Usage: ./billion_subword <bits.bin> <n_bits> [label]
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

/* Pairs compared per duplicated-window group. A periodic input puts millions of
 * positions in one group and the all-pairs comparison is quadratic in that count,
 * so it is capped and the cap is REPORTED rather than silently truncating L. */
#define GROUP_CAP 4096

static double now(void) {
    struct timespec ts; clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec + ts.tv_nsec * 1e-9;
}

static inline int getbit(const unsigned char *d, uint64_t i) {
    return (d[i >> 3] >> (i & 7)) & 1;
}

/* LSD radix sort, 8 passes of 8 bits. */
static void radix_sort(uint64_t *a, uint64_t *tmp, uint64_t n) {
    uint64_t *src = a, *dst = tmp;
    for (int pass = 0; pass < 8; pass++) {
        uint64_t cnt[256] = {0};
        int sh = pass * 8;
        for (uint64_t i = 0; i < n; i++) cnt[(src[i] >> sh) & 0xFF]++;
        uint64_t s = 0;
        for (int k = 0; k < 256; k++) { uint64_t c = cnt[k]; cnt[k] = s; s += c; }
        for (uint64_t i = 0; i < n; i++) dst[cnt[(src[i] >> sh) & 0xFF]++] = src[i];
        uint64_t *t = src; src = dst; dst = t;
    }
    if (src != a) memcpy(a, src, n * sizeof(uint64_t));
}

static int present(const uint64_t *w, uint64_t m, uint64_t key, int n) {
    uint64_t mask = (n == 64) ? ~0ULL : (~0ULL << (64 - n));
    uint64_t lo = 0, hi = m;
    while (lo < hi) {
        uint64_t mid = lo + (hi - lo) / 2;
        if ((w[mid] & mask) < key) lo = mid + 1; else hi = mid;
    }
    return lo < m && (w[lo] & mask) == key;
}

/* How far do the suffixes at a and b agree, capped at cap? */
static uint64_t match_len(const unsigned char *d, uint64_t N, uint64_t a, uint64_t b, uint64_t cap) {
    uint64_t k = 0;
    while (a + k < N && b + k < N && k < cap && getbit(d, a + k) == getbit(d, b + k)) k++;
    return k;
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: %s <bits.bin> <n_bits> [label]\n", argv[0]); return 2; }
    const char *label = (argc > 3) ? argv[3] : "run";
    uint64_t N = strtoull(argv[2], NULL, 10);

    FILE *f = fopen(argv[1], "rb");
    if (!f) { perror("fopen"); return 1; }
    uint64_t need = (N + 7) / 8;
    fseek(f, 0, SEEK_END); long fsz = ftell(f); fseek(f, 0, SEEK_SET);
    if ((uint64_t)fsz < need) { fprintf(stderr, "file holds %lld bits, need %llu\n",
                                        (long long)fsz * 8, (unsigned long long)N); return 1; }
    unsigned char *data = malloc(need);
    if (fread(data, 1, need, f) != need) { perror("fread"); return 1; }
    fclose(f);

    if (N < 128) { fprintf(stderr, "prefix too short\n"); return 1; }
    uint64_t M = N - 63;                       /* positions with a full 64-bit window */
    double t0 = now();
    fprintf(stderr, "[%s] N=%llu M=%llu  need %.1f GB\n", label,
            (unsigned long long)N, (unsigned long long)M, 2.0 * M * 8 / 1e9);

    uint64_t *w = malloc(M * 8), *tmp = malloc(M * 8);
    if (!w || !tmp) { fprintf(stderr, "alloc %.1f GB failed\n", 2.0 * M * 8 / 1e9); return 1; }

    uint64_t cur = 0;
    for (int k = 0; k < 64; k++) cur = (cur << 1) | (uint64_t)getbit(data, k);
    w[0] = cur;
    for (uint64_t i = 1; i < M; i++) { cur = (cur << 1) | (uint64_t)getbit(data, i + 63); w[i] = cur; }
    fprintf(stderr, "[%s] windows built (%.1fs)\n", label, now() - t0);

    radix_sort(w, tmp, M);
    free(tmp);
    fprintf(stderr, "[%s] sorted (%.1fs)\n", label, now() - t0);

    /* One pass: histogram of adjacent common-prefix lengths. */
    uint64_t hist[65] = {0};
    for (uint64_t i = 1; i < M; i++) {
        uint64_t x = w[i - 1] ^ w[i];
        hist[x ? (uint64_t)__builtin_clzll(x) : 64]++;
    }
    int L = 0;
    for (int c = 64; c >= 0; c--) if (hist[c]) { L = c; break; }
    fprintf(stderr, "[%s] histogram done, L(64-capped) = %d (%.1fs)\n", label, L, now() - t0);

    /* Escalate an L that saturates the window width. */
    int escalated = 0, group_cap_hit = 0;
    uint64_t exact_L = (uint64_t)L, n_dup_values = 0;
    if (hist[64]) {
        escalated = 1;
        uint64_t cap_dups = hist[64] + 1, nd = 0;
        uint64_t *dups = malloc(cap_dups * 8);
        for (uint64_t i = 1; i < M; i++)
            if (w[i] == w[i - 1] && (nd == 0 || dups[nd - 1] != w[i])) dups[nd++] = w[i];
        n_dup_values = nd;
        fprintf(stderr, "[%s] %llu duplicated 64-bit windows; rescanning for positions\n",
                label, (unsigned long long)nd);
        /* Two O(N) rescans: count occurrences per duplicated value, then collect them.
         * L is the max LCE over ALL pairs sharing a 64-bit prefix, so every pair inside a
         * group must be compared -- comparing each occurrence against the group's FIRST
         * only is wrong as soon as a value occurs three or more times, since the longest
         * extension need not involve the earliest occurrence. */
        uint64_t *cnt = calloc(nd, 8), *fill = calloc(nd, 8), *pos = NULL, total_occ = 0;

        #define DUP_SCAN(BODY) do {                                                       \
            cur = 0;                                                                      \
            for (int k = 0; k < 64; k++) cur = (cur << 1) | (uint64_t)getbit(data, k);     \
            for (uint64_t i = 0; i < M; i++) {                                            \
                if (i) cur = (cur << 1) | (uint64_t)getbit(data, i + 63);                 \
                uint64_t lo = 0, hi = nd;                                                 \
                while (lo < hi) { uint64_t mid = lo + (hi - lo) / 2;                      \
                                  if (dups[mid] < cur) lo = mid + 1; else hi = mid; }     \
                if (lo < nd && dups[lo] == cur) { BODY; }                                 \
            }                                                                             \
        } while (0)

        DUP_SCAN(cnt[lo]++);
        for (uint64_t g = 0; g < nd; g++) total_occ += cnt[g];
        pos = malloc(total_occ * 8);
        uint64_t *gstart = malloc(nd * 8);
        for (uint64_t g = 0, s = 0; g < nd; g++) { gstart[g] = s; s += cnt[g]; }
        DUP_SCAN(pos[gstart[lo] + fill[lo]++] = i);

        uint64_t best = 64;
        for (uint64_t g = 0; g < nd; g++) {
            uint64_t c = cnt[g];
            if (c > GROUP_CAP) { group_cap_hit = 1; c = GROUP_CAP; }
            for (uint64_t a = 0; a < c; a++)
                for (uint64_t b = a + 1; b < c; b++) {
                    uint64_t ml = match_len(data, N, pos[gstart[g] + a], pos[gstart[g] + b], N);
                    if (ml > best) best = ml;
                }
        }
        exact_L = best;
        #undef DUP_SCAN
        free(dups); free(cnt); free(fill); free(gstart); free(pos);
        fprintf(stderr, "[%s] escalated exact L = %llu (%.1fs)\n", label,
                (unsigned long long)exact_L, now() - t0);
    }

    /* p(n) = 1 + #{i : cp[i] < n}, plus the <=63 tail windows folded in exactly. */
    printf("{\n \"label\": \"%s\",\n \"prefix_length\": %llu,\n \"full_window_positions\": %llu,\n",
           label, (unsigned long long)N, (unsigned long long)M);
    printf(" \"rows\": [\n");
    uint64_t best_p = 0, running = 0; int best_n = 0, all_exceed = 1;
    for (int n = 1; n <= 64; n++) {
        running += hist[n - 1];
        uint64_t distinct = 1 + running;
        uint64_t extra = 0, tailvals[64]; int tn = 0;
        for (uint64_t i = M; i + (uint64_t)n <= N; i++) {
            uint64_t v = 0;
            for (int k = 0; k < n; k++) v = (v << 1) | (uint64_t)getbit(data, i + k);
            v <<= (64 - n);
            if (present(w, M, v, n)) continue;
            int dup = 0;
            for (int j = 0; j < tn; j++) if (tailvals[j] == v) { dup = 1; break; }
            if (!dup && tn < 64) tailvals[tn++] = v;
        }
        extra = (uint64_t)tn;
        uint64_t p = distinct + extra, avail = N - (uint64_t)n + 1;
        if (p > best_p) { best_p = p; best_n = n; }
        if (p <= (uint64_t)n) all_exceed = 0;
        printf("  {\"n\": %d, \"p_n\": %llu, \"windows_available\": %llu, \"saturation\": %.12f, "
               "\"exceeds_n\": %s}%s\n", n, (unsigned long long)p, (unsigned long long)avail,
               (double)p / (double)avail, p > (uint64_t)n ? "true" : "false", n == 64 ? "" : ",");
    }
    printf(" ],\n");
    printf(" \"longest_repeated_factor_L\": %llu,\n", (unsigned long long)exact_L);
    printf(" \"L_escalated_past_64\": %s,\n", escalated ? "true" : "false");
    printf(" \"duplicated_64bit_window_values\": %llu,\n", (unsigned long long)n_dup_values);
    printf(" \"escalation_group_cap_hit\": %s,\n", group_cap_hit ? "true" : "false");
    printf(" \"max_p_n\": %llu,\n \"argmax_n\": %d,\n", (unsigned long long)best_p, best_n);
    printf(" \"max_p_n_is_over_n_le_64_only\": %s,\n", escalated ? "true" : "false");
    printf(" \"all_n_1_to_64_exceed_n\": %s,\n", all_exceed ? "true" : "false");
    /* The exclusion comes from the lemma max_n p(n) = N - L (RESULTS-subword-complexity-
     * extended.md section 2), whose argmax is n = L+1. When L >= 64 that argmax is outside
     * the n <= 64 the p(n) table covers, so best_p is then a max over a truncated range and
     * understates it; N - L is right in both cases and is what is reported. */
    printf(" \"excluded_preperiod_plus_period_at_or_below\": %llu,\n",
           (unsigned long long)(N - exact_L - 1));
    printf(" \"N_minus_L\": %llu,\n", (unsigned long long)(N - exact_L));
    printf(" \"elapsed_s\": %.1f\n}\n", now() - t0);
    fprintf(stderr, "[%s] done L=%llu max_p=%llu argmax=%d (%.1fs)\n", label,
            (unsigned long long)exact_L, (unsigned long long)best_p, best_n, now() - t0);
    return 0;
}
