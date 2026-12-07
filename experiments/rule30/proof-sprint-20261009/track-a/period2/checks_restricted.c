/* Survival of the finite-row checks over every seed of width <= W (task 2 of addendum 4).
 *
 * Phase 0, drive x_0(t) = t mod 2. For every seed R on positions 1..W: the response h_R(s) = x_1(2s) from the
 * right half-line (128-bit words: positions 0..127, enough because L(k) reads h(0..(k-1)/2) and h(s) reads
 * positions <= 2s+1), the left completion L_R(k) = x_{-k}(0) for k = 1..W+jmax by the sideways recurrence on
 * time bit-vectors (bit t = time t): C_0 = alternating, C_1 = (C_0 >> 1) ^ (C_0 | X1), C_{k+1} = (C_k >> 1) ^
 * (C_k | C_{k-1}), L(k) = bit 0 of C_k (extremal_rows.py, same recurrence on 64 bits). z_R = length of the zero
 * run of L_R starting at position W+1, capped at jmax. Output: the histogram of z_R over the 2^W seeds, so that
 * rho_j = #{R : z_R >= j} / 2^W, and the conditional survival rho_j / rho_{j-1} per position k = W + j with its
 * parity. The maximum z_R is K(W, 0), the exact overhang of PERIOD2_DECISION.md addendum 2 (cross-check).
 * Usage: checks_restricted W jmax [threads]
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <pthread.h>
typedef unsigned __int128 u128;
static int W, JMAX, KMAX, TMAX;
typedef struct { uint64_t lo, hi; uint64_t *hist; } job_t;

static void *work(void *arg) {
    job_t *j = (job_t *)arg;
    u128 one = 1;
    u128 tmask = (TMAX + 1 >= 128) ? ~(u128)0 : ((one << (TMAX + 1)) - 1);
    u128 C0 = 0; for (int t = 0; t <= TMAX; t += 2) if (t + 1 <= TMAX) C0 |= one << (t + 1);   /* bit t = t mod 2 */
    for (uint64_t R0 = j->lo; R0 < j->hi; R0++) {
        u128 R = ((u128)R0) << 1; u128 X1 = 0;
        for (int t = 0; t <= TMAX; t++) {
            X1 |= ((R >> 1) & one) << t;            /* x_1(t) for every t; odd-time values are masked by c = 1 below */
            u128 nw = (R << 1) ^ (R | (R >> 1));
            R = (nw & ~one) | (u128)((t + 1) & 1);
        }
        u128 B = C0, A = ((B >> 1) ^ (B | X1)) & tmask;   /* column -1 valid on times 0..TMAX-1 */
        int z = 0, k = 1;
        /* L(k) for k = 1..KMAX; column -k valid on times 0..TMAX-k */
        for (k = 1; k <= KMAX; k++) {
            int Lk = (int)(A & one);
            if (k > W) { if (Lk == 0) { z++; if (z >= JMAX) break; } else break; }
            u128 nA = ((A >> 1) ^ (A | B)); B = A; A = nA;
        }
        j->hist[z]++;
    }
    return NULL;
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: %s W jmax [threads]\n", argv[0]); return 2; }
    W = atoi(argv[1]); JMAX = atoi(argv[2]); int nth = argc > 3 ? atoi(argv[3]) : 8;
    KMAX = W + JMAX; TMAX = KMAX;            /* C_k(0) needs C_1(0..k-1): times to KMAX-1 suffice */
    if (TMAX + 1 > 127 || W > 40) { fprintf(stderr, "W + jmax <= 126\n"); return 2; }
    uint64_t total = 1ULL << W;
    pthread_t th[64]; job_t jobs[64];
    for (int i = 0; i < nth; i++) {
        jobs[i].lo = total * i / nth; jobs[i].hi = total * (i + 1) / nth;
        jobs[i].hist = calloc(JMAX + 1, sizeof(uint64_t));
        pthread_create(&th[i], NULL, work, &jobs[i]);
    }
    uint64_t *hist = calloc(JMAX + 1, sizeof(uint64_t));
    for (int i = 0; i < nth; i++) { pthread_join(th[i], NULL); for (int z = 0; z <= JMAX; z++) hist[z] += jobs[i].hist[z]; }
    printf("W=%d seeds=%llu jmax=%d\n", W, (unsigned long long)total, JMAX);
    int kmaxz = 0; for (int z = 0; z <= JMAX; z++) if (hist[z]) kmaxz = z;
    printf("K(W,0) = max z = %d%s\n", kmaxz, kmaxz >= JMAX ? " (capped)" : "");
    printf("j k=W+j parity  survivors   rho_j        rho_j/rho_{j-1}\n");
    uint64_t prev = total;
    for (int jj = 0; jj <= kmaxz; jj++) {
        uint64_t surv = 0; for (int z = jj; z <= JMAX; z++) surv += hist[z];
        printf("%2d %3d %s %12llu %.6e %.4f\n", jj, W + jj, ((W + jj) & 1) ? "odd " : "even",
               (unsigned long long)surv, (double)surv / total, prev ? (double)surv / prev : 0.0);
        prev = surv;
    }
    printf("histogram z: "); for (int z = 0; z <= kmaxz; z++) printf("%d:%llu ", z, (unsigned long long)hist[z]); printf("\n");
    return 0;
}
