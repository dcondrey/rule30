/* Maximum order complexity profile of a binary sequence by the suffix automaton (Blumer et al. 1985; Jansen 1989).
 *   cc -O2 -o moc moc.c
 *   ./moc file PATH N          bits MSB-first from PATH
 *   ./moc shuf PATH N          same, block-permuted in blocks of 4096 bits (fixed seed)
 *   ./moc perm PATH N          same, all bits uniformly permuted (fixed seed)
 *   ./moc rand SEED N          i.i.d. fair bits, xoshiro256** seeded by splitmix64(SEED)
 *   ./moc tm N | ./moc per7 N  controls
 * Output: "N M" at N = 2^k (k >= 8), at N itself, and every time with argument "all" as a final word.
 * M(j+1) = 1 + max over i <= j of L_i, L_i = the longest suffix u of s[0..i) occurring earlier followed by the symbol 1-s_i. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct { int32_t len, link, nx[2]; } St;
static uint64_t s[4];
static uint64_t rotl(uint64_t x, int k) { return (x << k) | (x >> (64 - k)); }
static uint64_t xo(void) { uint64_t r = rotl(s[1] * 5, 7) * 9, t = s[1] << 17; s[2] ^= s[0]; s[3] ^= s[1]; s[1] ^= s[2]; s[0] ^= s[3]; s[2] ^= t; s[3] = rotl(s[3], 45); return r; }
static uint64_t sm(uint64_t *x) { uint64_t z = (*x += 0x9e3779b97f4a7c15ULL); z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL; z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL; return z ^ (z >> 31); }

int main(int argc, char **argv) {
    if (argc < 3) return 2;
    const char *mode = argv[1]; uint8_t *bits; long N;
    if (!strcmp(mode, "tm") || !strcmp(mode, "per7")) N = atol(argv[2]); else N = atol(argv[3]);
    bits = malloc(N);
    if (!strcmp(mode, "file") || !strcmp(mode, "shuf") || !strcmp(mode, "perm")) {
        FILE *f = fopen(argv[2], "rb"); if (!f) { perror("open"); return 1; }
        long nb = (N + 7) / 8; uint8_t *buf = malloc(nb);
        if ((long)fread(buf, 1, nb, f) != nb) { fprintf(stderr, "short file\n"); return 1; }
        fclose(f);
        for (long i = 0; i < N; i++) bits[i] = (buf[i >> 3] >> (7 - (i & 7))) & 1;
        free(buf);
        if (!strcmp(mode, "perm")) {   /* uniform random permutation of all N bits, fixed seed */
            uint64_t sd = 777;
            for (long i = N - 1; i > 0; i--) { long j = sm(&sd) % (i + 1); uint8_t x = bits[i]; bits[i] = bits[j]; bits[j] = x; }
        }
        if (!strcmp(mode, "shuf")) {
            long B = 4096, nbk = N / B; uint8_t *t = malloc(N); uint64_t sd = 12345;
            long *perm = malloc(nbk * sizeof(long)); for (long i = 0; i < nbk; i++) perm[i] = i;
            for (long i = nbk - 1; i > 0; i--) { long j = sm(&sd) % (i + 1); long x = perm[i]; perm[i] = perm[j]; perm[j] = x; }
            for (long i = 0; i < nbk; i++) memcpy(t + i * B, bits + perm[i] * B, B);
            memcpy(t + nbk * B, bits + nbk * B, N - nbk * B); memcpy(bits, t, N); free(t); free(perm);
        }
    } else if (!strcmp(mode, "rand")) {
        uint64_t sd = strtoull(argv[2], 0, 10); for (int i = 0; i < 4; i++) s[i] = sm(&sd);
        for (long i = 0; i < N; i += 64) { uint64_t r = xo(); for (int b = 0; b < 64 && i + b < N; b++) bits[i + b] = (r >> b) & 1; }
    } else if (!strcmp(mode, "tm")) {
        for (long i = 0; i < N; i++) bits[i] = __builtin_popcountl(i) & 1;
    } else if (!strcmp(mode, "per7")) {
        const int p[7] = {1, 1, 0, 1, 0, 0, 1}; for (long i = 0; i < N; i++) bits[i] = p[i % 7];
    } else return 2;
    int all = argc > 4 && !strcmp(argv[argc - 1], "all");
    St *a = malloc((size_t)(2 * N + 2) * sizeof(St));
    int32_t sz = 1, last = 0; a[0].len = 0; a[0].link = -1; a[0].nx[0] = a[0].nx[1] = -1;
    int32_t best = -1; long nextcp = 256;
    for (long j = 0; j < N; j++) {
        int c = bits[j];
        if (j > 0) {   /* L_j from the automaton of s[0..j) */
            int32_t v = a[last].link;
            while (v >= 0 && a[v].nx[1 - c] < 0) v = a[v].link;
            int32_t L = v >= 0 ? a[v].len : -1;   /* -1: the symbol 1-c has not occurred */
            if (L > best) best = L;
        }
        int32_t cur = sz++; a[cur].len = a[last].len + 1; a[cur].nx[0] = a[cur].nx[1] = -1;
        int32_t p = last;
        while (p >= 0 && a[p].nx[c] < 0) { a[p].nx[c] = cur; p = a[p].link; }
        if (p < 0) a[cur].link = 0;
        else {
            int32_t q = a[p].nx[c];
            if (a[p].len + 1 == a[q].len) a[cur].link = q;
            else {
                int32_t cl = sz++; a[cl] = a[q]; a[cl].len = a[p].len + 1;
                while (p >= 0 && a[p].nx[c] == q) { a[p].nx[c] = cl; p = a[p].link; }
                a[q].link = a[cur].link = cl;
            }
        }
        last = cur;
        long n = j + 1;
        if (n == nextcp || n == N || all) { printf("%ld %d\n", n, best + 1); if (n == nextcp) nextcp <<= 1; }
    }
    return 0;
}
