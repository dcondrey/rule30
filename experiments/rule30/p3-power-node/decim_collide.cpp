// Largest window radius R at which the decimation law
//   x_(2n+b) = F_b(ell(n), n mod 2^k, x_(n-R..n+R))
// is refuted by a pair n != n' with equal inputs and different outputs.
// See PREREGISTRATION.md, Part A.  Build: c++ -O2 -std=c++17 -o decim_collide decim_collide.cpp
//
// Usage: decim_collide SEQ N K [WDR_PATH]
//   SEQ: c | bern:SEED | tm | champ | rule90 | rule150 | rule210 | dlog | dpow:Q | ebit
//   (c, dlog and dpow read the WDR payload: byte offset 239, MSB-first)
// Output: one JSON line per (ell, branch) and a summary line, on stdout.
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>

typedef uint64_t u64;
typedef uint32_t u32;

static std::vector<u64> bits;  // bit i at word i>>6, position i&63
static inline int getb(const std::vector<u64>& v, u64 i) { return (v[i >> 6] >> (i & 63)) & 1; }
static inline void setb(std::vector<u64>& v, u64 i) { v[i >> 6] |= (u64)1 << (i & 63); }

static std::vector<u64> load_wdr(const char* path, u64 n) {
    FILE* f = fopen(path, "rb");
    if (!f) { perror(path); exit(2); }
    if (fseek(f, 239, SEEK_SET)) { perror("seek"); exit(2); }
    u64 nbytes = (n + 7) / 8;
    std::vector<unsigned char> raw(nbytes);
    if (fread(raw.data(), 1, nbytes, f) != nbytes) { fprintf(stderr, "short read\n"); exit(2); }
    fclose(f);
    std::vector<u64> v((n + 64) / 64 + 2, 0);
    for (u64 i = 0; i < n; i++)
        if ((raw[i >> 3] >> (7 - (i & 7))) & 1) setb(v, i);
    return v;
}

static u64 splitmix(u64& s) {
    u64 z = (s += 0x9E3779B97F4A7C15ULL);
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
    return z ^ (z >> 31);
}

static u64 iroot(u64 n, int q) {  // floor(n^(1/q)), exact
    u64 m = (u64)0;
    u64 lo = 0, hi = 1;
    while (true) {
        __int128 p = 1; bool over = false;
        for (int i = 0; i < q; i++) { p *= hi; if (p > (__int128)n) { over = true; break; } }
        if (over) break;
        hi <<= 1;
    }
    lo = hi >> 1;  // lo^q <= n < hi^q
    while (hi - lo > 1) {
        u64 mid = (lo + hi) / 2;
        __int128 p = 1; bool over = false;
        for (int i = 0; i < q; i++) { p *= mid; if (p > (__int128)n) { over = true; break; } }
        if (over) hi = mid; else lo = mid;
    }
    m = lo;
    return m;
}

static inline int ell(u64 n) { return n ? 64 - __builtin_clzll(n) : 0; }

static inline u64 spread(u64 x) {  // bit i -> bit 2i, for 32-bit x
    x &= 0xFFFFFFFFULL;
    x = (x | (x << 16)) & 0x0000FFFF0000FFFFULL;
    x = (x | (x << 8)) & 0x00FF00FF00FF00FFULL;
    x = (x | (x << 4)) & 0x0F0F0F0F0F0F0F0FULL;
    x = (x | (x << 2)) & 0x3333333333333333ULL;
    x = (x | (x << 1)) & 0x5555555555555555ULL;
    return x;
}

// Key bits from bit 62 down: x_n, x_(n-1), x_(n+1), x_(n-2), x_(n+2), ..., x_(n-31), x_(n+31).
static inline u64 key_of(u64 n) {
    u64 s = n - 31, w = s >> 6, o = s & 63;
    u64 W = bits[w] >> o;
    if (o) W |= bits[w + 1] << (64 - o);
    u64 centre = (W >> 31) & 1;
    u64 Lr = W & 0x7FFFFFFFULL;                                   // x_(n-j) at bit 31-j
    u64 Rr = (u64)(__builtin_bitreverse32((u32)((W >> 32) & 0x7FFFFFFFULL)) >> 1);  // x_(n+j) at bit 31-j
    return (centre << 62) | (spread(Lr) << 1) | spread(Rr);
}

struct Ent { u64 key; u32 n; u32 out; };

int main(int argc, char** argv) {
    if (argc < 4) { fprintf(stderr, "usage: %s SEQ N K [WDR]\n", argv[0]); return 2; }
    std::string seq = argv[1];
    u64 N = strtoull(argv[2], 0, 10);
    int K = atoi(argv[3]);
    const char* wdr = argc > 4 ? argv[4] : nullptr;
    bits.assign((N + 64) / 64 + 2, 0);
    std::vector<u64> c;
    bool needc = seq == "c" || seq == "dlog" || seq.rfind("dpow:", 0) == 0;
    if (needc) {
        if (!wdr) { fprintf(stderr, "need WDR path\n"); return 2; }
        c = load_wdr(wdr, N);
    }
    if (seq == "c") bits = c;
    else if (seq.rfind("bern:", 0) == 0) {
        u64 s = strtoull(seq.c_str() + 5, 0, 10);
        for (u64 i = 0; i < (N + 63) / 64; i++) bits[i] = splitmix(s);
        // clear bits >= N
        for (u64 i = N; i < ((N + 63) / 64) * 64; i++) bits[i >> 6] &= ~((u64)1 << (i & 63));
    } else if (seq == "tm") {
        for (u64 i = 0; i < N; i++) if (__builtin_popcountll(i) & 1) setb(bits, i);
    } else if (seq == "champ") {
        u64 pos = 0;
        for (u64 m = 1; pos < N; m++) {
            int L = ell(m);
            for (int j = L - 1; j >= 0 && pos < N; j--, pos++) if ((m >> j) & 1) setb(bits, pos);
        }
    } else if (seq == "rule90" || seq == "rule210") {
        setb(bits, 0);
    } else if (seq == "rule150") {
        for (u64 i = 0; i < N; i++) setb(bits, i);
    } else if (seq == "dlog") {
        if (getb(c, 0)) setb(bits, 0);
        for (u64 i = 1; i < N; i++) if (getb(c, ell(i) - 1)) setb(bits, i);
    } else if (seq.rfind("dpow:", 0) == 0) {
        int q = atoi(seq.c_str() + 5);
        for (u64 i = 0; i < N; i++) if (getb(c, iroot(i, q))) setb(bits, i);
    } else if (seq == "ebit") {
        for (u64 i = 1; i < N; i++) if ((i >> (ell(i) / 2)) & 1) setb(bits, i);
    } else { fprintf(stderr, "unknown seq\n"); return 2; }

    u64 nmax = (N - 2) / 2;  // need 2n+1 < N, n+31 < N
    int maxell = ell(nmax);
    u64 mod = (u64)1 << K;
    int best[2] = {-2, -2};
    u64 bestw[2][2] = {{0, 0}, {0, 0}};
    int bestell[2] = {0, 0};
    // DECIM_SUB_THRESHOLD overrides the sub-bucket size (testing the P > 1 path only)
    const char* st = getenv("DECIM_SUB_THRESHOLD");
    u64 sub_threshold = st ? strtoull(st, 0, 10) : 8000000;
    std::vector<Ent> buf;
    u64 hist[2][33] = {{0}};  // adjacent sorted differing-output pairs by common radius R (index R+1)
    for (int L = 6; L <= maxell; L++) {
        u64 lo = (u64)1 << (L - 1), hi = std::min(((u64)1 << L) - 1, nmax);
        if (lo < 31) lo = 31;
        if (lo > hi) continue;
        int er[2] = {-2, -2};
        u64 ew[2][2] = {{0, 0}, {0, 0}};
        u64 cnt[2] = {0, 0};
        u64 per = (hi - lo + 1) / mod + 1;
        int P = 1;
        while (per / P > sub_threshold && P < 64) P <<= 1;  // sub-bucket by top log2(P) key bits
        int pb = __builtin_ctz(P);
        auto consider = [&](const Ent& a, const Ent& c2) {
            u64 x = c2.key ^ a.key;
            int lcp = x ? __builtin_clzll(x) - 1 : 63;
            int R = lcp >= 1 ? (lcp - 1) / 2 : -1;
            for (int b = 0; b < 2; b++) {
                if (((c2.out >> b) & 1) == ((a.out >> b) & 1)) continue;
                hist[b][R + 1]++;
                if (R > er[b]) { er[b] = R; cnt[b] = 0; ew[b][0] = a.n; ew[b][1] = c2.n; }
                if (R == er[b]) cnt[b]++;
            }
        };
        for (u64 r = 0; r < mod; r++) {
            u64 first = lo + ((r + mod - (lo % mod)) % mod);
            // Sub-buckets hold increasing top-key-bit values, so their concatenation is the
            // globally sorted order; the pair straddling each sub-bucket boundary is compared too.
            Ent prev{0, 0, 0};
            bool have_prev = false;
            for (int p = 0; p < P; p++) {
                buf.clear();
                for (u64 n = first; n <= hi; n += mod) {
                    u64 k = key_of(n);
                    if (pb && (int)(k >> (63 - pb)) != p) continue;
                    u32 out = getb(bits, 2 * n) | (getb(bits, 2 * n + 1) << 1);
                    buf.push_back({k, (u32)n, out});
                }
                std::sort(buf.begin(), buf.end(), [](const Ent& a, const Ent& b) {
                    return a.key != b.key ? a.key < b.key : a.n < b.n;
                });
                if (buf.empty()) continue;
                if (have_prev) consider(prev, buf[0]);
                for (size_t i = 1; i < buf.size(); i++) consider(buf[i - 1], buf[i]);
                prev = buf.back();
                have_prev = true;
            }
        }
        for (int b = 0; b < 2; b++) {
            printf("{\"seq\":\"%s\",\"N\":%llu,\"k\":%d,\"ell\":%d,\"branch\":%d,\"n_lo\":%llu,\"n_hi\":%llu,"
                   "\"maxR\":%d,\"adjacent_pairs_at_maxR\":%llu,\"witness\":[%llu,%llu]}\n",
                   seq.c_str(), (unsigned long long)N, K, L, b, (unsigned long long)lo, (unsigned long long)hi,
                   er[b], (unsigned long long)cnt[b], (unsigned long long)ew[b][0], (unsigned long long)ew[b][1]);
            if (er[b] > best[b]) { best[b] = er[b]; bestell[b] = L; bestw[b][0] = ew[b][0]; bestw[b][1] = ew[b][1]; }
        }
        fflush(stdout);
    }
    printf("{\"summary\":true,\"seq\":\"%s\",\"N\":%llu,\"k\":%d,\"maxR\":[%d,%d],\"ell\":[%d,%d],"
           "\"witness0\":[%llu,%llu],\"witness1\":[%llu,%llu],\"radius_cap\":31}\n",
           seq.c_str(), (unsigned long long)N, K, best[0], best[1], bestell[0], bestell[1],
           (unsigned long long)bestw[0][0], (unsigned long long)bestw[0][1],
           (unsigned long long)bestw[1][0], (unsigned long long)bestw[1][1]);
    for (int b = 0; b < 2; b++) {
        printf("{\"hist\":true,\"seq\":\"%s\",\"N\":%llu,\"k\":%d,\"branch\":%d,\"adjacent_pairs_by_R_from_minus1\":[",
               seq.c_str(), (unsigned long long)N, K, b);
        for (int i = 0; i < 33; i++) printf("%s%llu", i ? "," : "", (unsigned long long)hist[b][i]);
        printf("]}\n");
    }
    return 0;
}
