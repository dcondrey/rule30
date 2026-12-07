/* Visible-response census of the driven Rule 30 right half-line, every seed of bit length <= WMAX.

Build: cc -O3 -march=native -pthread -o census census.c
Usage: [ASET=m:v1,v2,..] ./census WORD WMAX TSTEPS L QMAX QLAG THREADS [PERSEED.csv | -] [SEEDFILE]
  ASET    optional closed set A of m-cell prefixes (values, x_1 in bit 0); first block in lift(A) is recorded
  AFREE   optional zero-phase index whose ones are counted inside the preperiod from the block of A entry on
  WORD    drive word, phase 0 at t = 0 (x_0(t) = WORD[t mod p])
  TSTEPS  horizon in updates (rounded down to whole blocks)
  L       window of the determined safe set D_L (files D_<WORD>_L<L>.lab.bin/.cls.bin); 0 = none
  QMAX    largest period (in visible samples) tried by the detector
  QLAG    reference lag (in visible samples) for slip counts
  PERSEED optional per-seed CSV output ("-" for none); SEEDFILE optional list of seeds (one per line)
Row y: cell j in bit j-1; U_b(y) = ((y << 1) | b) ^ (y | (y >> 1)), no truncation inside the light cone.
Status of a seed: P = proved (its L-prefix entered D_L at a block boundary; the remaining sample sequence is the
class-graph sequence, exact for every continuation), O = observed (period found by the detector on samples
before the horizon: q <= min(QMAX, n/10), preperiod <= 0.2 n, tail >= 10 q, least q), U = unresolved.
Cells beyond K(t) = TSTEPS + L + 2 - t are dropped at time t; they cannot reach x_1 or cells 1..L+1 by TSTEPS. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <pthread.h>

static int P, NZ, ZPH[8], WB[8], WMAX, TSTEPS, NBLK, L, QMAX, QLAG, NTH;
static int AM = 0, AFREE = -1; static uint8_t AIN[1 << 8]; /* optional small closed set A on the first AM cells (env ASET="m:v,v,..", x_1 in bit 0) */
static int32_t *LAB = NULL, *CLS = NULL; static int NCLS = 0;
static uint64_t LMASK;
static uint64_t *SEEDS = NULL; static long NSEEDS = 0;
static FILE *PS = NULL; static pthread_mutex_t MU = PTHREAD_MUTEX_INITIALIZER;
static long NEXT = 0;

#define MAXW 64
#define MAXWORDS 512
typedef struct { char w[260]; int q; long cnt[MAXW + 1]; } Word;
typedef struct {
  long cnt[MAXW + 1], st[3][MAXW + 1];
  long maxent[MAXW + 1]; uint64_t maxent_s[MAXW + 1];
  long maxa[MAXW + 1]; uint64_t maxa_s[MAXW + 1]; long nevera[MAXW + 1];
  long maxpre[2][MAXW + 1]; uint64_t maxpre_s[2][MAXW + 1];
  long maxtrig[2][MAXW + 1]; uint64_t maxtrig_s[2][MAXW + 1];
  long maxslip[2][MAXW + 1]; uint64_t maxslip_s[2][MAXW + 1];
  long infslip[MAXW + 1];
  long maxph[2][4][MAXW + 1]; uint64_t maxph_s[2][4][MAXW + 1]; /* ones at zero-phase index i inside the preperiod */
  long maxfree[2][MAXW + 1]; uint64_t maxfree_s[2][MAXW + 1]; /* ones at zero-phase index AFREE inside the preperiod, blocks >= A entry */
  Word words[MAXWORDS]; int nwords;
} Agg;

static int bitlen(uint64_t y) { return y ? 64 - __builtin_clzll(y) : 0; }

static void canon(const uint8_t *s, int q, char *out) {
  /* least rotation of s[0..q) */
  int best = 0;
  for (int r = 1; r < q; r++) {
    for (int i = 0; i < q; i++) {
      uint8_t a = s[(r + i) % q], b = s[(best + i) % q];
      if (a != b) { if (a < b) best = r; break; }
    }
  }
  for (int i = 0; i < q; i++) out[i] = '0' + s[(best + i) % q];
  out[q] = 0;
}

static long preperiod(const uint8_t *s, long n, int q) {
  long i = n - q - 1;
  while (i >= 0 && s[i] == s[i + q]) i--;
  return i + 1;
}

static void run_seed(uint64_t y, uint64_t *r, uint64_t *t, uint8_t *s, int32_t *seen, int stamp_base, Agg *A) {
  (void)stamp_base;
  int nw_cap = (TSTEPS + L + 2 + 63) / 64 + 1;
  memset(r, 0, sizeof(uint64_t) * nw_cap);
  r[0] = y;
  int width = bitlen(y); /* true support bound */
  long n = 0; long entry = -1; int cls = -1;
  int tm = 0;
  long aentry = AM ? -1 : 0;
  for (int k = 0; k <= NBLK; k++) {
    if (aentry < 0 && AIN[r[0] & ((1u << AM) - 1)]) aentry = k;
    if (L > 0 && entry < 0) {
      int32_t c = LAB[r[0] & LMASK];
      if (c >= 0) { entry = k; cls = c; }
    }
    if (k == NBLK || (entry >= 0 && aentry >= 0)) break;
    for (int i = 0; i < P; i++, tm++) {
      if (WB[i] == 0 && entry < 0) s[n++] = r[0] & 1;
      int K = TSTEPS + L + 2 - tm; /* cells kept at time tm */
      int wid = width < K ? width : K;
      int nw = (wid + 1 + 63) / 64; if (nw < 1) nw = 1;
      uint64_t b = WB[i];
      for (int j = 0; j < nw; j++) {
        uint64_t lo = j ? r[j - 1] >> 63 : b;
        uint64_t hi = (j + 1 < nw_cap) ? r[j + 1] << 63 : 0;
        t[j] = ((r[j] << 1) | lo) ^ (r[j] | (r[j] >> 1) | hi);
      }
      for (int j = 0; j < nw; j++) r[j] = t[j];
      width = wid + 1;
      int K1 = K - 1;
      if (width > K1) { /* truncate */
        int wj = K1 / 64, bj = K1 % 64;
        if (wj < nw_cap) { r[wj] &= bj ? ((1ULL << bj) - 1) : 0; for (int j = wj + 1; j < nw; j++) r[j] = 0; }
        width = K1;
      }
    }
  }
  int status; long N = n; int q = 0; long n0 = -1;
  if (entry >= 0) {
    status = 0;
    /* follow class path until repeat, append samples */
    int c = cls, steps = 0; int cyc_start_cls;
    for (;;) {
      if (seen[c] >= 0) break;
      seen[c] = steps;
      for (int kk = 0; kk < NZ; kk++) s[N++] = (CLS[2 * c] >> kk) & 1;
      c = CLS[2 * c + 1]; steps++;
    }
    cyc_start_cls = c;
    int clen = steps - seen[c];
    /* reset marks along path */
    { int c2 = cls; for (int i = 0; i < steps; i++) { int nx = CLS[2 * c2 + 1]; seen[c2] = -1; c2 = nx; } }
    /* two more cycles */
    int c2 = cyc_start_cls;
    for (int i = 0; i < 2 * clen; i++) { for (int kk = 0; kk < NZ; kk++) s[N++] = (CLS[2 * c2] >> kk) & 1; c2 = CLS[2 * c2 + 1]; }
    int CL = clen * NZ; const uint8_t *cw = s + N - CL;
    for (q = 1; q <= CL; q++) {
      if (CL % q) continue;
      int ok = 1; for (int i = 0; i + q < CL; i++) if (cw[i] != cw[i + q]) { ok = 0; break; }
      if (ok) break;
    }
    n0 = preperiod(s, N, q);
  } else {
    int qeff = QMAX < n / 10 ? QMAX : (int)(n / 10);
    status = 2;
    for (int qq = 1; qq <= qeff; qq++) {
      long p0 = preperiod(s, n, qq);
      if (p0 * 5 <= n && n - p0 >= 10L * qq) { q = qq; n0 = p0; status = 1; break; }
    }
  }
  int bl = bitlen(y);
  A->cnt[bl]++; A->st[status][bl]++;
  if (AM) { if (aentry < 0) A->nevera[bl]++; else if (aentry > A->maxa[bl]) { A->maxa[bl] = aentry; A->maxa_s[bl] = y; } }
  long trig = -1, slips = -1;
  if (status < 2) {
    trig = 0; for (long i = 0; i < n0; i++) trig += s[i];
    if (QLAG % q == 0) { slips = 0; for (long i = 0; i + QLAG < N; i++) slips += s[i] != s[i + QLAG]; }
    else A->infslip[bl]++;
    int g = status; /* 0 proved, 1 observed */
    if (AFREE >= 0 && aentry >= 0) {
      long c = 0; for (long k = aentry * NZ + AFREE; k < n0; k += NZ) c += s[k];
      if (c > A->maxfree[g][bl]) { A->maxfree[g][bl] = c; A->maxfree_s[g][bl] = y; }
    }
    for (int i = 0; i < NZ && i < 4; i++) {
      long c = 0; for (long k = i; k < n0; k += NZ) c += s[k];
      if (c > A->maxph[g][i][bl]) { A->maxph[g][i][bl] = c; A->maxph_s[g][i][bl] = y; }
    }
    if (n0 > A->maxpre[g][bl]) { A->maxpre[g][bl] = n0; A->maxpre_s[g][bl] = y; }
    if (trig > A->maxtrig[g][bl]) { A->maxtrig[g][bl] = trig; A->maxtrig_s[g][bl] = y; }
    if (slips > A->maxslip[g][bl]) { A->maxslip[g][bl] = slips; A->maxslip_s[g][bl] = y; }
    if (entry > A->maxent[bl]) { A->maxent[bl] = entry; A->maxent_s[bl] = y; }
    char cw[260];
    if (q <= 256) {
      /* tail window aligned at n0 */
      canon(s + n0, q, cw);
      int f = -1; for (int i = 0; i < A->nwords; i++) if (!strcmp(A->words[i].w, cw)) { f = i; break; }
      if (f < 0 && A->nwords < MAXWORDS) { f = A->nwords++; strcpy(A->words[f].w, cw); A->words[f].q = q; memset(A->words[f].cnt, 0, sizeof(A->words[f].cnt)); }
      if (f >= 0) A->words[f].cnt[bl]++;
    }
  }
  if (PS) {
    pthread_mutex_lock(&MU);
    fprintf(PS, "%llu,%c,%ld,%ld,%d,%ld,%ld,%ld,%ld\n", (unsigned long long)y, "POU"[status], entry, n, q, n0, trig, slips, aentry);
    pthread_mutex_unlock(&MU);
  }
  if (status == 2) {
    pthread_mutex_lock(&MU);
    long ones = 0; for (long i = n / 2; i < n; i++) ones += s[i];
    long sl = 0; for (long i = n / 2; i + QLAG < n; i++) sl += s[i] != s[i + QLAG];
    printf("UNRESOLVED seed=%llu samples=%ld ones_second_half=%ld slips_second_half=%ld\n", (unsigned long long)y, n, ones, sl);
    fflush(stdout);
    pthread_mutex_unlock(&MU);
  }
}

static void *worker(void *arg) {
  Agg *A = arg;
  int nw_cap = (TSTEPS + L + 2 + 63) / 64 + 1;
  uint64_t *r = calloc(nw_cap + 2, 8), *t = calloc(nw_cap + 2, 8);
  long smax = (long)NBLK * NZ + (long)(NCLS + 4) * 3 * NZ + 64;
  uint8_t *s = malloc(smax);
  int32_t *seen = malloc(sizeof(int32_t) * (NCLS + 1)); for (int i = 0; i <= NCLS; i++) seen[i] = -1;
  long total = SEEDS ? NSEEDS : (1L << WMAX);
  for (;;) {
    long a = __atomic_fetch_add(&NEXT, 4096, __ATOMIC_RELAXED);
    if (a >= total) break;
    long b = a + 4096 < total ? a + 4096 : total;
    for (long i = a; i < b; i++) run_seed(SEEDS ? SEEDS[i] : (uint64_t)i, r, t, s, seen, 0, A);
  }
  free(r); free(t); free(s); free(seen);
  return NULL;
}

int main(int argc, char **argv) {
  if (argc < 8) { fprintf(stderr, "usage: census WORD WMAX TSTEPS L QMAX QLAG THREADS [PERSEED|-] [SEEDFILE]\n"); return 2; }
  const char *word = argv[1]; P = strlen(word);
  for (int i = 0; i < P; i++) { WB[i] = word[i] - '0'; if (!WB[i]) ZPH[NZ++] = i; }
  WMAX = atoi(argv[2]); TSTEPS = atoi(argv[3]); L = atoi(argv[4]); QMAX = atoi(argv[5]); QLAG = atoi(argv[6]); NTH = atoi(argv[7]);
  NBLK = TSTEPS / P; TSTEPS = NBLK * P;
  if (argc > 8 && strcmp(argv[8], "-")) { PS = fopen(argv[8], "w"); fprintf(PS, "seed,status,entry_block,samples_simulated,period,preperiod,triggers_in_preperiod,slips,a_entry_block\n"); }
  if (argc > 9) {
    FILE *f = fopen(argv[9], "r"); long cap = 1024; SEEDS = malloc(cap * 8); unsigned long long v;
    while (fscanf(f, "%llu", &v) == 1) { if (NSEEDS == cap) { cap *= 2; SEEDS = realloc(SEEDS, cap * 8); } SEEDS[NSEEDS++] = v; }
    fclose(f);
  }
  { const char *as = getenv("ASET");
    { const char *af = getenv("AFREE"); if (af) AFREE = atoi(af); }
    if (as) { AM = atoi(as); const char *q = strchr(as, ':') + 1; while (*q) { AIN[atoi(q)] = 1; const char *c = strchr(q, ','); if (!c) break; q = c + 1; } } }
  if (L > 0) {
    char fn[256]; snprintf(fn, sizeof fn, "D_%s_L%d.lab.bin", word, L);
    FILE *f = fopen(fn, "rb"); if (!f) { perror(fn); return 1; }
    LAB = malloc(sizeof(int32_t) << L); if (fread(LAB, 4, 1UL << L, f) != (1UL << L)) { fprintf(stderr, "short lab\n"); return 1; } fclose(f);
    snprintf(fn, sizeof fn, "D_%s_L%d.cls.bin", word, L);
    f = fopen(fn, "rb"); fseek(f, 0, SEEK_END); long sz = ftell(f); fseek(f, 0, SEEK_SET);
    NCLS = sz / 8; CLS = malloc(sz); if (fread(CLS, 8, NCLS, f) != (size_t)NCLS) return 1; fclose(f);
    LMASK = (1ULL << L) - 1;
  }
  Agg *A = calloc(NTH, sizeof(Agg));
  for (int i = 0; i < NTH; i++) for (int g = 0; g < 2; g++) for (int w = 0; w <= MAXW; w++) { A[i].maxpre[g][w] = A[i].maxtrig[g][w] = A[i].maxslip[g][w] = -1; A[i].maxent[w] = -1; A[i].maxa[w] = -1; A[i].maxfree[g][w] = -1; for (int k = 0; k < 4; k++) A[i].maxph[g][k][w] = -1; }
  pthread_t th[64];
  for (int i = 0; i < NTH; i++) pthread_create(&th[i], NULL, worker, &A[i]);
  for (int i = 0; i < NTH; i++) pthread_join(th[i], NULL);
  if (PS) fclose(PS);
  /* merge and print JSON */
  Agg *M = calloc(1, sizeof(Agg));
  for (int w = 0; w <= MAXW; w++) { M->maxent[w] = -1; M->maxa[w] = -1; for (int g = 0; g < 2; g++) { M->maxfree[g][w] = -1; for (int k = 0; k < 4; k++) M->maxph[g][k][w] = -1; } for (int g = 0; g < 2; g++) M->maxpre[g][w] = M->maxtrig[g][w] = M->maxslip[g][w] = -1; }
  for (int i = 0; i < NTH; i++) {
    Agg *a = &A[i];
    for (int w = 0; w <= MAXW; w++) {
      M->cnt[w] += a->cnt[w]; M->infslip[w] += a->infslip[w];
      for (int s = 0; s < 3; s++) M->st[s][w] += a->st[s][w];
      M->nevera[w] += a->nevera[w];
      for (int g = 0; g < 2; g++) if (a->maxfree[g][w] > M->maxfree[g][w]) { M->maxfree[g][w] = a->maxfree[g][w]; M->maxfree_s[g][w] = a->maxfree_s[g][w]; }
      for (int g = 0; g < 2; g++) for (int k = 0; k < 4; k++)
        if (a->maxph[g][k][w] > M->maxph[g][k][w]) { M->maxph[g][k][w] = a->maxph[g][k][w]; M->maxph_s[g][k][w] = a->maxph_s[g][k][w]; }
      if (a->maxa[w] > M->maxa[w]) { M->maxa[w] = a->maxa[w]; M->maxa_s[w] = a->maxa_s[w]; }
      if (a->maxent[w] > M->maxent[w]) { M->maxent[w] = a->maxent[w]; M->maxent_s[w] = a->maxent_s[w]; }
      for (int g = 0; g < 2; g++) {
        if (a->maxpre[g][w] > M->maxpre[g][w]) { M->maxpre[g][w] = a->maxpre[g][w]; M->maxpre_s[g][w] = a->maxpre_s[g][w]; }
        if (a->maxtrig[g][w] > M->maxtrig[g][w]) { M->maxtrig[g][w] = a->maxtrig[g][w]; M->maxtrig_s[g][w] = a->maxtrig_s[g][w]; }
        if (a->maxslip[g][w] > M->maxslip[g][w]) { M->maxslip[g][w] = a->maxslip[g][w]; M->maxslip_s[g][w] = a->maxslip_s[g][w]; }
      }
    }
    for (int k = 0; k < a->nwords; k++) {
      int f = -1; for (int j = 0; j < M->nwords; j++) if (!strcmp(M->words[j].w, a->words[k].w)) { f = j; break; }
      if (f < 0) { f = M->nwords++; strcpy(M->words[f].w, a->words[k].w); M->words[f].q = a->words[k].q; }
      for (int w = 0; w <= MAXW; w++) M->words[f].cnt[w] += a->words[k].cnt[w];
    }
  }
  printf("{\"word\":\"%s\",\"wmax\":%d,\"tsteps\":%d,\"L\":%d,\"qmax\":%d,\"qlag\":%d,\"by_bitlength\":[", word, WMAX, TSTEPS, L, QMAX, QLAG);
  int first = 1;
  for (int w = 0; w <= MAXW; w++) {
    if (!M->cnt[w]) continue;
    printf("%s{\"bitlength\":%d,\"seeds\":%ld,\"proved\":%ld,\"observed\":%ld,\"unresolved\":%ld,\"infinite_slips\":%ld,"
           "\"max_entry_block\":[%ld,%llu],\"A_never_entered\":%ld,\"A_max_entry_block\":[%ld,%llu],"
           "\"proved_max_preperiod\":[%ld,%llu],\"proved_max_triggers\":[%ld,%llu],\"proved_max_slips\":[%ld,%llu],"
           "\"observed_max_preperiod\":[%ld,%llu],\"observed_max_triggers\":[%ld,%llu],\"observed_max_slips\":[%ld,%llu],",
           first ? "" : ",", w, M->cnt[w], M->st[0][w], M->st[1][w], M->st[2][w], M->infslip[w],
           M->maxent[w], (unsigned long long)M->maxent_s[w], M->nevera[w], M->maxa[w], (unsigned long long)M->maxa_s[w],
           M->maxpre[0][w], (unsigned long long)M->maxpre_s[0][w], M->maxtrig[0][w], (unsigned long long)M->maxtrig_s[0][w], M->maxslip[0][w], (unsigned long long)M->maxslip_s[0][w],
           M->maxpre[1][w], (unsigned long long)M->maxpre_s[1][w], M->maxtrig[1][w], (unsigned long long)M->maxtrig_s[1][w], M->maxslip[1][w], (unsigned long long)M->maxslip_s[1][w]);
    for (int g = 0; g < 2; g++) {
      printf("\"%s_phase_ones_in_preperiod\":[", g ? "observed" : "proved");
      for (int k = 0; k < NZ && k < 4; k++) printf("%s[%ld,%llu]", k ? "," : "", M->maxph[g][k][w], (unsigned long long)M->maxph_s[g][k][w]);
      printf("],");
    }
    printf("\"free_bit_ones_after_A_entry\":[[%ld,%llu],[%ld,%llu]],", M->maxfree[0][w], (unsigned long long)M->maxfree_s[0][w], M->maxfree[1][w], (unsigned long long)M->maxfree_s[1][w]);
    printf("\"words\":{");
    first = 0; int f2 = 1;
    for (int k = 0; k < M->nwords; k++) if (M->words[k].cnt[w]) { printf("%s\"%s\":%ld", f2 ? "" : ",", M->words[k].w, M->words[k].cnt[w]); f2 = 0; }
    printf("}}");
  }
  printf("]}\n");
  return 0;
}
