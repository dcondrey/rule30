/* Visible samples of one seed over a long horizon, written as a 0/1 string.
Build: cc -O3 -march=native -o longrun longrun.c
Usage: ./longrun WORD SEED TSTEPS > samples.txt
Same encoding as census.c (cell j in bit j-1, U_b(y) = ((y << 1) | b) ^ (y | (y >> 1))); cells beyond
TSTEPS + 2 - t are dropped at time t, which cannot reach x_1 by TSTEPS. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
int main(int argc, char **argv) {
  const char *w = argv[1]; int p = strlen(w); unsigned long long seed = strtoull(argv[2], 0, 10); long T = atol(argv[3]);
  long cap = (T + 64 + 63) / 64 + 2;
  uint64_t *r = calloc(cap, 8), *t = calloc(cap, 8);
  r[0] = seed; long width = seed ? 64 - __builtin_clzll(seed) : 0;
  for (long tm = 0; tm < T; tm++) {
    int b = w[tm % p] - '0';
    if (!b) putchar('0' + (int)(r[0] & 1));
    long K = T + 2 - tm, wid = width < K ? width : K;
    long nw = (wid + 1 + 63) / 64; if (nw < 1) nw = 1;
    for (long j = 0; j < nw; j++) {
      uint64_t lo = j ? r[j - 1] >> 63 : (uint64_t)b, hi = r[j + 1] << 63;
      t[j] = ((r[j] << 1) | lo) ^ (r[j] | (r[j] >> 1) | hi);
    }
    memcpy(r, t, nw * 8);
    width = wid + 1;
    long K1 = K - 1;
    if (width > K1) { long wj = K1 / 64, bj = K1 % 64; r[wj] &= bj ? ((1ULL << bj) - 1) : 0; for (long j = wj + 1; j < nw; j++) r[j] = 0; width = K1; }
  }
  putchar('\n');
  return 0;
}
