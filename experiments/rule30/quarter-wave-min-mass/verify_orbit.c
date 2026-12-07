/* Independent re-check of a closed-prefix certificate (verifier use only).
 * State is one byte per depth (not bit-packed), updated in place from the
 * deepest depth downward: s[j] ^= s[j-1] | s[j-2]. Checks, for the claimed
 * width W and claimed cycle length L: (1) the state after L steps equals the
 * initial state; (2) at every t < L with t = 1 mod 4 some even depth j < W
 * differs from the target [j = 0 mod 4]. Prints "OK" or "FAIL <t>".
 * Usage: verify_orbit W L d1 d2 ...                                     */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(int argc, char **argv) {
    int W = atoi(argv[1]); unsigned long long L = strtoull(argv[2], 0, 10);
    unsigned char s[256], s0[256], tg[256];
    memset(s, 0, sizeof s);
    for (int i = 3; i < argc; i++) { int d = atoi(argv[i]); if (d < W) s[d] = 1; }
    for (int j = 0; j < W; j++) tg[j] = (j % 4 == 0);
    memcpy(s0, s, sizeof s);
    for (unsigned long long t = 0; t < L; t++) {
        if ((t & 3) == 1) {
            int bad = 0;
            for (int j = 0; j < W; j += 2) if (s[j] != tg[j]) { bad = 1; break; }
            if (!bad) { printf("FAIL %llu\n", t); return 1; }
        }
        for (int j = W - 1; j >= 2; j--) s[j] ^= s[j - 1] | s[j - 2];
        if (W > 1) s[1] ^= s[0];
    }
    if (memcmp(s, s0, W)) { printf("FAIL noreturn\n"); return 1; }
    printf("OK\n");
    return 0;
}
