/*
 * Lazy recursive Duhamel evaluator for singleton centre queries, computed as
 * an exact demand set (pass 1, top-down over rows) and certified by a
 * bottom-up re-evaluation that reads only demanded or free cells (pass 2).
 *
 * Template: x_{t+1}(i) = sum_j K_1(j) x_t(i+j) + g(x_t(i), x_t(i+1)),
 * K the linear kernel (150: X^-1+1+X, 90: X^-1+X), g in {0, C*R, C*(1+R)}.
 * Restart identity used for cell (t,i) with r < t:
 *   x_t(i) = sum_j K_{t-r}(j) x_r(i+j)
 *          + sum_{s=r}^{t-1} sum_j K_{t-1-s}(j) g(x_s(i+j), x_s(i+j+1)).
 *
 * Free facts: row 0, |i|>t (zero), and |i|==t (value read from simulation;
 * equals 1 for rules 30, 150, 90, 210 on the singleton, checked below).
 *
 * usage: duhamel_demand KERNEL SOURCE POLICY ORDER n
 *   KERNEL 150|90; SOURCE none|and|andnot; POLICY p0|p1|p2a2|p2a4|p3|p4;
 *   ORDER L|R|Z (Z: zero-first using true values, prefer left)
 * prints one line: key=value pairs.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int64_t n_, W_;      /* n, width = 2n+3 (one guard on each side) */
static int64_t width;
static uint8_t *sim, *dem, *val2;
static int kern150, src; /* src: 0 none, 1 and, 2 andnot */
static int policy;       /* 0 p0, 1 p1, 2 p2a2, 3 p2a4, 4 p3, 5 p4 */
static char order;

static int32_t **ks; static int32_t *klen;
static int64_t wbuild;

static inline int64_t idx(int64_t t, int64_t i) { return t * width + (i + n_ + 1); }
static inline int isfree(int64_t t, int64_t i) { return t == 0 || i > t || -i > t || i == t || -i == t; }
static inline int simv(int64_t t, int64_t i) { if (i > t || -i > t) return 0; return sim[idx(t, i)]; }

static int cmp32(const void *a, const void *b) { int32_t x = *(const int32_t *)a, y = *(const int32_t *)b; return (x > y) - (x < y); }

static void build_kernels(int64_t n) {
    ks = malloc(sizeof(int32_t *) * (n + 1)); klen = malloc(sizeof(int32_t) * (n + 1));
    ks[0] = malloc(4); ks[0][0] = 0; klen[0] = 1; wbuild = 1;
    int32_t *tmp = NULL; int64_t tcap = 0;
    for (int64_t m = 1; m <= n; m++) {
        int64_t b = 1; while (b * 2 <= m) b *= 2;
        int64_t mp = m - b; int32_t L = klen[mp];
        int nsh = kern150 ? 3 : 2; int32_t sh[3];
        if (kern150) { sh[0] = -b; sh[1] = 0; sh[2] = b; } else { sh[0] = -b; sh[1] = b; }
        int64_t need = (int64_t)L * nsh; if (need > tcap) { tcap = need * 2; tmp = realloc(tmp, 4 * tcap); }
        int64_t k = 0;
        for (int s = 0; s < nsh; s++) for (int32_t q = 0; q < L; q++) tmp[k++] = ks[mp][q] + sh[s];
        /* charged as a 3-way sorted merge with mod-2 cancellation: O(nsh*L) */
        wbuild += need;
        qsort(tmp, k, 4, cmp32);
        int32_t *out = malloc(4 * (k ? k : 1)); int64_t o = 0;
        for (int64_t q = 0; q < k;) { int64_t e = q; while (e < k && tmp[e] == tmp[q]) e++; if ((e - q) & 1) out[o++] = tmp[q]; q = e; }
        ks[m] = out; klen[m] = (int32_t)o;
    }
    free(tmp);
}

static inline int gsrc(int a, int b) { return src == 1 ? (a & b) : src == 2 ? (a & (b ^ 1)) : 0; }

static void simulate(int64_t n) {
    sim[idx(0, 0)] = 1;
    for (int64_t t = 0; t < n; t++)
        for (int64_t i = -t - 1; i <= t + 1; i++) {
            int l = simv(t, i - 1), c = simv(t, i), r = simv(t, i + 1);
            int lin = kern150 ? (l ^ c ^ r) : (l ^ r);
            sim[idx(t + 1, i)] = (uint8_t)(lin ^ gsrc(c, r));
        }
}

static inline int64_t restart(int64_t t) {
    switch (policy) {
    case 0: return 0;
    case 1: return t - 1;
    case 2: return t > 4 ? t - 4 : 0;
    case 3: return t > 16 ? t - 16 : 0;
    case 4: { int64_t b = 1; while (b * 2 <= t) b *= 2; return t - b; }
    default: return t - (t & -t);
    }
}

/* which factor first: 0 left, 1 right. needs-second given first value */
static inline int first_factor(int a, int b) {
    if (order == 'L') return 0;
    if (order == 'R') return 1;
    /* Z: pick a factor that kills the product if one exists, prefer left */
    if (src == 1) { if (a == 0) return 0; if (b == 0) return 1; return 0; }
    if (src == 2) { if (a == 0) return 0; if (b == 1) return 1; return 0; }
    return 0;
}
static inline int need_second(int which, int v) {
    if (src == 1) return v == 1;                 /* C*R: zero kills */
    if (src == 2) return which == 0 ? v == 1 : v == 0; /* C*(1+R) */
    return 0;
}

static int64_t Ncount;
static inline void mark(int64_t t, int64_t i) {
    if (isfree(t, i)) return;
    int64_t k = idx(t, i); if (!dem[k]) { dem[k] = 1; }
}

static int pass1(void) {
    W_ = 0; Ncount = 0;
    mark(n_, 0);
    for (int64_t t = n_; t >= 1; t--)
        for (int64_t i = -t + 1; i <= t - 1; i++) {
            if (!dem[idx(t, i)]) continue;
            Ncount++; W_++;
            int64_t r = restart(t);
            int64_t m = t - r;
            for (int32_t q = 0; q < klen[m]; q++) { W_++; mark(r, i + ks[m][q]); }
            if (!src) continue;
            for (int64_t s = r; s < t; s++) {
                int64_t mm = t - 1 - s;
                for (int32_t q = 0; q < klen[mm]; q++) {
                    int64_t y = i + ks[mm][q];
                    int a = simv(s, y), b = simv(s, y + 1);
                    int w = first_factor(a, b);
                    W_++;
                    if (w == 0) { mark(s, y); if (need_second(0, a)) { W_++; mark(s, y + 1); } }
                    else { mark(s, y + 1); if (need_second(1, b)) { W_++; mark(s, y); } }
                }
            }
        }
    return 0;
}

static int64_t violations;
static inline int get2(int64_t t, int64_t i) {
    if (i > t || -i > t) return 0;
    if (isfree(t, i)) return sim[idx(t, i)]; /* free facts */
    int64_t k = idx(t, i);
    if (!dem[k]) { violations++; return sim[k]; }
    return val2[k];
}

static int64_t mism;
static void pass2(void) {
    violations = 0; mism = 0;
    for (int64_t t = 1; t <= n_; t++)
        for (int64_t i = -t + 1; i <= t - 1; i++) {
            int64_t k = idx(t, i);
            if (!dem[k]) continue;
            int64_t r = restart(t), m = t - r; int v = 0;
            for (int32_t q = 0; q < klen[m]; q++) v ^= get2(r, i + ks[m][q]);
            if (src)
                for (int64_t s = r; s < t; s++) {
                    int64_t mm = t - 1 - s;
                    for (int32_t q = 0; q < klen[mm]; q++) {
                        int64_t y = i + ks[mm][q];
                        /* order decision for Z uses pass-2 values (equal to truth by induction) */
                        int a, b, w;
                        if (order == 'Z') { int ta = simv(s, y), tb = simv(s, y + 1); w = first_factor(ta, tb); }
                        else w = first_factor(0, 0);
                        if (w == 0) { a = get2(s, y); if (need_second(0, a)) { b = get2(s, y + 1); v ^= gsrc(a, b); } }
                        else { b = get2(s, y + 1); if (need_second(1, b)) { a = get2(s, y); v ^= gsrc(a, b); } }
                    }
                }
            val2[k] = (uint8_t)v;
            if (v != sim[k]) mism++;
        }
}

int main(int argc, char **argv) {
    if (argc != 6) { fprintf(stderr, "usage\n"); return 2; }
    kern150 = strcmp(argv[1], "150") == 0;
    src = strcmp(argv[2], "and") == 0 ? 1 : strcmp(argv[2], "andnot") == 0 ? 2 : 0;
    const char *P[] = {"p0", "p1", "p2a2", "p2a4", "p3", "p4"};
    policy = -1; for (int k = 0; k < 6; k++) if (!strcmp(argv[3], P[k])) policy = k;
    order = argv[4][0];
    n_ = atoll(argv[5]);
    if (policy < 0 || n_ < 1) { fprintf(stderr, "bad args\n"); return 2; }
    width = 2 * n_ + 3;
    int64_t cells = (n_ + 1) * width;
    sim = calloc(cells, 1); dem = calloc(cells, 1); val2 = calloc(cells, 1);
    if (!sim || !dem || !val2) { fprintf(stderr, "oom\n"); return 3; }
    build_kernels(n_);
    simulate(n_);
    /* kernel self-check against simulated linear rule for m <= min(n,300) */
    int64_t kcheck = n_ < 300 ? n_ : 300; int kbad = 0;
    {
        int64_t w = 2 * kcheck + 3; uint8_t *a = calloc(w, 1), *b = calloc(w, 1);
        a[kcheck + 1] = 1;
        for (int64_t m = 0; m <= kcheck; m++) {
            uint8_t *row = calloc(w, 1); for (int32_t q = 0; q < klen[m]; q++) row[ks[m][q] + kcheck + 1] = 1;
            if (memcmp(row, a, w)) kbad++;
            free(row);
            memset(b, 0, w);
            for (int64_t x = 1; x < w - 1; x++) b[x] = kern150 ? (a[x - 1] ^ a[x] ^ a[x + 1]) : (a[x - 1] ^ a[x + 1]);
            memcpy(a, b, w);
        }
        free(a); free(b);
    }
    /* edge facts */
    int edgebad = 0; for (int64_t t = 1; t <= n_; t++) if (!sim[idx(t, t)] || !sim[idx(t, -t)]) edgebad++;
    pass1();
    pass2();
    int cn_eval = n_ >= 1 ? (dem[idx(n_, 0)] ? val2[idx(n_, 0)] : sim[idx(n_, 0)]) : 1;
    int cn_sim = sim[idx(n_, 0)];
    /* exact nonfree cells in the dependency cone of (n,0) */
    int64_t cone = 0; for (int64_t s = 1; s <= n_; s++) { int64_t a = s - 1 < n_ - s ? s - 1 : n_ - s; cone += 2 * a + 1; }
    int64_t ksum = 0; for (int64_t m = 0; m <= n_; m++) ksum += klen[m];
    printf("kernel=%s src=%s policy=%s order=%c n=%lld N=%lld W=%lld Wbuild=%lld cone=%lld ksum=%lld cn_eval=%d cn_sim=%d mism=%lld viol=%lld kbad=%d edgebad=%d\n",
           argv[1], argv[2], argv[3], order, (long long)n_, (long long)Ncount, (long long)W_, (long long)wbuild,
           (long long)cone, (long long)ksum, cn_eval, cn_sim, (long long)mism, (long long)violations, kbad, edgebad);
    return (mism || violations || kbad || cn_eval != cn_sim) ? 1 : 0;
}
