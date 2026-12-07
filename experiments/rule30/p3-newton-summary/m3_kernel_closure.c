/* Kernel-closure test (independent of m2_closure.c).
 * If a linear pi with kernel K satisfies the closure condition on the actual
 * transitions, then K is closed under: two transitions whose three inputs differ
 * by vectors of K (and with equal driver bits) have outputs differing by a vector
 * of K. The least such K containing a nonzero k is cl(k), and every closed pi with
 * k in its kernel has K containing cl(k). If cl(k) is the whole space, pi = 0, which
 * fails the decode condition whenever the diagonal bit 0 is not constant.
 * For every nonzero k in F2^(2^L) (L <= 4) this prints how many k have cl(k) proper,
 * and for those whether decode survives.
 * Build: cc -O2 -o m3_kernel_closure m3_kernel_closure.c */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static uint32_t L, has_drv, nt, nd, k;
static uint32_t *ta, *tb, *tc, *td, *tdrv, *dg;
static uint32_t basis[32]; /* basis[p] has leading bit p, or 0 */
static int dim;

static int piv[32];
static uint32_t reduce(uint32_t v) {
  for (int i = 0; i < dim; i++)
    if (v >> piv[i] & 1) v ^= basis[piv[i]];
  return v;
}
static uint8_t *known_full; /* known_full[v]=1 once cl(v) is proved to be the whole space */
static int span_hits_known(void) {
  if (dim > 12) return 0;
  for (uint32_t m = 1; m < (1u << dim); m++) {
    uint32_t v = 0;
    for (int i = 0; i < dim; i++) if (m >> i & 1) v ^= basis[piv[i]];
    if (known_full[v]) return 1;
  }
  return 0;
}
static int add(uint32_t v) {
  v = reduce(v);
  if (!v) return 0;
  int p = 31 - __builtin_clz(v);
  basis[p] = v;
  piv[dim] = p;
  /* keep the basis fully reduced so reduce() yields canonical coset reps */
  for (int q = 0; q < (int)k; q++)
    if (q != p && basis[q] && (basis[q] >> p & 1)) basis[q] ^= v;
  dim++;
  return 1;
}

#define HBITS 21
static uint64_t *hkey; static uint32_t *hval, *hstamp, *hidx; static uint32_t gen;
static int certify = 0; static FILE *cert;

static int pass(void) {
  int changed = 0;
  gen++;
  for (uint32_t i = 0; i < nt; i++) {
    uint64_t key = ((uint64_t)reduce(ta[i]) << 35) ^ ((uint64_t)reduce(tb[i]) << 19) ^ ((uint64_t)reduce(tc[i]) << 3) ^ tdrv[i];
    /* k <= 16 so the three 16-bit fields and 3 driver bits do not overlap */
    uint32_t out = reduce(td[i]);
    uint64_t h = (key * 0x9E3779B97F4A7C15ull) >> (64 - HBITS);
    for (;;) {
      if (hstamp[h] != gen) { hstamp[h] = gen; hkey[h] = key; hval[h] = out; hidx[h] = i; break; }
      if (hkey[h] == key) {
        if (hval[h] != reduce(out)) {
          if (add(hval[h] ^ out)) {
            changed = 1;
            if (certify) fprintf(cert, " %u:%u", hidx[h], i);
            else if (span_hits_known()) { dim = (int)k; return 1; }
          }
          if (dim == (int)k) return 1;
          hval[h] = reduce(hval[h]);
        }
        break;
      }
      h = (h + 1) & ((1u << HBITS) - 1);
    }
  }
  return changed;
}

int main(int argc, char **argv) {
  if (argc < 2) { fprintf(stderr, "usage: m3_kernel_closure file.bin [certificate.txt]\n"); return 2; }
  FILE *f = fopen(argv[1], "rb"); if (!f) { perror("open"); return 1; }
  uint32_t h[4];
  if (fread(h, 4, 4, f) != 4) return 1;
  L = h[0]; has_drv = h[1]; nt = h[2]; nd = h[3]; k = 1u << L;
  if (k > 16) { fprintf(stderr, "k>16 unsupported\n"); return 1; }
  if (nt > (1u << (HBITS - 1))) { fprintf(stderr, "too many transitions for table\n"); return 1; }
  ta = malloc(4 * nt); tb = malloc(4 * nt); tc = malloc(4 * nt); td = malloc(4 * nt); tdrv = malloc(4 * nt);
  dg = malloc(4 * (nd + 1));
  for (uint32_t i = 0; i < nt; i++) {
    uint32_t rec[5]; if (fread(rec, 4, 5, f) != 5) return 1;
    ta[i] = rec[0]; tb[i] = rec[1]; tc[i] = rec[2]; td[i] = rec[3]; tdrv[i] = rec[4];
  }
  if (fread(dg, 4, nd, f) != nd) return 1;
  fclose(f);
  if (argc >= 3) { certify = 1; cert = fopen(argv[2], "w"); if (!cert) { perror("cert"); return 1; } }
  hidx = malloc(4u << HBITS);
  hkey = malloc(8u << HBITS); hval = malloc(4u << HBITS); hstamp = calloc(1u << HBITS, 4);
  known_full = calloc((size_t)1 << k, 1);
  uint32_t total = (k == 32) ? 0xffffffffu : ((1u << k) - 1);
  long long full = 0, proper = 0, proper_decode = 0;
  int maxdim_proper = 0;
  for (uint32_t kv = 1; kv <= total && kv != 0; kv++) {
    memset(basis, 0, sizeof basis); dim = 0;
    add(kv);
    if (certify) fprintf(cert, "K %x", kv);
    if (!certify && known_full[kv]) { full++; continue; }
    while (dim < (int)k && pass()) {}
    if (certify) fprintf(cert, " dim %d\n", dim);
    if (dim == (int)k) { full++; known_full[kv] = 1; continue; }
    proper++;
    if (dim > maxdim_proper) maxdim_proper = dim;
    /* decode: diagonal blocks equal mod K must share bit 0 */
    int ok = 1;
    for (uint32_t i = 0; i < nd && ok; i++)
      for (uint32_t j = i + 1; j < nd && ok; j++)
        if (reduce(dg[i]) == reduce(dg[j]) && ((dg[i] ^ dg[j]) & 1)) ok = 0;
    if (ok) { proper_decode++; printf("PROPER_DECODE k=%x dim=%d\n", kv, dim); }
  }
  printf("file %s L %u width %u transitions %u diagonal %u driver %u\n", argv[1], L, k, nt, nd, has_drv);
  printf("nonzero_kernel_vectors %u closure_full %lld closure_proper %lld proper_and_decode %lld max_proper_dim %d\n",
         total, full, proper, proper_decode, maxdim_proper);
  return 0;
}
