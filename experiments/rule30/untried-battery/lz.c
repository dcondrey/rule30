/* Lempel-Ziv (1976) complexity of a binary sequence, Kaspar-Schuster algorithm.
 *   cc -O2 -o lz lz.c ; ./lz file PATH N | ./lz rand SEED N | ./lz perm PATH N | ./lz tm N
 * Prints "N c(N)" for N = 2^k, k >= 10, and N. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static uint64_t s[4];
static uint64_t rotl(uint64_t x, int k) { return (x << k) | (x >> (64 - k)); }
static uint64_t xo(void) { uint64_t r = rotl(s[1] * 5, 7) * 9, t = s[1] << 17; s[2] ^= s[0]; s[3] ^= s[1]; s[1] ^= s[2]; s[0] ^= s[3]; s[2] ^= t; s[3] = rotl(s[3], 45); return r; }
static uint64_t sm(uint64_t *x) { uint64_t z = (*x += 0x9e3779b97f4a7c15ULL); z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL; z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL; return z ^ (z >> 31); }
typedef struct { int32_t len, link, nx[2]; } St;
/* LZ76 phrase count in one pass over the online suffix automaton: after appending x[q], the phrase ending at q is the shortest
 * s[p..q] that has no occurrence ending before q, i.e. len(link(last)) < q - p + 1 (longest repeated suffix shorter than the candidate). */
static void lz_profile(const uint8_t *x, long n, long first_cp) {
    St *a = malloc((size_t)(2 * n + 2) * sizeof(St)); int32_t sz = 1, last = 0;
    a[0].len = 0; a[0].link = -1; a[0].nx[0] = a[0].nx[1] = -1;
    long c = 0, p = 0, cp = first_cp;
    for (long q = 0; q < n; q++) {
        int ch = x[q];
        int32_t cur = sz++; a[cur].len = a[last].len + 1; a[cur].nx[0] = a[cur].nx[1] = -1;
        int32_t pp = last;
        while (pp >= 0 && a[pp].nx[ch] < 0) { a[pp].nx[ch] = cur; pp = a[pp].link; }
        if (pp < 0) a[cur].link = 0;
        else {
            int32_t qq = a[pp].nx[ch];
            if (a[pp].len + 1 == a[qq].len) a[cur].link = qq;
            else {
                int32_t cl = sz++; a[cl] = a[qq]; a[cl].len = a[pp].len + 1;
                while (pp >= 0 && a[pp].nx[ch] == qq) { a[pp].nx[ch] = cl; pp = a[pp].link; }
                a[qq].link = a[cur].link = cl;
            }
        }
        last = cur;
        if (a[a[last].link].len < q - p + 1) { c++; p = q + 1; }
        if (q + 1 == cp) {
            long cc = c + (p < q + 1 ? 1 : 0);   /* an unfinished tail counts as one phrase */
            printf("%ld %ld\n", q + 1, cc); cp <<= 1;
        }
    }
    if (n & (n - 1)) { long cc = c + (p < n ? 1 : 0); printf("%ld %ld\n", n, cc); }
    free(a);
}
int main(int argc, char **argv) {
    const char *mode = argv[1]; long N = (!strcmp(mode, "tm")) ? atol(argv[2]) : atol(argv[3]);
    uint8_t *b = malloc(N);
    if (!strcmp(mode, "file") || !strcmp(mode, "perm")) {
        FILE *f = fopen(argv[2], "rb"); if (!f) return 1; long nb = (N + 7) / 8; uint8_t *buf = malloc(nb);
        if ((long)fread(buf, 1, nb, f) != nb) return 1; fclose(f);
        for (long i = 0; i < N; i++) b[i] = (buf[i >> 3] >> (7 - (i & 7))) & 1;
        if (!strcmp(mode, "perm")) { uint64_t sd = 777; for (long i = N - 1; i > 0; i--) { long j = sm(&sd) % (i + 1); uint8_t t = b[i]; b[i] = b[j]; b[j] = t; } }
    } else if (!strcmp(mode, "rand")) {
        uint64_t sd = strtoull(argv[2], 0, 10); for (int i = 0; i < 4; i++) s[i] = sm(&sd);
        for (long i = 0; i < N; i += 64) { uint64_t r = xo(); for (int q = 0; q < 64 && i + q < N; q++) b[i + q] = (r >> q) & 1; }
    } else if (!strcmp(mode, "tm")) { for (long i = 0; i < N; i++) b[i] = __builtin_popcountl(i) & 1; }
    else return 2;
    lz_profile(b, N, 1024);
    return 0;
}
