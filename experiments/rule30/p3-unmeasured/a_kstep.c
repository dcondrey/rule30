/* Iterate the ABC itinerary automaton K (state C, low-first base-4 digits) on
 * the zero residue mod 4^D, D = 4*NBYTES digits. Truncation is exact: output
 * digit j depends only on input digits 0..j.
 *
 * Usage: a_kstep NBYTES LOG2CAP [dumpsteps]
 *   Prints, as JSON lines:
 *     {"first_return": m, "time": t}  first time the low m digits are all zero
 *     {"s": s, "time": 2^s, "alpha": a, "censored": 0|1, "residue": "hex"}
 *   With dumpsteps>0, prints the residue after each of the first dumpsteps
 *   steps (for the Python cross-check) and exits.
 * Tables transcribe PERM and FOLLOW of p3_itinerary_conjugacy.py.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static const int PERM[3][4] = {{0, 3, 2, 1}, {1, 2, 3, 0}, {3, 2, 1, 0}}; /* A,B,C */
static const int FOLLOW[4] = {0, 1, 2, 2};                                  /* A,B,C,C */

static uint8_t TOUT[3][256];
static uint8_t TST[3][256];

static void build(void) {
    for (int st0 = 0; st0 < 3; st0++)
        for (int b = 0; b < 256; b++) {
            int st = st0, out = 0;
            for (int i = 0; i < 4; i++) {
                int d = (b >> (2 * i)) & 3;
                int e = PERM[st][d];
                out |= e << (2 * i);
                st = FOLLOW[e];
            }
            TOUT[st0][b] = (uint8_t)out;
            TST[st0][b] = (uint8_t)st;
        }
}

static void hexdump(const uint8_t *buf, int nb) {
    /* digits low-first: byte 0 first, each byte as two hex chars */
    for (int i = 0; i < nb; i++) printf("%02x", buf[i]);
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage\n"); return 2; }
    int nb = atoi(argv[1]);
    int logcap = atoi(argv[2]);
    long dump = argc > 3 ? atol(argv[3]) : 0;
    if (nb < 1 || nb > 64 || logcap < 0 || logcap > 44) { fprintf(stderr, "bad args\n"); return 2; }
    int D = 4 * nb;
    build();
    uint8_t buf[64];
    memset(buf, 0, sizeof buf);
    uint64_t cap = (uint64_t)1 << logcap;
    int maxdepth = 0;
    for (uint64_t t = 1; t <= cap; t++) {
        int st = 2;
        for (int i = 0; i < nb; i++) {
            uint8_t b = buf[i];
            buf[i] = TOUT[st][b];
            st = TST[st][b];
        }
        if (dump) {
            printf("{\"t\": %llu, \"residue\": \"", (unsigned long long)t);
            hexdump(buf, nb);
            printf("\"}\n");
            if ((long)t >= dump) return 0;
            continue;
        }
        if (buf[0] & 3) {
            if ((t & (t - 1)) == 0) goto power;
            continue;
        }
        {
            int z = 0, i = 0;
            while (i < nb && buf[i] == 0) { z += 4; i++; }
            if (i < nb) { uint8_t b = buf[i]; while (!(b & 3)) { z++; b >>= 2; } }
            if (z > maxdepth) {
                for (int m = maxdepth + 1; m <= z; m++)
                    printf("{\"first_return\": %d, \"time\": %llu}\n", m, (unsigned long long)t);
                maxdepth = z;
                fflush(stdout);
            }
        }
        if ((t & (t - 1)) != 0) continue;
    power: {
            int z = 0, i = 0;
            while (i < nb && buf[i] == 0) { z += 4; i++; }
            if (i < nb) { uint8_t b = buf[i]; while (!(b & 3)) { z++; b >>= 2; } }
            int s = 0; uint64_t u = t; while (u > 1) { u >>= 1; s++; }
            printf("{\"s\": %d, \"time\": %llu, \"alpha\": %d, \"censored\": %d, \"digits\": %d, \"residue\": \"",
                   s, (unsigned long long)t, z, z >= D ? 1 : 0, D);
            hexdump(buf, nb);
            printf("\"}\n");
            fflush(stdout);
        }
    }
    return 0;
}
