/* Exhaustive search over all linear projections pi: F2^k -> F2^r (k = 2^L <= 8),
 * enumerated once per subspace by reduced row echelon form, for the closure and
 * decode conditions of PREREGISTRATION.md. Input from m2_export.py.
 * Output lines: "r <r> subspaces <N> decode_ok <D> closed <C>" and every closed
 * row space as "CLOSED r=<r> rows=<hex,...>".
 * Build: cc -O2 -o m2_closure m2_closure.c */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static uint32_t L, has_drv, nt, nd, k;
static uint32_t *ta, *tb, *tc, *td, *tdrv, *dg;
static uint32_t *stamp; static uint8_t *val; static uint32_t gen = 0;
static uint8_t proj[256];
static uint32_t rows[8];
static long long cnt_sub[9], cnt_dec[9], cnt_cl[9];

static int cmp64(const void *x, const void *y) { uint64_t a = *(const uint64_t *)x, b = *(const uint64_t *)y; return a < b ? -1 : a > b; }
static int parity(uint32_t x) { return __builtin_popcount(x) & 1; }

static void test(int r) {
  for (uint32_t v = 0; v < (1u << k); v++) {
    uint8_t p = 0;
    for (int i = 0; i < r; i++) p |= (uint8_t)(parity(rows[i] & v) << i);
    proj[v] = p;
  }
  cnt_sub[r]++;
  /* decode: bit 0 of diagonal block is a function of proj */
  int seen[256]; memset(seen, -1, sizeof seen);
  for (uint32_t i = 0; i < nd; i++) {
    int p = proj[dg[i]], b = dg[i] & 1;
    if (seen[p] < 0) seen[p] = b; else if (seen[p] != b) return;
  }
  cnt_dec[r]++;
  gen++;
  for (uint32_t i = 0; i < nt; i++) {
    uint32_t key = proj[ta[i]] | (proj[tb[i]] << r) | (proj[tc[i]] << (2 * r)) | (tdrv[i] << (3 * r));
    uint8_t out = proj[td[i]];
    if (stamp[key] != gen) { stamp[key] = gen; val[key] = out; }
    else if (val[key] != out) return;
  }
  cnt_cl[r]++;
  printf("CLOSED r=%d rows=", r);
  for (int i = 0; i < r; i++) printf("%s%x", i ? "," : "", rows[i]);
  printf("\n");
}

/* enumerate RREF: pivots chosen increasing; pivot = lowest set bit of the row */
static int piv[8];
static void fill(int r, int i) {
  if (i == r) { test(r); return; }
  /* free columns: non-pivot columns above piv[i] */
  int freecols[8], nf = 0;
  for (int c = piv[i] + 1; c < (int)k; c++) {
    int isp = 0; for (int j = 0; j < r; j++) if (piv[j] == c) isp = 1;
    if (!isp) freecols[nf++] = c;
  }
  for (uint32_t m = 0; m < (1u << nf); m++) {
    uint32_t row = 1u << piv[i];
    for (int f = 0; f < nf; f++) if (m >> f & 1) row |= 1u << freecols[f];
    rows[i] = row;
    fill(r, i + 1);
  }
}
static void choose(int r, int i, int start) {
  if (i == r) { fill(r, 0); return; }
  for (int c = start; c < (int)k; c++) { piv[i] = c; choose(r, i + 1, c + 1); }
}

int main(int argc, char **argv) {
  if (argc != 2) { fprintf(stderr, "usage: m2_closure file.bin\n"); return 2; }
  FILE *f = fopen(argv[1], "rb"); if (!f) { perror("open"); return 1; }
  uint32_t h[4];
  if (fread(h, 4, 4, f) != 4) return 1;
  L = h[0]; has_drv = h[1]; nt = h[2]; nd = h[3]; k = 1u << L;
  if (k > 8) { fprintf(stderr, "k>8 unsupported\n"); return 1; }
  ta = malloc(4 * nt); tb = malloc(4 * nt); tc = malloc(4 * nt); td = malloc(4 * nt); tdrv = malloc(4 * nt);
  dg = malloc(4 * (nd + 1));
  for (uint32_t i = 0; i < nt; i++) {
    uint32_t rec[5]; if (fread(rec, 4, 5, f) != 5) return 1;
    ta[i] = rec[0]; tb[i] = rec[1]; tc[i] = rec[2]; td[i] = rec[3]; tdrv[i] = rec[4];
  }
  if (fread(dg, 4, nd, f) != nd) return 1;
  fclose(f);
  /* shuffle transitions deterministically so collisions surface early */
  uint64_t s = 0x9e3779b97f4a7c15ull;
  for (uint32_t i = nt; i > 1; i--) {
    s ^= s << 13; s ^= s >> 7; s ^= s << 17;
    uint32_t j = (uint32_t)(s % i), a = i - 1, t;
#define SW(x) t = x[a]; x[a] = x[j]; x[j] = t;
    SW(ta) SW(tb) SW(tc) SW(td) SW(tdrv)
  }
  size_t sz = (size_t)1 << 24; /* 3r+3 <= 24 for r <= 7 */
  stamp = calloc(sz, 4); val = calloc(sz, 1);
  for (int r = 1; r <= (int)k; r++) {
    if (r <= 7) { choose(r, 0, 0); continue; }
    /* r = k = 8: identity is the only subspace; exact check by sorting full keys */
    cnt_sub[r]++; cnt_dec[r]++;
    uint64_t *keys = malloc(8 * (size_t)nt);
    for (uint32_t i = 0; i < nt; i++)
      keys[i] = ((uint64_t)tdrv[i] << 32) | ((uint64_t)ta[i] << 24) | ((uint64_t)tb[i] << 16) | ((uint64_t)tc[i] << 8) | td[i];
    qsort(keys, nt, 8, cmp64);
    int ok = 1;
    for (uint32_t i = 1; i < nt; i++) if ((keys[i] >> 8) == (keys[i - 1] >> 8) && keys[i] != keys[i - 1]) ok = 0;
    free(keys);
    if (ok) { cnt_cl[r]++; printf("CLOSED r=%d rows=identity\n", r); }
  }
  printf("file %s L %u k %u transitions %u diagonal %u driver %u\n", argv[1], L, k, nt, nd, has_drv);
  for (int r = 1; r <= (int)k; r++)
    printf("r %d subspaces %lld decode_ok %lld closed %lld\n", r, cnt_sub[r], cnt_dec[r], cnt_cl[r]);
  return 0;
}
