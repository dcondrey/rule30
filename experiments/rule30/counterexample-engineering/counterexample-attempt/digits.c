/* Inverse (sideways) construction of the left row from a target e in X^(4).
   Columns: a_0(t) = t mod 2, a_1(2k) = e_k, a_1(2k+1) = 1 (the pin), a_{m+1}(t) = a_m(t+1) XOR (a_m(t) OR a_{m-1}(t)).
   After e_0..e_{n-1} the time-0 cells y(-1)..y(-2n) are fixed (Lemma D); C_n = y(-1..-2n).
   Digit b_n = y(-(2n+1)) + 2 y(-(2n+2)), so C_{n+1} = C_n + 4^n b_n. y(-(2n+1)) = e_n XOR g_n(e_0..e_{n-1}).
   Modes: fib | tm | sqrt2 | greedy | look H.   Output: one line per n: n e_n b_n odd even.            */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define NM 2002
#define DIM (2*NM+4)
static unsigned char a[DIM][DIM];
static int dfa[6][2] = {{1,2},{-1,2},{1,3},{1,4},{1,5},{1,-1}};   /* X^(4): no 00, no 11111; state 0 = start */
static void extend(int n, int e) {           /* append e_n; fills the new antidiagonal */
  a[1][2*n] = e; a[1][2*n+1] = 1;
  for (int m = 1; m <= 2*n + 1; m++)
    for (int t = 2*n - m; t <= 2*n + 1 - m; t++)
      if (t >= 0) a[m+1][t] = a[m][t+1] ^ (a[m][t] | a[m-1][t]);
}
static int digit(int n) { return a[2*n+1][0] | (a[2*n+2][0] << 1); }
static int greedy_choice(int n, int q) {     /* the e_n that zeroes y(-(2n+1)), if legal */
  extend(n, 0); int e = a[2*n+1][0] ? 1 : 0;
  if (dfa[q][e] < 0) e ^= 1;
  return e;
}
static int rollout(int n, int q, int H) {    /* zero digits in a row under greedy from step n */
  int z = 0;
  for (int k = n; k < n + H && k < NM - 1; k++) {
    int e = greedy_choice(k, q); extend(k, e); q = dfa[q][e];
    if (digit(k)) break; z++;
  }
  return z;
}
int main(int argc, char **argv) {
  for (int t = 0; t < DIM; t++) a[0][t] = t & 1;
  const char *mode = argv[1]; int H = argc > 2 ? atoi(argv[2]) : 0; int Nn = 2000;
  /* fixed targets */
  static int E[NM + 10]; int len = 0;
  if (!strcmp(mode, "fib")) {                 /* Fibonacci word a->ab, b->a with a=1, b=0: no 00, no 111 */
    static char s[3][1 << 13]; strcpy(s[0], "1"); strcpy(s[1], "10");
    while (strlen(s[1]) < NM + 5) { strcpy(s[2], s[1]); strcat(s[2], s[0]); strcpy(s[0], s[1]); strcpy(s[1], s[2]); }
    for (int i = 0; i < NM + 5; i++) E[i] = s[1][i] - '0';
    len = NM + 5;
  } else if (!strcmp(mode, "tm")) {           /* Thue-Morse over blocks: 0 -> 110, 1 -> 1110 */
    for (int i = 0; len < NM + 5; i++) {
      int t = __builtin_popcount(i) & 1;
      const char *b = t ? "1110" : "110";
      for (int j = 0; b[j] && len < NM + 5; j++) E[len++] = b[j] - '0';
    }
  } else if (!strcmp(mode, "sqrt2")) {        /* Sturmian blocks: block i is 11110 if floor((i+1)s)-floor(is)=1 else 110, s = sqrt2-1 */
    double s = 1.4142135623730951 - 1.0;
    for (int i = 0; len < NM + 5; i++) {
      int t = (int)((i + 1) * s) - (int)(i * s);
      const char *b = t ? "11110" : "110";
      for (int j = 0; b[j] && len < NM + 5; j++) E[len++] = b[j] - '0';
    }
  }
  int q = 0;
  for (int n = 0; n < Nn; n++) {
    int e;
    if (len) e = E[n];
    else if (!strcmp(mode, "greedy")) e = greedy_choice(n, q);
    else {                                     /* look H: legal e_n maximising the greedy zero run from n */
      int best = -1, be = 0;
      for (int c = 0; c < 2; c++) {
        if (dfa[q][c] < 0) continue;
        extend(n, c); int z = digit(n) ? 0 : 1 + rollout(n + 1, dfa[q][c], H);
        if (z > best) { best = z; be = c; }
      }
      e = be;
    }
    if (dfa[q][e] < 0) { fprintf(stderr, "illegal target at n=%d\n", n); return 1; }
    q = dfa[q][e]; extend(n, e);
    printf("%d %d %d %d %d\n", n, e, digit(n), a[2*n+1][0], a[2*n+2][0]);
  }
  return 0;
}
