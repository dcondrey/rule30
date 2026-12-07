"""Independent width-w census (consequence 4 of RESULTS-FORWARD-HALVING-LEMMA.md) with a Python-int
bitwise simulation (no numpy, no dict).

Row as an int R with bit b = s(t,-b) for b >= 1 and bit 0 = boundary s(t,0) = t mod 2.
Rule 30: s(t+1,-m) = s(t,-m-1) ^ (s(t,-m) | s(t,-m+1))  ->  R' = ((R >> 1) ^ (R | (R << 1))) with
bit 0 replaced by (t+1) mod 2.  C_k = bit 2 ^ bit 1 of R at time 2k.

Part 1, w = 2..W (exhaustive over the 2^(w-1) width-w words, bit w = 1, bits above w zero):
  count_w[k] = number of words with C_0 = ... = C_k = 1, k = 0, 1, ... until zero.
  Checks: count_w[k] == 2^(w-2-k) for all k <= floor((w-3)/2)  (the document's halving range);
          reports whether count_w[k] == 2^(w-2-k) also holds at k = floor((w-1)/2) (the document
          says halving is 'not guaranteed' there; the census table says it fails for w = 8..18);
          reports M_last(w) = last k with count > 0, and the free-phase length M_last - floor((w-1)/2).
  Compares with the RESULTS-FORWARD-BOUNDARY-CENSUS.md section-2 table for w = 8..16 (hard-coded).
Part 2, w = 2..W2 by survivor branching (levels of partial seeds), M_last(w) for w up to W2,
  compared with section 2b's M list for w = 12..30 (hard-coded).
Exit 0 iff the halving-range check passes for every w and the hard-coded tables agree."""
import sys

W = int(sys.argv[1]) if len(sys.argv) > 1 else 18
W2 = int(sys.argv[2]) if len(sys.argv) > 2 else 30

TABLE_SEC2 = {   # first entries of the census table, listed there from 'after one condition'
    8: [64, 32, 16, 5, 3, 1, 1, 1, 0],
    9: [128, 64, 32, 16, 10, 10, 8, 0],
    10: [256, 128, 64, 32, 19, 8, 8, 2, 0],
    11: [512, 256, 128, 64, 32, 20, 2, 0],
    12: [1024, 512, 256, 128, 64, 25, 10, 8, 6, 6, 6, 3, 3, 3, 0],
    13: [2048, 1024, 512, 256, 128, 64, 22, 13, 3, 3, 1, 0],
    14: [4096, 2048, 1024, 512, 256, 128, 77, 45, 24, 14, 4, 2, 2, 0],
    15: [8192, 4096, 2048, 1024, 512, 256, 128, 70, 30, 22, 13, 9, 6, 6, 6, 0],
    16: [16384, 8192, 4096, 2048, 1024, 512, 256, 117, 65, 22, 14, 10, 0],
}
M_SEC2 = {8: 8, 9: 7, 10: 8, 11: 7, 12: 14, 13: 11, 14: 13, 15: 15, 16: 12, 17: 15, 18: 16}
M_SEC2B = dict(zip(range(12, 31), [13, 10, 12, 14, 11, 14, 15, 13, 17, 16, 19, 20, 19, 19, 20, 20, 22, 23, 25]))


def advance(R, t):
    R2 = (R >> 1) ^ (R | (R << 1))
    return (R2 & ~1) | ((t + 1) & 1)


def survive_count(R, k_max):
    """Number of consecutive conditions C_0, C_1, ... satisfied (at most k_max+1)."""
    n = 0
    t = 0
    for k in range(k_max + 1):
        if ((R >> 2) & 1) ^ ((R >> 1) & 1) != 1:
            return n
        n += 1
        R = advance(R, t); t += 1
        R = advance(R, t); t += 1
    return n


ok = True
print("Part 1: exhaustive width-w census")
print(" w   floor((w-3)/2)  halving-range  at k=floor((w-1)/2): count vs 2^(w-2-k)   M_last  free-len  profile")
mlast = {}
for w in range(2, W + 1):
    kcap = 4 * w + 40
    counts = [0] * (kcap + 2)
    for free in range(1 << (w - 1)):
        R = (1 << w) | (free << 1)
        n = survive_count(R, kcap)
        for k in range(n):
            counts[k] += 1
    prof = []
    k = 0
    while counts[k] > 0:
        prof.append(counts[k]); k += 1
    prof.append(0)
    m_last = len(prof) - 2
    mlast[w] = m_last
    kh = (w - 3) // 2
    halving_ok = all(prof[k] == (1 << (w - 2 - k)) for k in range(0, kh + 1) if k < len(prof))
    if kh >= 0 and len(prof) - 1 <= kh:
        halving_ok = False
    kf = (w - 1) // 2
    at_kf = prof[kf] if kf < len(prof) else 0
    expect_kf = (1 << (w - 2 - kf)) if w - 2 - kf >= 0 else None
    still = (expect_kf is not None and at_kf == expect_kf)
    free_len = m_last - kf
    tbl_ok = True
    if w in TABLE_SEC2:
        tbl_ok = TABLE_SEC2[w] == prof
    m2_ok = True
    if w in M_SEC2:
        m2_ok = (m_last + 1) == M_SEC2[w]
    ok = ok and halving_ok and tbl_ok and m2_ok
    print(f"{w:2d}   {kh:3d}            {'PASS' if halving_ok else 'FAIL'}        "
          f"{at_kf:6d} vs {expect_kf}  {'(still halves)' if still else '(halving fails)':18s}"
          f" {m_last:3d}     {free_len:3d}   "
          f"{'table ' + ('AGREES' if tbl_ok else 'DIFFERS') if w in TABLE_SEC2 else ''}"
          f"{' M_sec2 ' + ('AGREES' if m2_ok else 'DIFFERS') if w in M_SEC2 else ''}  {prof if w <= 16 else prof[:10] + ['...']}")

print()
print("Part 2: survivor-branching census, M_last(w) = last k with a width-w word surviving C_0..C_k")
level = {0}   # partial seeds as ints over bits 1..L
L = 0
mlast2 = {}
while L < W2 + (W2 % 2):
    L += 2
    k = L // 2 - 1
    new = set()
    for s in level:
        for a in (0, 1):
            for b in (0, 1):
                R = s | (a << (L - 1)) | (b << L)
                if survive_count(R, k) == k + 1:
                    new.add(R)
    if len(new) != (1 << (L // 2)):
        print(f"level {L}: {len(new)} members, expected {1 << (L // 2)}  FAIL")
        ok = False
    level = new
    for w in (L - 1, L):
        if w < 2 or w > W2:
            continue
        words = [s for s in level if (s >> w) & 1 and (s >> (w + 1)) == 0]
        best = 0
        for s in words:
            n = survive_count(s, 4 * w + 40)
            best = max(best, n)
        mlast2[w] = best - 1
        line = f" w={w:2d}: words past controllable phase={len(words):6d}  M_last={best - 1:3d}  free-len={best - 1 - (w - 1) // 2:3d}"
        if w in mlast and mlast[w] != best - 1:
            line += f"  DISAGREES with part 1 ({mlast[w]})"; ok = False
        if w in M_SEC2B:
            agree = M_SEC2B[w] == best - 1
            line += f"  M_sec2b={M_SEC2B[w]} {'AGREES' if agree else 'DIFFERS'}"
            ok = ok and agree
        print(line, flush=True)
fl = {w: mlast2[w] - (w - 1) // 2 for w in sorted(mlast2) if 12 <= w <= 30}
print(f"free-phase length M_last - floor((w-1)/2), w=12..30: {fl}")
print(f"  min={min(fl.values())} max={max(fl.values())}")
fl_all = {w: mlast2[w] - (w - 1) // 2 for w in sorted(mlast2) if w >= 8}
print(f"free-phase length, w=8..{W2}: min={min(fl_all.values())} max={max(fl_all.values())}  {fl_all}")
print("ALL PASS" if ok else "FAILURE")
sys.exit(0 if ok else 1)
