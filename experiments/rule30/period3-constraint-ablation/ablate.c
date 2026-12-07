/* Generic pinned wall map with ablatable constraints (period-three ablation).
 *
 * Left row x (finite, bit j = cell at distance j+1 left of the centre).
 * One step at centre c: bit j of F_c(x) = f(x_{j+1}, x_j, x_{j-1}), x_{-1} = c,
 * f = elementary rule RULE (Wolfram index 4l+2c+r).  Step t (centre c_t,
 * next centre c_{t+1}) is accepted iff some r in {0,1} has
 * f(low(x_t), c_t, r) = c_{t+1}; the check is skipped when its phase is not in
 * PINMASK or the branch (low bit of x at the macro start) is not in BRMASK.
 * BRMASK = 4 selects a per-(branch, phase) mask: check (d, p) is enforced iff
 * bit d*P + p of PINMASK is set.
 * Lifetime tau = number of complete macros (|SCHED| steps) from phase 0.
 *
 * Usage:
 *   ablate RULE SCHED PINMASK BRMASK tree KMAX CAP   DFS over x < 2^(P*K)
 *   ablate RULE SCHED PINMASK BRMASK scan NBITS CAP  every x < 2^NBITS
 * tau = -1 means an exact repeat of the phase-0 state (immortal, proved by
 * the cycle); tau = -2 means CAP macros survived without a repeat.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define W 40 /* 2560 bits */
typedef struct { uint64_t w[W]; int n; } big; /* n = words in use */

static int RULE, P, SCHED[8], PINMASK, BRMASK, CAP;

static void norm(big *a) { while (a->n > 0 && a->w[a->n - 1] == 0) a->n--; }

static void step(const big *x, int c, big *y) {
  int n = x->n + 1;
  if (n > W) { fprintf(stderr, "overflow\n"); exit(3); }
  for (int i = 0; i < n; i++) {
    uint64_t xi = i < x->n ? x->w[i] : 0;
    uint64_t hi = i + 1 < x->n ? x->w[i + 1] : 0;
    uint64_t lo = i > 0 ? (i - 1 < x->n ? x->w[i - 1] : 0) : 0;
    uint64_t L = (xi >> 1) | (hi << 63);
    uint64_t C = xi;
    uint64_t R = (xi << 1) | (i > 0 ? lo >> 63 : (uint64_t)c);
    uint64_t o = 0;
    for (int m = 0; m < 8; m++)
      if ((RULE >> m) & 1) {
        uint64_t t = ((m & 4) ? L : ~L) & ((m & 2) ? C : ~C) & ((m & 1) ? R : ~R);
        o |= t;
      }
    y->w[i] = o;
  }
  y->n = n;
  norm(y);
}

static int f3(int l, int c, int r) { return (RULE >> (4 * l + 2 * c + r)) & 1; }

/* run one macro; returns 1 if accepted, x updated in place */
static int macro(big *x) {
  big y;
  int br = x->n ? (int)(x->w[0] & 1) : 0;
  int enforce = (BRMASK >> br) & 1;
  for (int p = 0; p < P; p++) {
    int c = SCHED[p], cn = SCHED[(p + 1) % P];
    int x0 = x->n ? (int)(x->w[0] & 1) : 0;
    int on = BRMASK == 4 ? (PINMASK >> (br * P + p)) & 1 : enforce && ((PINMASK >> p) & 1);
    if (on)
      if (f3(x0, c, 0) != cn && f3(x0, c, 1) != cn) return 0;
    step(x, c, &y);
    *x = y;
  }
  return 1;
}

static int eq(const big *a, const big *b) {
  return a->n == b->n && memcmp(a->w, b->w, sizeof(uint64_t) * a->n) == 0;
}

static int tau(const big *x0) {
  big x = *x0, save = *x0;
  int power = 1, lam = 0;
  for (int t = 0; t < CAP; t++) {
    if (!macro(&x)) return t;
    lam++;
    if (eq(&x, &save)) return -1;
    if (lam == power) { save = x; power <<= 1; lam = 0; }
  }
  return -2;
}

#define HMAX 2600
static long long hist[64][HMAX + 2], nimm[64], ncap[64];
static int best[64];
static big bestx[64], firstimm[64];
static int K_MAX;

static void dfs(int k, const big *s) {
  int t = tau(s);
  if (t >= 0 && t < k) return;
  if (t == -1) { if (!nimm[k]) firstimm[k] = *s; nimm[k]++; }
  else if (t == -2) ncap[k]++;
  else {
    hist[k][t < HMAX ? t : HMAX]++;
    if (t - k > best[k]) { best[k] = t - k; bestx[k] = *s; }
  }
  if (k == K_MAX) return;
  int base = P * k;
  for (int q = 0; q < (1 << P); q++) {
    big c = *s;
    for (int b = 0; b < P; b++)
      if ((q >> b) & 1) {
        int pos = base + b;
        int wi = pos / 64;
        while (c.n <= wi) c.w[c.n++] = 0;
        c.w[wi] |= 1ULL << (pos % 64);
      }
    norm(&c);
    dfs(k + 1, &c);
  }
}

static void pbig(const big *a) {
  if (a->n == 0) { printf("0"); return; }
  printf("0x");
  printf("%llx", (unsigned long long)a->w[a->n - 1]);
  for (int i = a->n - 2; i >= 0; i--) printf("%016llx", (unsigned long long)a->w[i]);
}

int main(int argc, char **argv) {
  if (argc < 8) { fprintf(stderr, "usage\n"); return 1; }
  RULE = atoi(argv[1]);
  P = (int)strlen(argv[2]);
  for (int i = 0; i < P; i++) SCHED[i] = argv[2][i] - '0';
  PINMASK = atoi(argv[3]);
  BRMASK = atoi(argv[4]);
  CAP = atoi(argv[7]);
  printf("# rule=%d sched=%s pinmask=%d brmask=%d mode=%s n=%s cap=%d\n", RULE, argv[2],
         PINMASK, BRMASK, argv[5], argv[6], CAP);
  if (!strcmp(argv[5], "scan")) {
    int nb = atoi(argv[6]);
    long long first_imm = -1, first_cap = -1, nim = 0, nc = 0;
    int mx = -1; long long argmx = 0;
    for (long long v = 0; v < (1LL << nb); v++) {
      big x; memset(&x, 0, sizeof x);
      x.w[0] = (uint64_t)v; x.n = 1; norm(&x);
      int t = tau(&x);
      if (t == -1) { nim++; if (first_imm < 0) first_imm = v; }
      else if (t == -2) { nc++; if (first_cap < 0) first_cap = v; }
      else if (t > mx) { mx = t; argmx = v; }
    }
    printf("scan nbits=%d immortal=%lld first_immortal=%lld cap_hits=%lld first_cap=%lld "
           "max_finite_tau=%d argmax=%lld\n", nb, nim, first_imm, nc, first_cap, mx, argmx);
    return 0;
  }
  K_MAX = atoi(argv[6]);
  for (int k = 0; k <= K_MAX; k++) best[k] = -1;
  big z; memset(&z, 0, sizeof z);
  dfs(0, &z);
  for (int k = 0; k <= K_MAX; k++) {
    long long tot = nimm[k] + ncap[k];
    for (int t = 0; t <= HMAX; t++) tot += hist[k][t];
    printf("K=%d nodes=%lld B=%d immortal=%lld cap=%lld argmax=", k, tot, best[k], nimm[k], ncap[k]);
    if (best[k] >= 0) pbig(&bestx[k]); else printf("-");
    if (nimm[k]) { printf(" first_immortal="); pbig(&firstimm[k]); }
    printf(" hist=");
    for (int t = 0; t <= HMAX; t++) if (hist[k][t]) printf("%d:%lld,", t - k, hist[k][t]);
    printf("\n");
  }
  return 0;
}
