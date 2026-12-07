/* Determined continuations (task 3 of addendum 4).
 *
 * Phase 0. L(k) = x_{-k}(0) is the left completion of the alternating column and the response h, by the
 * sideways recurrence on time bit-vectors: C_0(t) = t mod 2, C_1 = (C_0 >> 1) ^ (C_0 | X1) with X1(2s) = h(s)
 * (odd times masked), C_{k+1} = (C_k >> 1) ^ (C_k | C_{k-1}), L(k) = C_k(0). L(2j+1) is permutive in h(j)
 * (asserted here for every step: flipping h(j) flips L(2j+1)), L(2j+2) depends on h(0..j) too. For a prefix
 * u = h(0..m-1) the determined continuation sets, for j = m, m+1, ..., h(j) to the value with L(2j+1) = 0; the
 * even equations L(2j+2) = 0, j >= m, are then checks. The row supported in [-2m, W] holds the alternating column
 * for ever exactly when some realisable response h continues u in this determined way and passes every check.
 * For each prefix this prints: the continuation of B bits, the first j >= m-1 with h(j) = h(j+1) = 1 (a proved
 * forbidden factor: no response has 11), the first j >= m with L(2j+2) = 1 (the first failed check, the exit from
 * Z_{2m}), and L(2m) (the check that a prefix of length m must itself pass when the left half is [-2m+1, -1]).
 * Modes: "all m" (every binary prefix of length m), "file path" (one prefix per line). Usage:
 * determined_continuation B all m | determined_continuation B file path
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#define NWORDS 4                       /* 256 time bits: m + B <= 127 samples */
typedef struct { uint64_t w[NWORDS]; } bv;
static bv shr1(bv a) { bv r; for (int i = 0; i < NWORDS; i++) { r.w[i] = a.w[i] >> 1; if (i + 1 < NWORDS) r.w[i] |= a.w[i + 1] << 63; } return r; }
static bv bor(bv a, bv b) { bv r; for (int i = 0; i < NWORDS; i++) r.w[i] = a.w[i] | b.w[i]; return r; }
static bv bxor(bv a, bv b) { bv r; for (int i = 0; i < NWORDS; i++) r.w[i] = a.w[i] ^ b.w[i]; return r; }
static int bit0(bv a) { return (int)(a.w[0] & 1); }
static void setbit(bv *a, int t) { a->w[t >> 6] |= 1ULL << (t & 63); }

/* L(1..kmax) from h(0..n-1); only L(k) with (k-1)/2 < n are meaningful; returns via out[] */
static void completion(const unsigned char *h, int n, int kmax, unsigned char *out) {
    bv C0 = {{0}}, X1 = {{0}};
    for (int t = 1; t < 64 * NWORDS; t += 2) setbit(&C0, t);
    for (int s = 0; s < n; s++) if (h[s]) setbit(&X1, 2 * s);
    bv B = C0, A = bxor(shr1(C0), bor(C0, X1));
    for (int k = 1; k <= kmax; k++) { out[k] = (unsigned char)bit0(A); bv nA = bxor(shr1(A), bor(A, B)); B = A; A = nA; }
}

static void run_prefix(const unsigned char *u, int m, int B) {
    int n = m + B;
    unsigned char *h = calloc(n + 1, 1), *L = calloc(2 * n + 4, 1), *L2 = calloc(2 * n + 4, 1);
    memcpy(h, u, m);
    int first11 = -1, firstfail = -1;
    for (int j = m; j < n; j++) {
        h[j] = 0; completion(h, j + 1, 2 * j + 2, L);
        h[j] = 1; completion(h, j + 1, 2 * j + 2, L2);
        if (L[2 * j + 1] == L2[2 * j + 1]) { fprintf(stderr, "permutivity violated at j=%d\n", j); exit(1); }
        h[j] = L[2 * j + 1] == 0 ? 0 : 1;         /* the value with L(2j+1) = 0 */
        int even = (h[j] == 0) ? L[2 * j + 2] : L2[2 * j + 2];
        if (even && firstfail < 0) firstfail = j;
    }
    for (int j = 0; j + 1 < n; j++) if (h[j] && h[j + 1]) { first11 = j; break; }
    completion(h, m, 2 * m, L);
    for (int s = 0; s < m; s++) putchar('0' + u[s]); putchar(' ');
    for (int s = m; s < n; s++) putchar('0' + h[s]);
    printf(" first11=%d firstfail=%d L2m=%d\n", first11, firstfail, L[2 * m]);
    free(h); free(L); free(L2);
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: %s B all m | %s B file path\n", argv[0], argv[0]); return 2; }
    int B = atoi(argv[1]);
    if (!strcmp(argv[2], "all")) {
        int m = atoi(argv[3]); if (m + B > 127) { fprintf(stderr, "m + B <= 127\n"); return 2; }
        unsigned char u[128];
        for (uint64_t p = 0; p < (1ULL << m); p++) { for (int s = 0; s < m; s++) u[s] = (p >> s) & 1; run_prefix(u, m, B); }
    } else {
        FILE *f = fopen(argv[3], "r"); if (!f) { perror("open"); return 2; }
        char line[512]; unsigned char u[128];
        while (fgets(line, sizeof line, f)) {
            int m = 0; for (char *c = line; *c == '0' || *c == '1'; c++) u[m++] = (unsigned char)(*c - '0');
            if (m == 0) continue; if (m + B > 127) { fprintf(stderr, "m + B <= 127\n"); return 2; }
            run_prefix(u, m, B);
        }
    }
    return 0;
}
