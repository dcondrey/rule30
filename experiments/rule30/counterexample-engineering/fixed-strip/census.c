/* Monitored left evolution census. Row L on [-N,-1], y(-N)=1, evolved under Rule 30 with x^t(0) = t mod 2.
   Death: pin (x^t(-1)=0 at odd t), or e_k = x^{2k}(-1) rejected by the A_4 DFA (00 or 11111).
   Per N: counts by cause, best death time under pin only, pin+no00, pin+A_4, and the best A_4 row.
   Not a proof of anything beyond the listed widths. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXW 4096
static int dfa[6][2] = {{1,2},{-1,2},{1,3},{1,4},{1,5},{1,-1}};
int main(int argc, char **argv) {
  int Nmax = atoi(argv[1]), Tcap = atoi(argv[2]);
  static unsigned char x[MAXW], y[MAXW];
  for (int N = 1; N <= Nmax; N++) {
    long cnt_pin = 0, cnt_00 = 0, cnt_5 = 0, cnt_cap = 0;
    int best_pin = 0, best_d1 = 0, best_d4 = 0; unsigned long best_row = 0;
    for (unsigned long L = 1UL << (N - 1); L < (1UL << N); L++) {
      memset(x, 0, sizeof x);
      for (int j = 1; j <= N; j++) x[j] = (L >> (j - 1)) & 1;   /* x[j] = cell -j; bit N-1 is y(-N) */
      int q = 0, d1 = -1, d4 = -1, dp = -1, run1 = 0, prev0 = 0, w = N, cause = 0;
      for (int t = 0; t < Tcap; t++) {
        if (t & 1) { if (!x[1]) { dp = t; if (d4 < 0) { d4 = t; cause = 1; } if (d1 < 0) d1 = t; break; } }
        else {
          int e = x[1];
          if (d1 < 0 && e == 0 && prev0) d1 = t;
          prev0 = (e == 0);
          if (d4 < 0) { int nq = dfa[q][e]; if (nq < 0) { d4 = t; cause = (e == 0) ? 2 : 3; } else q = nq; }
        }
        x[0] = t & 1; w++;
        if (w + 2 >= MAXW) { fprintf(stderr, "width cap\n"); return 1; }
        for (int j = 1; j <= w; j++) y[j] = x[j + 1] ^ (x[j] | x[j - 1]);
        memcpy(x + 1, y + 1, w);
      }
      if (dp < 0) { cnt_cap++; dp = Tcap; if (d1 < 0) d1 = Tcap; if (d4 < 0) d4 = Tcap; }
      if (cause == 1) cnt_pin++; else if (cause == 2) cnt_00++; else if (cause == 3) cnt_5++;
      if (dp > best_pin) best_pin = dp;
      if (d1 > best_d1) best_d1 = d1;
      if (d4 > best_d4) { best_d4 = d4; best_row = L; }
    }
    printf("N=%2d A4-death: pin %ld, 00 %ld, 11111 %ld, cap %ld | best death pin-only %d, pin+no00 %d, pin+A4 %d (row ",
           N, cnt_pin, cnt_00, cnt_5, cnt_cap, best_pin, best_d1, best_d4);
    for (int j = N; j >= 1; j--) putchar('0' + ((best_row >> (j - 1)) & 1));
    printf(" as y(-N)..y(-1))\n"); fflush(stdout);
  }
  return 0;
}
