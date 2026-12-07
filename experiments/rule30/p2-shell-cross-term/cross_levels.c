/* Level-by-level adjacent-block cross term of the dyadic shells [2^K, 2^(K+1)).

   One streaming pass over t = 0 .. 2^LOGT - 1 with a dyadic stack. When two
   aligned siblings u, v of length 2^j combine into a parent starting at s >= 2^(j+1)
   (so the parent lies inside shell K = floor(log2 s)), it adds
       P[K][j] += 2^j * D_u^2,   Y[K][j] += 2 * D_u * A_v
   with D = signed sum, A = sum of prefix sums (prefix u = 1..n), exactly as in
   the four-coordinate law. It also accumulates I_K = sum of squared in-shell
   prefix sums directly, as a check on the telescope I_K = 2^K + sum_j (P + Y).

   usage: cross_levels MODE LOGT [ARG]
     MODE wdr    ARG = path to wdr_billion.bin (payload offset 239, MSB first)
     MODE resid  ARG = path; x_t * (-1)^popcount(t)  (Thue-Morse twisted residual)
     MODE twist  ARG = path, ARG2 = alt | rs | p3; x_t times (-1)^t, Rudin-Shapiro, or (+,+,-) by t mod 3
     MODE iid    ARG = seed      fair +-1 from splitmix64
     MODE iidtm  ARG = seed      the iid sequence times (-1)^popcount(t)
     MODE biased ARG = seed      P(+1) = 1/2 + 1/K in shell K
     MODE ones                   x_t = +1
     MODE tm                     x_t = (-1)^popcount(t)
   Output lines: "L K j P Y" and "I K I_direct". */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef __int128 i128;
#define MAXL 40

static i128 P[MAXL][MAXL], Y[MAXL][MAXL], Idir[MAXL];
static int64_t pD[MAXL], pA[MAXL];
static int pend[MAXL];

static uint64_t sm_state;
static uint64_t splitmix(void) {
    uint64_t z = (sm_state += 0x9E3779B97F4A7C15ULL);
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
    return z ^ (z >> 31);
}

static void print128(i128 v) {
    char buf[64]; int i = 63; buf[i] = 0;
    int neg = v < 0;
    unsigned __int128 u = neg ? -(unsigned __int128)v : (unsigned __int128)v;
    if (u == 0) buf[--i] = '0';
    while (u) { buf[--i] = '0' + (int)(u % 10); u /= 10; }
    if (neg) buf[--i] = '-';
    fputs(buf + i, stdout);
}

static int ilog2(uint64_t s) { return 63 - __builtin_clzll(s); }

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: %s MODE LOGT [ARG]\n", argv[0]); return 2; }
    const char *mode = argv[1];
    int logT = atoi(argv[2]);
    if (logT < 2 || logT > 32) { fprintf(stderr, "LOGT out of range\n"); return 2; }
    uint64_t T = 1ULL << logT;
    uint8_t *bits = NULL;
    int from_file = !strcmp(mode, "wdr") || !strcmp(mode, "resid") || !strcmp(mode, "twist");
    int tw = 0;
    if (!strcmp(mode, "twist")) {
        if (argc < 5) { fprintf(stderr, "need twist\n"); return 2; }
        tw = !strcmp(argv[4], "alt") ? 1 : !strcmp(argv[4], "rs") ? 2 : !strcmp(argv[4], "p3") ? 3 : 0;
        if (!tw) { fprintf(stderr, "unknown twist\n"); return 2; }
    }
    if (from_file) {
        if (argc < 4) { fprintf(stderr, "need path\n"); return 2; }
        FILE *f = fopen(argv[3], "rb");
        if (!f) { perror("open"); return 1; }
        bits = malloc(T / 8);
        if (!bits) { fprintf(stderr, "alloc\n"); return 1; }
        if (fseek(f, 239, SEEK_SET) || fread(bits, 1, T / 8, f) != T / 8) {
            fprintf(stderr, "short read\n"); return 1;
        }
        fclose(f);
        /* A051023 witness, first 29 bits */
        const char *w = "11011100110001011001001110101";
        for (int i = 0; i < 29; i++)
            if (((bits[i / 8] >> (7 - i % 8)) & 1) != (uint8_t)(w[i] - '0')) {
                fprintf(stderr, "witness mismatch at bit %d\n", i); return 1;
            }
    } else if (!strcmp(mode, "iid") || !strcmp(mode, "biased") || !strcmp(mode, "iidtm")) {
        if (argc < 4) { fprintf(stderr, "need seed\n"); return 2; }
        sm_state = strtoull(argv[3], NULL, 10);
    } else if (strcmp(mode, "ones") && strcmp(mode, "tm")) {
        fprintf(stderr, "unknown mode\n"); return 2;
    }
    int biased = !strcmp(mode, "biased"), iidtm = !strcmp(mode, "iidtm"), iid = !strcmp(mode, "iid") || iidtm;
    int ones = !strcmp(mode, "ones"), tm = !strcmp(mode, "tm"), resid = !strcmp(mode, "resid");

    int64_t S = 0;
    int curK = -1;
    for (uint64_t t = 0; t < T; t++) {
        int x;
        if (from_file) {
            x = ((bits[t / 8] >> (7 - t % 8)) & 1) ? 1 : -1;
            if (resid && (__builtin_popcountll(t) & 1)) x = -x;
            if (tw == 1 && (t & 1)) x = -x;
            if (tw == 2 && (__builtin_popcountll(t & (t >> 1)) & 1)) x = -x;
            if (tw == 3 && t % 3 == 2) x = -x;
        } else if (iid) {
            x = (splitmix() >> 63) ? 1 : -1;
            if (iidtm && (__builtin_popcountll(t) & 1)) x = -x;
        } else if (biased) {
            int K = t ? ilog2(t) : 1;
            double p = 0.5 + 1.0 / (K < 3 ? 3 : K);
            x = ((splitmix() >> 11) * 0x1.0p-53 < p) ? 1 : -1;
        } else if (ones) {
            x = 1;
        } else {
            x = (__builtin_popcountll(t) & 1) ? -1 : 1;
            (void)tm;
        }
        /* direct in-shell energy */
        if (t >= 1) {
            int K = ilog2(t);
            if (K != curK) { curK = K; S = 0; }
            S += x;
            Idir[K] += (i128)S * S;
        }
        /* dyadic stack */
        int64_t D = x, A = x;
        int j = 0;
        uint64_t start = t;  /* start of the current block at level j */
        while (pend[j]) {
            int64_t Du = pD[j], Au = pA[j];
            pend[j] = 0;
            uint64_t s = start - (1ULL << j);   /* parent start */
            int64_t n = 1LL << j;
            if (s >= (2ULL << j)) {
                int K = ilog2(s);
                P[K][j] += (i128)n * Du * Du;
                Y[K][j] += (i128)2 * Du * A;
            }
            A = Au + n * Du + A;
            D = Du + D;
            start = s;
            j++;
        }
        pend[j] = 1; pD[j] = D; pA[j] = A;
    }
    for (int K = 1; K < logT; K++) {
        for (int j = 0; j < K; j++) {
            printf("L %d %d ", K, j); print128(P[K][j]); putchar(' '); print128(Y[K][j]); putchar('\n');
        }
        printf("I %d ", K); print128(Idir[K]); putchar('\n');
    }
    return 0;
}
