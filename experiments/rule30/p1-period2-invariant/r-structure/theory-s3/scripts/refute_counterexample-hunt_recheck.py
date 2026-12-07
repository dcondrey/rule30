"""Independent recheck of attempt-counterexample-hunt.md: a plain per-cell Rule 30 zero-wall
simulator (no bit packing, no shared code with hunt_s3.py) recomputes K, K_hc, K_hc5 for the
seeds the document names, the width-12 record K - w = +2, the coin constant of step 4, and
compares with hunt_s3.simulate on random seeds.

usage: refute_counterexample-hunt_recheck.py
"""
import math
import sys

import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import hunt_s3 as H  # noqa: E402


def plain_K(seed_str, T):
    """seed_str spatial order (leftmost first, cell -1 last).  Returns (K, K_hc, K_hc5)."""
    w = len(seed_str)
    n = T + w + 3
    s = [0] * (n + 2)                      # s[m] = cell -m, s[0] = wall
    for m in range(1, w + 1):
        s[m] = int(seed_str[w - m])
    K = Khc = Khc5 = None
    run = 0
    for t in range(T + 1):
        if t % 2 == 0:
            k = t // 2
            if Khc is None and s[4] == 1:
                Khc = k
            if Khc5 is None and s[4] == 1:
                Khc5 = k
            run = run + 1 if s[1] == 1 else 0
            if Khc5 is None and run >= 5:
                Khc5 = k
        else:
            k = (t - 1) // 2
            if s[1] == 0:
                K = K if K is not None else k
                Khc = Khc if Khc is not None else k
                Khc5 = Khc5 if Khc5 is not None else k
                break
        s = [0] + [s[m + 1] ^ (s[m] | s[m - 1]) for m in range(1, n + 1)] + [0]
    return K, Khc, Khc5


def main():
    named = {
        12: ("110100010101", 14),
        40: ("1101110100000110100000000000101001010101", 36),
        58: ("1111100100011010101011011000111101001001010101010101010101", 54),
        61: ("1100110110011010000000010111001110110000000000100101001010101", 56),
        50: ("10011001111100010010010100010010000111011100100101", 48),
        62: (None, 23 + 31),
    }
    for w, (s, Kdoc) in named.items():
        if s is None:
            continue
        assert len(s) == w, (w, len(s))
        K, Khc, Khc5 = plain_K(s, 2 * (3 * w + 40) + 200)
        Kh = int(H.simulate(H.seed_from_str(s)[None, :], w + 2 * H.FCAP + 2)["K"][0])
        cw = (w + 1) // 2
        print(f"w={w} seed {s}: plain K={K} (doc {Kdoc}, hunt_s3 {Kh}) free={K - cw} K-w={K - w} K_hc={Khc} K_hc5={Khc5}")
    rng = np.random.default_rng(7)
    bad = 0
    for _ in range(400):
        w = int(rng.integers(8, 48))
        seed = rng.integers(0, 2, size=w, dtype=np.uint8)
        seed[w - 1] = 1
        r = H.simulate(seed[None, :], w + 2 * H.FCAP + 2)
        s = H.seed_str(seed)
        K, Khc, Khc5 = plain_K(s, 2 * (3 * w + 40) + 200)
        got = (int(r["K"][0]), int(r["Khc"][0]), int(r["Khc5"][0]))
        if got != (K, Khc, Khc5):
            bad += 1
            print(f"  MISMATCH w={w} {s}: hunt_s3 {got} plain {(K, Khc, Khc5)}")
    print(f"hunt_s3.simulate vs plain simulator on 400 random seeds (K, K_hc, K_hc5): {'PASS' if bad == 0 else f'{bad} mismatches'}")
    for N in (2 ** 19, 2 ** 24, 2 ** 29):
        emax = sum(H.coin_tail(N, f) for f in range(1, 400))
        print(f"coin E[max free | N=2^{int(math.log2(N))}] = {emax:.3f} = log2 N {emax - math.log2(N):+.3f}  (doc step 4 says log2 N + 1.3)")


if __name__ == "__main__":
    main()
