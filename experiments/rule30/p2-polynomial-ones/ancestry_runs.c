/* Exhaustive over all nonzero Rule 30 rows y supported in [-r, r]:
 *   Z(r, s) = max over y of the number of consecutive centre zeros starting at time s
 *             (c_s = ... = c_{s+Z-1} = 0), for 0 <= s < S.
 * F^s(y) has support radius <= r + s, so thm:horizon gives Z(r, s) <= 2*ceil((r+s)/2) + 1.
 * At s = 0 the program also counts extremizers with x_0 = 0 (thm:horizon: 2^r - 1 attain
 * horizon 2*ceil(r/2), i.e. run length 2*ceil(r/2)+1), and the 1-run analogue (2^r attain q).
 * Usage: ancestry_runs r S K   (simulate K steps; runs reaching K are reported as truncated). */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#define NW 40
int main(int argc, char **argv) {
    int r = atoi(argv[1]), S = atoi(argv[2]), K = atoi(argv[3]);
    long off = r + K + 2;
    int nw = (int)((2 * off + 2) / 64) + 2;
    if (nw > NW) { fprintf(stderr, "too wide\n"); return 2; }
    long *Z = calloc(S, sizeof(long));
    long *Zcnt = calloc(S, sizeof(long));
    int trunc = 0;
    long ext0 = 0, ext1 = 0;
    long maxh0 = -1, maxh1 = -1;
    unsigned char *c = malloc(K + 1);
    uint64_t total = 1ULL << (2 * r + 1);
    for (uint64_t y = 1; y < total; y++) {
        uint64_t a[NW] = {0}, b[NW] = {0};
        for (int i = 0; i < 2 * r + 1; i++)
            if ((y >> i) & 1) { long p = off - r + i; a[p >> 6] |= 1ULL << (p & 63); }
        for (int t = 0; t <= K; t++) {
            c[t] = (a[off >> 6] >> (off & 63)) & 1;
            if (t == K) break;
            for (int w = 0; w < nw; w++) {
                uint64_t x = a[w], prev = w ? a[w - 1] : 0, next = w + 1 < nw ? a[w + 1] : 0;
                b[w] = ((x << 1) | (prev >> 63)) ^ (x | ((x >> 1) | (next << 63)));
            }
            for (int w = 0; w < nw; w++) a[w] = b[w];
        }
        /* zero run lengths from each s */
        long run = 0;
        static long runat[1 << 14];
        for (int t = K; t >= 0; t--) { run = c[t] ? 0 : run + 1; runat[t] = run; }
        for (int s = 0; s < S; s++) {
            if (s + runat[s] > K) trunc = 1;
            if (runat[s] > Z[s]) { Z[s] = runat[s]; Zcnt[s] = 1; }
            else if (runat[s] == Z[s] && runat[s] > 0) Zcnt[s]++;
        }
        /* s = 0 horizon checks, restricted as in thm:horizon / thm:onehorizon */
        if (c[0] == 0) {
            long h = runat[0] - 1;
            if (h > maxh0) { maxh0 = h; ext0 = 1; } else if (h == maxh0) ext0++;
        } else {
            long len = 0; while (len <= K && c[len]) len++;
            long h = len - 1;
            if (h > maxh1) { maxh1 = h; ext1 = 1; } else if (h == maxh1) ext1++;
        }
    }
    long q0 = (r % 2) ? r + 1 : r;        /* 2*ceil(r/2) */
    long q1 = (r % 2) ? r : r + 1;        /* least even > r, minus 1 */
    printf("r=%d horizon0 max=%ld (thm %ld) extremizers=%ld (thm %llu) | horizon1 max=%ld (thm %ld) extremizers=%ld (thm %llu)%s\n",
           r, maxh0, q0, ext0, (1ULL << r) - 1, maxh1, q1, ext1, 1ULL << r, trunc ? " TRUNCATED" : "");
    printf("r=%d s:Z(r,s)/bound(r+s):", r);
    for (int s = 0; s < S; s++) printf(" %d:%ld/%d", s, Z[s], 2 * ((r + s + 1) / 2) + 1);
    printf("\n");
    return 0;
}
