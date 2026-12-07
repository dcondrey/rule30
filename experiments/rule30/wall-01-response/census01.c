/* Bit-sliced census of the drive-01 visible response rho_k(y) = s(2k,1) of the right half-line.

   Rows: cell j in bit j-1 of the seed y; boundary s(t,0) = t mod 2; Rule 30
   s(t+1,j) = s(t,j-1) ^ (s(t,j) | s(t,j+1)).  64 seeds are simulated at once, one per bit lane.
   Only the backward light cone of the last sample is updated (cell j at time t is kept only if
   j-1 <= 2K-2-t) and only the support (row width grows by one per step), so the result is exact.

   Per seed it records: the least period p <= PMAX such that rho_k = rho_(k+p) for every k in
   [K/2, K-p) (0 if none: "undetermined at this horizon"), the preperiod (first index from which
   the whole remaining trace is p-periodic), the canonical rotation of the periodic word, the
   number of ones, the number and last index of 5-slips (rho_k != rho_(k+5)), and cells 1..32 at
   six checkpoint blocks {0, 32, 128, 512, K/2, K-32}.

   usage:
     census01 exh   W K PMAX part nparts out.bin      all seeds y < 2^W, groups part mod nparts
     census01 rand  W K PMAX count rngseed out.bin    random seeds with highest cell exactly W
     census01 list  W K PMAX seedfile out.bin [trace.bin]   hex seeds, one per line (<= 64 of them);
                                                     optional trace.bin gets the raw packed traces
   build: cc -O3 -o census01 census01.c
*/
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define NCP 6
typedef struct {
  uint64_t seed;
  uint64_t word;
  uint32_t period, preperiod, ones, slips5, last_slip5, pad;
  uint32_t win[NCP];
} rec_t; /* 64 bytes */

static int W, K, PMAX;
static uint64_t *bufA, *bufB, *trace, *tr1;
static int NC, NW;
static int cps[NCP];
static uint64_t cpwin[NCP][32];

static void reverse64(uint64_t a[64]) {
  for (int i = 0; i < 32; i++) { uint64_t t = a[i]; a[i] = a[63 - i]; a[63 - i] = t; }
}

/* Hacker's Delight block transpose; on its own it maps a[i] bit j -> a[63-j] bit 63-i, so it is
   conjugated by reversing the word order to give the plain transpose a[i] bit j -> a[j] bit i. */
static void transpose64(uint64_t a[64]) {
  int j, k;
  uint64_t m, t;
  reverse64(a);
  for (j = 32, m = 0x00000000FFFFFFFFULL; j; j >>= 1, m ^= m << j)
    for (k = 0; k < 64; k = ((k | j) + 1) & ~j) {
      t = (a[k] ^ (a[k | j] >> j)) & m;
      a[k] ^= t;
      a[k | j] ^= t << j;
    }
  reverse64(a);
}

static void simulate(const uint64_t seeds[64]) {
  memset(bufA, 0, sizeof(uint64_t) * NC);
  memset(bufB, 0, sizeof(uint64_t) * NC);
  for (int j = 0; j < W && j < 64; j++) {
    uint64_t v = 0;
    for (int s = 0; s < 64; s++) v |= ((seeds[s] >> j) & 1ULL) << s;
    bufA[j] = v;
  }
  uint64_t *cur = bufA, *nxt = bufB;
  int T = 2 * K - 2;
  for (int t = 0;; t++) {
    if ((t & 1) == 0) {
      int k = t / 2;
      trace[k] = cur[0];
      for (int c = 0; c < NCP; c++)
        if (cps[c] == k) memcpy(cpwin[c], cur, 32 * sizeof(uint64_t));
    }
    if (t == T) break;
    uint64_t b = (t & 1) ? ~0ULL : 0ULL;
    int cnt = W + t + 1;
    if (T - t < cnt) cnt = T - t;
    if (cnt < 1) cnt = 1;
    nxt[0] = b ^ (cur[0] | cur[1]);
    for (int j = 1; j < cnt; j++) nxt[j] = cur[j - 1] ^ (cur[j] | cur[j + 1]);
    uint64_t *tmp = cur; cur = nxt; nxt = tmp;
  }
}

static inline int getbit(const uint64_t *b, int k) { return (b[k >> 6] >> (k & 63)) & 1; }

/* d[k] = b[k] ^ b[k+p] for k in [0, K-p); returns last k with d=1 (or -1) and count */
static int mismatch(const uint64_t *b, int p, int *count) {
  int last = -1, cnt = 0, lim = K - p;
  int q = p >> 6, r = p & 63;
  for (int w = 0; w * 64 < lim; w++) {
    uint64_t lo = (w + q < NW) ? b[w + q] : 0, hi = (w + q + 1 < NW) ? b[w + q + 1] : 0;
    uint64_t sh = r ? (lo >> r) | (hi << (64 - r)) : lo;
    uint64_t d = b[w] ^ sh;
    int top = lim - w * 64;
    if (top < 64) d &= (1ULL << top) - 1;
    if (d) {
      cnt += __builtin_popcountll(d);
      last = w * 64 + 63 - __builtin_clzll(d);
    }
  }
  if (count) *count = cnt;
  return last;
}

static void analyse(const uint64_t *b, rec_t *r) {
  r->period = 0; r->preperiod = 0; r->word = 0;
  for (int p = 1; p <= PMAX && 10 * p <= K / 2; p++) {
    int last = mismatch(b, p, NULL);
    if (last < K / 2) {
      r->period = p;
      r->preperiod = (uint32_t)(last + 1);
      uint64_t best = ~0ULL;
      for (int s = 0; s < (p <= 64 ? p : 1); s++) {
        uint64_t w = 0;
        for (int i = 0; i < p && i < 64; i++) w |= (uint64_t)getbit(b, r->preperiod + (s + i) % p) << i;
        if (w < best) best = w;
      }
      r->word = best;
      break;
    }
  }
  int ones = 0;
  for (int w = 0; w < NW; w++) ones += __builtin_popcountll(b[w]);
  r->ones = ones;
  int c5;
  r->last_slip5 = (uint32_t)(mismatch(b, 5, &c5) + 1);
  r->slips5 = c5;
}

static uint64_t sm_state;
static uint64_t splitmix(void) {
  uint64_t z = (sm_state += 0x9E3779B97F4A7C15ULL);
  z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
  z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
  return z ^ (z >> 31);
}

static void run_group(const uint64_t seeds[64], int n, FILE *out, FILE *traw) {
  static uint64_t blk[64];
  simulate(seeds);
  /* transpose trace: trace[k] lanes -> per-seed packed bits tr1[s*NW + w] */
  for (int w = 0; w < NW; w++) {
    for (int i = 0; i < 64; i++) blk[i] = (w * 64 + i < K) ? trace[w * 64 + i] : 0;
    transpose64(blk);
    for (int s = 0; s < 64; s++) tr1[(size_t)s * NW + w] = blk[s];
  }
  uint64_t win[NCP][64];
  for (int c = 0; c < NCP; c++) {
    for (int i = 0; i < 64; i++) blk[i] = i < 32 ? cpwin[c][i] : 0;
    transpose64(blk);
    memcpy(win[c], blk, sizeof blk);
  }
  for (int s = 0; s < n; s++) {
    rec_t r;
    memset(&r, 0, sizeof r);
    r.seed = seeds[s];
    analyse(tr1 + (size_t)s * NW, &r);
    for (int c = 0; c < NCP; c++) r.win[c] = (uint32_t)win[c][s];
    fwrite(&r, sizeof r, 1, out);
    if (traw) fwrite(tr1 + (size_t)s * NW, sizeof(uint64_t), NW, traw);
  }
}

int main(int argc, char **argv) {
  if (argc < 7) { fprintf(stderr, "see header for usage\n"); return 2; }
  const char *mode = argv[1];
  W = atoi(argv[2]); K = atoi(argv[3]); PMAX = atoi(argv[4]);
  if (W < 1 || W > 64 || K < 256 || (K & 63) || PMAX < 1 || (PMAX > 64 && strcmp(mode, "list"))) {
    fprintf(stderr, "bad parameters (W<=64, K multiple of 64 >= 256, PMAX<=64 except list mode)\n");
    return 2;
  }
  NC = W + 2 * K + 4; NW = K / 64;
  bufA = calloc(NC, 8); bufB = calloc(NC, 8); trace = calloc(K, 8); tr1 = calloc((size_t)64 * NW, 8);
  if (!bufA || !bufB || !trace || !tr1) { fprintf(stderr, "oom\n"); return 1; }
  int cpv[NCP] = {0, 32, 128, 512, K / 2, K - 32};
  memcpy(cps, cpv, sizeof cps);
  uint64_t seeds[64];
  if (!strcmp(mode, "exh")) {
    int part = atoi(argv[5]), np = atoi(argv[6]);
    FILE *out = fopen(argv[7], "wb");
    if (!out) { perror("out"); return 1; }
    uint64_t N = 1ULL << W, G = (N + 63) / 64;
    for (uint64_t g = part; g < G; g += np) {
      int n = 0;
      for (uint64_t y = g * 64; y < N && n < 64; y++) seeds[n++] = y;
      for (int i = n; i < 64; i++) seeds[i] = 0;
      run_group(seeds, n, out, NULL);
    }
    if (fclose(out)) { perror("close"); return 1; }
  } else if (!strcmp(mode, "rand")) {
    long count = atol(argv[5]);
    sm_state = strtoull(argv[6], NULL, 10);
    FILE *out = fopen(argv[7], "wb");
    if (!out) { perror("out"); return 1; }
    for (long done = 0; done < count; done += 64) {
      int n = (count - done) < 64 ? (int)(count - done) : 64;
      for (int i = 0; i < 64; i++) {
        uint64_t y = splitmix();
        if (W < 64) y &= (1ULL << W) - 1;
        y |= 1ULL << (W - 1);
        seeds[i] = i < n ? y : 0;
      }
      run_group(seeds, n, out, NULL);
    }
    if (fclose(out)) { perror("close"); return 1; }
  } else if (!strcmp(mode, "list")) {
    FILE *in = fopen(argv[5], "r");
    if (!in) { perror("seedfile"); return 1; }
    int n = 0;
    char line[128];
    while (n < 64 && fgets(line, sizeof line, in))
      if (line[0] != '#' && line[0] != '\n') seeds[n++] = strtoull(line, NULL, 16);
    fclose(in);
    for (int i = n; i < 64; i++) seeds[i] = 0;
    FILE *out = fopen(argv[6], "wb");
    FILE *traw = argc > 7 ? fopen(argv[7], "wb") : NULL;
    if (!out) { perror("out"); return 1; }
    run_group(seeds, n, out, traw);
    if (fclose(out) || (traw && fclose(traw))) { perror("close"); return 1; }
  } else {
    fprintf(stderr, "unknown mode\n");
    return 2;
  }
  return 0;
}
