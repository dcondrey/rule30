/* Exhaustive width census of the right driven half-line on one zero residue class.
 *
 * Usage: enum_width WORD RESIDUE WMAX H RULE [Q]
 *   Right cells 1..; cell 0 is the drive x_0(t) = WORD[t mod p]; every seed of bit length <= WMAX (cell j = bit j-1)
 *   is simulated bit-sliced for H steps under Rule RULE (30, 210 or 90).  On the class t = RESIDUE mod p it records
 *   the trace s_i = x_1(RESIDUE + i p), and per seed:
 *     L_empty  last class time at which x_1 differs from the empty seed's x_1 (-1 if never)
 *     L_settle least period q <= Q (in class steps) holding on the second half of the trace (q at most a third of that half), and the last class
 *              time at which s_i != s_(i+q); unsettled when no q <= Q holds on the second half
 *     eventual value class: constant 0, constant 1, period > 1, unsettled
 *   Output, one line per bit length w (seeds with top bit w-1; w = 0 is the empty seed): counts, the maxima and a
 *   seed attaining each maximum.  Cumulative maxima over widths <= W are taken by the reader.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static inline uint64_t step(int rule, uint64_t l, uint64_t m, uint64_t r) {
    if (rule == 30) return l ^ (m | r);
    if (rule == 210) return l ^ (r & ~m);
    return l ^ r; /* 90 */
}

int main(int argc, char **argv) {
    if (argc < 6) { fprintf(stderr, "usage\n"); return 2; }
    const char *word = argv[1];
    int p = (int)strlen(word), res = atoi(argv[2]), WMAX = atoi(argv[3]), H = atoi(argv[4]), rule = atoi(argv[5]);
    int Q = argc > 6 ? atoi(argv[6]) : 64;
    int M = WMAX + H + 4;
    int n = 0; for (int t = res; t <= H; t += p) n++;
    uint64_t *a = calloc(M, 8), *b = calloc(M, 8), *tr = calloc(n, 8);
    uint8_t *emp = calloc(n, 1);
    uint64_t nseeds = 1ULL << WMAX, lanes = (nseeds + 63) / 64;
    /* per width stats */
    long cnt[64] = {0}, unset[64] = {0}, c0[64] = {0}, c1[64] = {0}, cper[64] = {0};
    long Le[64], Ls[64]; uint64_t Les[64], Lss[64];
    for (int w = 0; w < 64; w++) { Le[w] = Ls[w] = -2; Les[w] = Lss[w] = 0; }
    int empty_done = 0;
    for (uint64_t lane = 0; lane < lanes; lane++) {
        memset(a, 0, M * 8); memset(b, 0, M * 8);
        for (int j = 0; j < WMAX; j++) {
            uint64_t v = 0;
            for (int k = 0; k < 64; k++) { uint64_t s = lane * 64 + k; if (s < nseeds && ((s >> j) & 1)) v |= 1ULL << k; }
            a[j + 1] = v;
        }
        int ci = 0;
        for (int t = 0; t <= H; t++) {
            a[0] = word[t % p] == '1' ? ~0ULL : 0ULL;
            if (t % p == res && t >= res) tr[ci++] = a[1];
            if (t == H) break;
            int lim = WMAX + t + 2; if (lim > M - 2) lim = M - 2;
            b[0] = 0;
            for (int i = 1; i <= lim; i++) b[i] = step(rule, a[i - 1], a[i], a[i + 1]);
            uint64_t *tmp = a; a = b; b = tmp;
        }
        if (!empty_done) { for (int i = 0; i < n; i++) emp[i] = tr[i] & 1; empty_done = 1; }
        for (int k = 0; k < 64; k++) {
            uint64_t s = lane * 64 + k; if (s >= nseeds) break;
            int w = 0; while (w < 64 && (s >> w)) w++;
            cnt[w]++;
            long le = -1;
            for (int i = n - 1; i >= 0; i--) if ((int)((tr[i] >> k) & 1) != emp[i]) { le = res + (long)i * p; break; }
            if (le > Le[w]) { Le[w] = le; Les[w] = s; }
            int q, h = n / 2, found = 0;
            for (q = 1; q <= Q && h + 3 * q <= n; q++) { /* at least three repeats on the second half */
                int ok = 1;
                for (int i = h; i + q < n; i++) if (((tr[i] >> k) & 1) != ((tr[i + q] >> k) & 1)) { ok = 0; break; }
                if (ok) { found = 1; break; }
            }
            if (!found) { unset[w]++; continue; }
            long ls = -1;
            for (int i = n - q - 1; i >= 0; i--) if (((tr[i] >> k) & 1) != ((tr[i + q] >> k) & 1)) { ls = res + (long)i * p; break; }
            if (ls > Ls[w]) { Ls[w] = ls; Lss[w] = s; }
            if (q == 1) { if ((tr[n - 1] >> k) & 1) c1[w]++; else c0[w]++; } else cper[w]++;
        }
    }
    printf("{\"word\":\"%s\",\"residue\":%d,\"WMAX\":%d,\"H\":%d,\"rule\":%d,\"Q\":%d,\"class_samples\":%d,\"empty_tail\":\"", word, res, WMAX, H, rule, Q, n);
    for (int i = (n > 40 ? n - 40 : 0); i < n; i++) putchar('0' + emp[i]);
    printf("\",\"by_bitlength\":[");
    for (int w = 0; w <= WMAX; w++)
        printf("%s{\"w\":%d,\"seeds\":%ld,\"L_empty\":%ld,\"L_empty_seed\":%llu,\"L_settle\":%ld,\"L_settle_seed\":%llu,\"unsettled\":%ld,\"const0\":%ld,\"const1\":%ld,\"periodic\":%ld}",
               w ? "," : "", w, cnt[w], Le[w], (unsigned long long)Les[w], Ls[w], (unsigned long long)Lss[w], unset[w], c0[w], c1[w], cper[w]);
    printf("]}\n");
    return 0;
}
