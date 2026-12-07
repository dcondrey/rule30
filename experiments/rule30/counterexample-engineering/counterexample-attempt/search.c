/* (1) "deep": at each n choose e_n as the first letter of a legal word w (|w| <= D) after which the zero-digit run
       (forced e, which is then deterministic) is longest; commit one letter, repeat to n = 2000.
   (2) "sens FILE N": for the target in FILE (digit table, column 2 = e), flip each e_j, j <= N, and report which
       flips change y(-(2N+1)) XOR e_N (the function g_N) and y(-(2N+2)).                                    */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define NM 2100  /* headroom: dfs and runs read past n = 2000 */
#define DIM (2*NM+4)
static unsigned char a[DIM][DIM];
static int dfa[6][2] = {{1,2},{-1,2},{1,3},{1,4},{1,5},{1,-1}};
static void extend(int n, int e) {
  a[1][2*n] = e; a[1][2*n+1] = 1;
  for (int m = 1; m <= 2*n + 1; m++)
    for (int t = 2*n - m; t <= 2*n + 1 - m; t++)
      if (t >= 0) a[m+1][t] = a[m][t+1] ^ (a[m][t] | a[m-1][t]);
}
static int digit(int n) { return a[2*n+1][0] | (a[2*n+2][0] << 1); }
static int run_from(int n, int q, int cap) {   /* deterministic zero run starting at letter n */
  int z = 0;
  for (int k = n; k < NM - 1 && z < cap; k++) {
    extend(k, 0); int e = a[2*k+1][0];        /* the e_k that zeroes the odd cell */
    if (dfa[q][e] < 0) break;
    extend(k, e); if (a[2*k+2][0]) break;
    q = dfa[q][e]; z++;
  }
  return z;
}
static int best, bestfirst;
static void dfs(int n, int q, int depth, int D, int first) {
  int z = run_from(n, q, 64);
  if (z > best) { best = z; bestfirst = first; }
  if (depth == D) return;
  for (int c = 0; c < 2; c++) {
    if (dfa[q][c] < 0) continue;
    extend(n, c); dfs(n + 1, dfa[q][c], depth + 1, D, depth == 0 ? c : first);
  }
}
int main(int argc, char **argv) {
  for (int t = 0; t < DIM; t++) a[0][t] = t & 1;
  if (!strcmp(argv[1], "deep")) {
    int D = atoi(argv[2]), Nn = atoi(argv[3]); static int E[NM]; int q = 0;
    for (int n = 0; n < Nn; n++) {
      best = -1; bestfirst = -1;
      dfs(n, q, 0, D, -1);
      int e = bestfirst;
      if (e < 0) { extend(n, 0); e = a[2*n+1][0]; if (dfa[q][e] < 0) e ^= 1; } /* run starts now */
      E[n] = e; extend(n, e); q = dfa[q][e];
      printf("%d %d %d %d %d best_run_within_%d=%d\n", n, e, digit(n), a[2*n+1][0], a[2*n+2][0], D, best);
      fflush(stdout);
    }
  } else {
    FILE *f = fopen(argv[2], "r"); int N = atoi(argv[3]); static int E[NM]; int n, e, b, o, v, cnt = 0;
    while (fscanf(f, "%d %d %d %d %d", &n, &e, &b, &o, &v) == 5) E[cnt++] = e;
    for (int k = 0; k <= N; k++) extend(k, E[k]);
    int g0 = a[2*N+1][0] ^ E[N], h0 = a[2*N+2][0];
    printf("N=%d g_N=%d even=%d; flips of e_j changing g_N / even cell:\n", N, g0, h0);
    int ming = -1, minh = -1, cg = 0, ch = 0;
    for (int j = 0; j <= N; j++) {
      E[j] ^= 1; for (int k = j; k <= N; k++) extend(k, E[k]);
      int g = a[2*N+1][0] ^ E[N], h = a[2*N+2][0];
      E[j] ^= 1; for (int k = j; k <= N; k++) extend(k, E[k]);
      if (g != g0 && j < N) { cg++; if (ming < 0) ming = j; }
      if (h != h0) { ch++; if (minh < 0) minh = j; }
    }
    printf("  g_N sensitive to %d of %d earlier letters, earliest e_%d; even cell sensitive to %d of %d letters, earliest e_%d\n",
           cg, N, ming, ch, N + 1, minh);
  }
  return 0;
}
