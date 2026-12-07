/* Rising tails for N-cell words under the drive 0011, and exact depth-limited tail enumeration.
 *
 *   search_rising_tails search N SAFEFILE DEPTHFILE MAXBLOCKS BUDGET [WORDFILE]
 *       For every head-01 N-cell word not listed in SAFEFILE (or for every word in WORDFILE), search
 *       a finite tail, four cells per block, whose complete finite row rises: x_1 = 1 at a phase
 *       zero.  Depth-first over tail groups.  A branch is cut when the current N-window lies in
 *       SAFEFILE (no tail rises from a tail-independent window) or when the sixteen-exterior game
 *       cannot force a rise from it (DEPTHFILE entry -1); the sixteen candidate groups are tried in
 *       increasing order of the game's forced-rise depth of the window they produce.  Iterative
 *       deepening to MAXBLOCKS (at most 28) with BUDGET nodes per depth.  Output lines are
 *       "word blocks g_1 ... g_blocks" (g_i the i-th tail group, low cell first) or "word FAIL".
 *   search_rising_tails structured N WORDFILE KMAX L
 *       For every word in WORDFILE try tails made of k <= KMAX free groups followed by the lattice
 *       continuation (ones at the cells congruent to 2 mod 7) or the zero continuation through L
 *       blocks; print the first rising tail in the same "word blocks g_1 ... g_blocks" format, where
 *       the groups spell the complete finite tail that the rise depends on, or "word FAIL".
 *   search_rising_tails depth N K
 *       Print the number of head-01 N-cell words that stay quiet through K blocks for every tail of
 *       4K cells, by enumerating every tail.
 *
 * Rows are packed little-endian, cell 1 at bit 0: 128-bit integers for the depth-first search, whose
 * tails have at most 28 groups, and arrays of 64-bit words for the structured tails.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

typedef unsigned __int128 u128;

#define MAXN 20
#define MAXBLOCKS 28

static const int DRIVE[4] = {0, 0, 1, 1};
static int N;
static int *safe;
static int *gdepth;
static long budget, nodes;
static int best_z[MAXBLOCKS];
static int best_len;

static inline u128 step(u128 row, int wall, int width) {
    u128 full = (row << 1) | (u128)wall;
    u128 nxt = full ^ (row | (row >> 1));
    u128 mask = ((u128)1 << width) - 1;
    return nxt & mask;
}

/* the row at block j from a time-zero row of the given width */
static u128 at_block(u128 row, int width, int j) {
    for (int b = 0; b < j; b++)
        for (int p = 0; p < 4; p++) { row = step(row, DRIVE[p], width); width--; }
    return row;
}

static inline uint64_t window(u128 row) { return (uint64_t)(row & (((u128)1 << N) - 1)); }

static int dfs(u128 row0, int width0, int j, int limit, int *zs) {
    nodes++;
    if (nodes > budget) return 0;
    uint64_t win = window(at_block(row0, width0, j));
    if (win & 1) { best_len = j; memcpy(best_z, zs, sizeof(int) * (size_t)j); return 1; }
    if (safe[win] || gdepth[win] < 0) return 0;
    if (j == limit) return 0;
    int order[16], keyv[16];
    for (int g = 0; g < 16; g++) {
        uint64_t w1 = window(at_block(row0 | ((u128)g << width0), width0 + 4, j + 1));
        int d = gdepth[w1];
        keyv[g] = (d < 0 || safe[w1]) ? 1000 : d;
        order[g] = g;
    }
    for (int a = 1; a < 16; a++)
        for (int b = a; b > 0 && keyv[order[b]] < keyv[order[b - 1]]; b--) {
            int t = order[b]; order[b] = order[b - 1]; order[b - 1] = t;
        }
    for (int k = 0; k < 16; k++) {
        int g = order[k];
        if (keyv[g] == 1000) continue;
        zs[j] = g;
        if (dfs(row0 | ((u128)g << width0), width0 + 4, j + 1, limit, zs)) return 1;
    }
    return 0;
}

static int read_list(const char *path, int *dst, int as_flags) {
    FILE *f = fopen(path, "r");
    if (!f) { fprintf(stderr, "cannot open %s\n", path); exit(2); }
    long long v; int k = 0;
    while (fscanf(f, "%lld", &v) == 1) {
        if (as_flags) { if (v >= 0 && v < (1LL << N)) dst[v] = 1; }
        else { if (k >= (1 << N)) break; dst[k] = (int)v; }
        k++;
    }
    fclose(f);
    return k;
}

static int run_search(int argc, char **argv) {
    N = atoi(argv[2]);
    if (N < 6 || N > MAXN) { fprintf(stderr, "N out of range\n"); return 2; }
    int maxblocks = atoi(argv[5]);
    budget = atol(argv[6]);
    if (maxblocks < 1 || maxblocks > MAXBLOCKS || budget < 1) { fprintf(stderr, "bad limits\n"); return 2; }
    safe = calloc((size_t)1 << N, sizeof(int));
    gdepth = calloc((size_t)1 << N, sizeof(int));
    read_list(argv[3], safe, 1);
    if (read_list(argv[4], gdepth, 0) != (1 << N)) { fprintf(stderr, "depth file must list 2^N entries\n"); return 2; }
    int *words = NULL, nwords = 0;
    if (argc > 7) { words = calloc((size_t)1 << N, sizeof(int)); nwords = read_list(argv[7], words, 0); }
    int found = 0, failed = 0, maxlen = 0;
    long total = 0;
    int count = words ? nwords : (1 << (N - 2));
    for (int idx = 0; idx < count; idx++) {
        uint64_t w = words ? (uint64_t)words[idx] : (uint64_t)(2 + 4 * idx);
        if ((w & 3) != 2 || (!words && safe[w])) continue;
        int zs[MAXBLOCKS], ok = 0;
        for (int limit = 1; limit <= maxblocks && !ok; limit++) {
            nodes = 0;
            ok = dfs((u128)w, N, 0, limit, zs);
            total += nodes;
        }
        if (ok) {
            found++; if (best_len > maxlen) maxlen = best_len;
            printf("%llu %d", (unsigned long long)w, best_len);
            for (int i = 0; i < best_len; i++) printf(" %d", best_z[i]);
            printf("\n");
        } else { failed++; printf("%llu FAIL\n", (unsigned long long)w); }
        fflush(stdout);
    }
    fprintf(stderr, "found=%d failed=%d max_witness_blocks=%d nodes=%ld\n", found, failed, maxlen, total);
    return 0;
}

static int run_depth(char **argv) {
    int n = atoi(argv[2]);
    int K = atoi(argv[3]);
    int width = n + 4 * K;
    if (n < 6 || K < 1 || width > 62) { fprintf(stderr, "unsupported n/K\n"); return 2; }
    uint64_t ntails = 1ULL << (4 * K);
    long count = 0;
    for (uint64_t w = 2; w < (1ULL << n); w += 4) {
        int ok = 1;
        for (uint64_t z = 0; z < ntails && ok; z++) {
            uint64_t row = w | (z << n);
            int wd = width;
            for (int b = 0; b < K && ok; b++) {
                if (row & 1) { ok = 0; break; }
                for (int p = 0; p < 4; p++) {
                    uint64_t full = (row << 1) | (uint64_t)DRIVE[p];
                    row = (full ^ (row | (row >> 1))) & ((1ULL << wd) - 1);
                    wd--;
                }
            }
            if (ok && (row & 1)) ok = 0;
        }
        if (ok) count++;
    }
    printf("%ld\n", count);
    return 0;
}

#define WORDS 24 /* 1536 cells */

static void wide_step(uint64_t *row, int wall, int width) {
    uint64_t shl[WORDS], shr[WORDS];
    uint64_t carry = (uint64_t)wall;
    for (int i = 0; i < WORDS; i++) { uint64_t top = row[i] >> 63; shl[i] = (row[i] << 1) | carry; carry = top; }
    for (int i = 0; i < WORDS; i++) shr[i] = (row[i] >> 1) | (i + 1 < WORDS ? (row[i + 1] & 1) << 63 : 0);
    for (int i = 0; i < WORDS; i++) row[i] = shl[i] ^ (row[i] | shr[i]);
    int full = width / 64, rem = width % 64;
    for (int i = full + 1; i < WORDS; i++) row[i] = 0;
    if (full < WORDS) row[full] &= rem ? (1ULL << rem) - 1 : 0;
}

static inline void set_cell(uint64_t *row, int k, int v) {
    if (v) row[k / 64] |= 1ULL << (k % 64); else row[k / 64] &= ~(1ULL << (k % 64));
}

/* first rising block of w with k free groups, then the lattice or zero continuation; 0 if none */
static int structured_rise(uint64_t w, int k, int free, int L, int lattice) {
    uint64_t row[WORDS];
    memset(row, 0, sizeof row);
    row[0] = w;
    int width = N + 4 * (k + L);
    if (width > 64 * WORDS) return 0;
    for (int b = 0; b < 4 * k; b++) set_cell(row, N + b, (free >> b) & 1);
    for (int c = N + 4 * k; c < width; c++) set_cell(row, c, lattice ? (c + 1) % 7 == 2 : 0);
    for (int block = 0; block < k + L; block++) {
        if (row[0] & 1) return block;
        for (int p = 0; p < 4; p++) { wide_step(row, DRIVE[p], width); width--; }
    }
    return (row[0] & 1) ? k + L : 0;
}

static int run_structured(char **argv) {
    N = atoi(argv[2]);
    if (N < 6 || N > MAXN) { fprintf(stderr, "N out of range\n"); return 2; }
    int kmax = atoi(argv[4]);
    int L = atoi(argv[5]);
    if (kmax < 0 || kmax > 3 || L < 1 || N + 4 * (kmax + L) > 64 * WORDS) { fprintf(stderr, "bad limits\n"); return 2; }
    FILE *f = fopen(argv[3], "r");
    if (!f) { fprintf(stderr, "cannot open %s\n", argv[3]); return 2; }
    long long w;
    int solved = 0, total = 0;
    while (fscanf(f, "%lld", &w) == 1) {
        total++;
        int done = 0;
        for (int k = 0; k <= kmax && !done; k++)
            for (int lattice = 1; lattice >= 0 && !done; lattice--)
                for (int free = 0; free < (1 << (4 * k)) && !done; free++) {
                    int block = structured_rise((uint64_t)w, k, free, L, lattice);
                    if (!block) continue;
                    done = 1; solved++;
                    printf("%lld %d", w, block);
                    for (int g = 0; g < block; g++) {
                        int value = 0;
                        for (int b = 0; b < 4; b++) {
                            int c = N + 4 * g + b;
                            int bit = (g < k) ? (free >> (4 * g + b)) & 1 : (lattice ? (c + 1) % 7 == 2 : 0);
                            value |= bit << b;
                        }
                        printf(" %d", value);
                    }
                    printf("\n");
                }
        if (!done) printf("%lld FAIL\n", w);
        fflush(stdout);
    }
    fclose(f);
    fprintf(stderr, "solved %d of %d\n", solved, total);
    return 0;
}

int main(int argc, char **argv) {
    if (argc >= 7 && strcmp(argv[1], "search") == 0) return run_search(argc, argv);
    if (argc == 6 && strcmp(argv[1], "structured") == 0) return run_structured(argv);
    if (argc == 4 && strcmp(argv[1], "depth") == 0) return run_depth(argv);
    fprintf(stderr, "usage: search N SAFEFILE DEPTHFILE MAXBLOCKS BUDGET [WORDFILE]"
                    " | structured N WORDFILE KMAX L | depth N K\n");
    return 2;
}
