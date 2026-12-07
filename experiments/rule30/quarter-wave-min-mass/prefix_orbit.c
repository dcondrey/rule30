/* Closed right-front prefix orbit of a sparse seed, widths W0..W1 (<= 127, 128-bit state).
 * For each W: period p of the W-bit prefix map u -> (u ^ ((u<<1)|(u<<2))) & mask
 * started at the seed, and the survivor set S_W = { t in [0, lcm(p,4)) :
 * t = 1 mod 4 and every even depth j < W equals the coherence target }.
 * Usage: prefix_orbit W0 W1 d1 d2 ...   (depths of initial ones)
 * Output per W: "W L count s1 s2 ..." (at most 64 survivors listed), L = lcm(p,4). */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
int main(int argc, char **argv) {
    int W0 = atoi(argv[1]), W1 = atoi(argv[2]);
    typedef unsigned __int128 u128;
    u128 seed = 0;
    for (int i = 3; i < argc; i++) seed |= (u128)1 << atoi(argv[i]);
    for (int W = W0; W <= W1 && W <= 127; W++) {
        u128 mask = (((u128)1) << W) - 1, u0 = seed & mask, u = u0;
        u128 tgt = 0, ev = 0;
        for (int j = 0; j < W; j += 2) { ev |= (u128)1 << j; if (j % 4 == 0) tgt |= (u128)1 << j; }
        uint64_t p = 0;
        do { u = (u ^ ((u << 1) | (u << 2))) & mask; p++; } while (u != u0);
        uint64_t L = (p % 4 == 0) ? p : (p % 2 == 0 ? 2 * p : 4 * p);
        uint64_t cnt = 0, list[64]; u = u0;
        for (uint64_t t = 0; t < L; t++) {
            if ((t & 3) == 1 && ((u ^ tgt) & ev) == 0) { if (cnt < 64) list[cnt] = t; cnt++; }
            u = (u ^ ((u << 1) | (u << 2))) & mask;
        }
        printf("%d %llu %llu", W, (unsigned long long)L, (unsigned long long)cnt);
        for (uint64_t i = 0; i < cnt && i < 64; i++) printf(" %llu", (unsigned long long)list[i]);
        printf("\n"); fflush(stdout);
        if (cnt == 0) break;
    }
    return 0;
}
