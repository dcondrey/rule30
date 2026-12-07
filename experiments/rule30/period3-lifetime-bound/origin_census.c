/* Exhaustive lifetimes of the full 011 coding-origin words R(v), |v| <= KMAX.
 * Usage: ./origin_census KMAX [split_bit]   (split_bit 0/1 restricts v_0; -1 = all)
 * R(empty)=empty; R(v d) = Theta_d(R(v)) = P_d (R(v)|B_d), B_0=000,B_1=111,
 * P_0=200,P_1=202. tau = number of successful zero-tail-dual transitions.
 * Conventions copied from tp3-image-rank/origin_b2_control.py. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static const int FLIP[3] = {0, 1, 1};
static const int SEC[3][2] = {{0, 2}, {2, 0}, {2, 1}};
static const unsigned char PRE[2][3] = {{2, 0, 0}, {2, 0, 2}};
#define MAXK 40
#define CAP 400
#define BUF (3 * (MAXK + CAP) + 8)
static int KMAX;
/* act on 3-bit value; writes section into out (may alias? no) ; returns output */
static int act(const unsigned char *w, int n, int value, unsigned char *out) {
  for (int i = 0; i < n; i++) {
    int letter = w[i], o = 0;
    for (int b = 0; b < 3; b++) {
      int old = (value >> b) & 1;
      o |= (old ^ FLIP[letter]) << b;
      letter = SEC[letter][old];
    }
    value = o;
    if (out) out[i] = (unsigned char)letter;
  }
  return value;
}
static unsigned char wa[BUF], wb[BUF];
static int lifetime(const unsigned char *w, int n, int *branches) {
  memcpy(wa, w, n);
  int len = n, t = 0;
  unsigned char *cur = wa, *nxt = wb;
  for (;;) {
    int d;
    if (act(cur, len, 0, NULL) == 0) d = 0;
    else if (act(cur, len, 7, NULL) == 0) d = 1;
    else return t;
    if (branches && t < 62) *branches |= d << t;
    act(cur, len, 7 * d, nxt + 3);
    memcpy(nxt, PRE[d], 3);
    len += 3;
    /* strip trailing zeros (inert: D(v0^k)=D(v)0^k) */
    while (len > 0 && nxt[len - 1] == 0) len--;
    unsigned char *tmp = cur; cur = nxt; nxt = tmp;
    t++;
    if (t >= CAP) { fprintf(stderr, "CAP reached\n"); exit(2); }
  }
}
static unsigned char word[MAXK + 1][3 * MAXK + 3];
static long long cnt[MAXK + 1][CAP + 1];
static int best[MAXK + 1];
static unsigned long long bestv[MAXK + 1];
static int bestbr[MAXK + 1];
static int maxdelta[MAXK + 1];           /* max tau(R(vd)) - tau(R(v)) at depth k */
static unsigned long long deltav[MAXK + 1];
static int mindelta[MAXK + 1];
static void dfs(int k, unsigned long long v, int parent_tau) {
  int br = 0;
  int tau = lifetime(word[k], 3 * k, &br);
  cnt[k][tau]++;
  if (tau > best[k] || (tau == best[k] && best[k] < 0)) { best[k] = tau; bestv[k] = v; bestbr[k] = br; }
  if (k > 0) {
    int dl = tau - parent_tau;
    if (dl > maxdelta[k]) { maxdelta[k] = dl; deltav[k] = v; }
    if (dl < mindelta[k]) mindelta[k] = dl;
  }
  if (k == KMAX) return;
  for (int d = 0; d < 2; d++) {
    memcpy(word[k + 1], PRE[d], 3);
    act(word[k], 3 * k, 7 * d, word[k + 1] + 3);
    dfs(k + 1, v | ((unsigned long long)d << k), tau);
  }
}
int main(int argc, char **argv) {
  KMAX = atoi(argv[1]);
  int split = argc > 2 ? atoi(argv[2]) : -1;
  if (KMAX > MAXK) return 1;
  for (int k = 0; k <= KMAX; k++) { best[k] = -1; maxdelta[k] = -1000; mindelta[k] = 1000; }
  if (split < 0) dfs(0, 0, 0);
  else {
    int br = 0; int tau0 = lifetime(word[0], 0, &br); (void)tau0;
    memcpy(word[1], PRE[split], 3);
    dfs(1, (unsigned long long)split, tau0);
  }
  /* v printed as v_0 v_1 ... v_{K-1} (chronological) */
  for (int k = 0; k <= KMAX; k++) {
    if (best[k] < 0) continue;
    printf("K=%d max_tau=%d argmax_v=", k, best[k]);
    for (int i = 0; i < k; i++) putchar('0' + (int)((bestv[k] >> i) & 1));
    printf(" branches=");
    for (int i = 0; i < best[k] && i < 62; i++) putchar('0' + ((bestbr[k] >> i) & 1));
    printf(" maxdelta=%d mindelta=%d delta_v=", maxdelta[k], mindelta[k]);
    for (int i = 0; i < k; i++) putchar('0' + (int)((deltav[k] >> i) & 1));
    printf(" hist=");
    for (int t = 0; t <= CAP; t++) if (cnt[k][t]) printf("%d:%lld,", t, cnt[k][t]);
    printf("\n");
  }
  return 0;
}
