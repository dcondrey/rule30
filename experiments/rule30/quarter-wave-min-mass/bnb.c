/* Exact branch-and-bound for M(n), minimum initial mass for full quarter-wave
 * coherence at time n (n = 1 mod 4, n <= 255). Same algorithm as
 * bnb_proto.py: column j of right-front bits over times 0..n is a 256-bit
 * word; E_j(t) = a_j ^ XOR_{s<t}(E_{j-1}(s) | E_{j-2}(s)). Even depths force
 * a_j from the target at time n; odd depths branch; prune when mass > k.
 * Usage: bnb n k   -> prints "n k count nodes example(depth-order bits)".
 * count is the number of feasible initial rows of mass <= k.            */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#define NW 4
typedef struct { uint64_t w[NW]; } col;
static int N, K;
static uint64_t cnt, nodes;
static int bits[256], ex[256], have_ex;
static col MASK;

static inline void pxor_excl(const col *g, col *h) {
    /* h(t) = XOR_{s<t} g(s), t = 0..N, masked */
    uint64_t carry = 0, par = 0;
    for (int i = 0; i < NW; i++) {
        uint64_t x = (g->w[i] << 1) | carry;          /* shift left by 1 */
        carry = g->w[i] >> 63;
        x ^= x << 1; x ^= x << 2; x ^= x << 4; x ^= x << 8; x ^= x << 16; x ^= x << 32;
        if (par) x = ~x;
        par = x >> 63;
        h->w[i] = x & MASK.w[i];
    }
}
static inline int getbit(const col *c, int t) { return (c->w[t >> 6] >> (t & 63)) & 1; }

static void dfs(int j, const col *c1, const col *c2, int m) {
    nodes++;
    if (j == N) {
        cnt++;
        if (!have_ex) { memcpy(ex, bits, sizeof(bits)); have_ex = 1; }
        return;
    }
    col g, h, hc;
    for (int i = 0; i < NW; i++) g.w[i] = c1->w[i] | c2->w[i];
    pxor_excl(&g, &h);
    for (int i = 0; i < NW; i++) hc.w[i] = h.w[i] ^ MASK.w[i];
    if ((j & 1) == 0) {
        int a = ((j % 4) == 0) ^ getbit(&h, N);
        if (m + a > K) return;
        bits[j] = a;
        dfs(j + 1, a ? &hc : &h, c1, m + a);
    } else {
        bits[j] = 0;
        dfs(j + 1, &h, c1, m);
        if (m + 1 <= K) { bits[j] = 1; dfs(j + 1, &hc, c1, m + 1); }
    }
}

int main(int argc, char **argv) {
    if (argc != 3) return 2;
    N = atoi(argv[1]); K = atoi(argv[2]);
    if (N < 1 || N > 255 || N % 4 != 1) return 2;
    memset(&MASK, 0, sizeof MASK);
    for (int t = 0; t <= N; t++) MASK.w[t >> 6] |= 1ULL << (t & 63);
    col z; memset(&z, 0, sizeof z);
    dfs(0, &z, &z, 0);
    printf("%d %d %llu %llu ", N, K, (unsigned long long)cnt, (unsigned long long)nodes);
    if (have_ex) for (int j = 0; j < N; j++) putchar('0' + ex[j]); else putchar('-');
    putchar('\n');
    return 0;
}
