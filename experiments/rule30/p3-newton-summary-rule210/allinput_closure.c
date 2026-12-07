/* All-input kernel closure for the blocked map F = rule^(2^L) on three blocks.
 * Right-edge coordinate: x holds blocks (J-2, J-1, J) in bits [0,m), [m,2m), [2m,3m);
 * one fine step is u'_j = gate(u_j, u_(j-1), u_(j-2)); after m steps bits [2m,3m)
 * are the next block J (they depend only on the 3m input bits).
 * For each nonzero k in F2^m: cl(k) = least K containing k with
 *   F(x + d) - F(x) in K for every x in F2^(3m) and every d in K^3.
 * Chaining reduces d to a single block position p holding a basis vector g of K.
 * Output per k: dim of cl(k); for proper K, whether bit 0 is constant on K-cosets
 * (decode of block bit 0 from pi). With a certificate path, writes for each k the
 * witnesses "x:d" (hex) whose output differences build the span, in order.
 * Usage: allinput_closure RULE L [cert.txt]    Build: cc -O2 -o allinput_closure allinput_closure.c */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int RULE, L, m;
static uint32_t basis[32]; static int piv[32], dim;
static uint64_t full_mask;

static uint32_t F(uint64_t x) {
  for (int s = 0; s < m; s++) {
    uint64_t c = x << 1, r = x << 2, y = 0;
    /* generic gate by truth table, bitsliced over the 8 neighbourhoods */
    for (int nb = 0; nb < 8; nb++) if (RULE >> nb & 1) {
      uint64_t t = ((nb & 4) ? x : ~x) & ((nb & 2) ? c : ~c) & ((nb & 1) ? r : ~r);
      y |= t;
    }
    x = y & full_mask;
  }
  return (uint32_t)(x >> (2 * m)) & ((1u << m) - 1);
}
static uint32_t reduce(uint32_t v) { for (int i = 0; i < dim; i++) if (v >> piv[i] & 1) v ^= basis[piv[i]]; return v; }
static int add(uint32_t v) {
  v = reduce(v); if (!v) return 0;
  int p = 31 - __builtin_clz(v);
  for (int i = 0; i < dim; i++) if (basis[piv[i]] >> p & 1) basis[piv[i]] ^= v;
  basis[p] = v; piv[dim++] = p; return 1;
}
static uint64_t mix(uint64_t i, uint64_t n) { /* bijection on [0,n), n a power of two */
  return (i * 0x9E3779B97F4A7C15ull + 0x632BE59BD9B4E019ull) & (n - 1);
}

int main(int argc, char **argv) {
  if (argc < 3) { fprintf(stderr, "usage: allinput_closure RULE L [cert]\n"); return 2; }
  RULE = atoi(argv[1]); L = atoi(argv[2]); m = 1 << L;
  if (m > 8) { fprintf(stderr, "m<=8 only\n"); return 1; }
  FILE *cert = argc > 3 ? fopen(argv[3], "w") : NULL;
  full_mask = (3 * m == 64) ? ~0ull : ((1ull << (3 * m)) - 1);
  uint64_t N = 1ull << (3 * m);
  int nfull = 0, nproper = 0, nproper_dec = 0;
  for (uint32_t k = 1; k < (1u << m); k++) {
    dim = 0; memset(basis, 0, sizeof basis); add(k);
    if (cert) fprintf(cert, "K %x", k);
    uint32_t gens[32]; int ng = 0; gens[ng++] = k;
    for (int gi = 0; gi < ng && dim < m; gi++) {
      for (int p = 0; p < 3 && dim < m; p++) {
        uint64_t d = (uint64_t)gens[gi] << (p * m);
        for (uint64_t i = 0; i < N && dim < m; i++) {
          uint64_t x = mix(i, N);
          uint32_t diff = F(x) ^ F(x ^ d);
          if (reduce(diff)) {
            if (cert) fprintf(cert, " %llx:%llx", (unsigned long long)x, (unsigned long long)d);
            add(diff); gens[ng++] = diff;
          }
        }
      }
    }
    if (cert) fprintf(cert, " dim %d\n", dim);
    if (dim == m) { nfull++; continue; }
    nproper++;
    int dec = 1; for (int i = 0; i < dim; i++) if (basis[piv[i]] & 1) dec = 0;
    nproper_dec += dec;
    printf("PROPER k=%x dim=%d decode_bit0=%d basis=", k, dim, dec);
    for (int i = 0; i < dim; i++) printf("%s%x", i ? "," : "", basis[piv[i]]);
    printf("\n");
  }
  printf("rule %d L %d width %d nonzero_k %d closure_full %d closure_proper %d proper_decode_bit0 %d\n",
         RULE, L, m, (1 << m) - 1, nfull, nproper, nproper_dec);
  if (cert) fclose(cert);
  return 0;
}
