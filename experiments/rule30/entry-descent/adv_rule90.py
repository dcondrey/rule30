"""Rule 90 control with the same drive (0,1,1,1) and the same G-block convention.

Stepper: x_j(t+1) = x_(j-1)(t) XOR x_(j+1)(t), i.e. y -> ((y << 1) | c) ^ (y >> 1).
1. Zero seed: b_k = G90^k(0) & 1 equals floor(log2 k) mod 2 for 1 <= k < 2^15 (and b_0 = 0).
2. The budget measure N_K(y) = #{k < K : b_k(y) = 1} for several finite seeds and K = 2^8..2^15:
   N_K/K oscillates between 1/3 (K = 2^odd) and 2/3 (K = 2^even) for every seed, so no finite
   budget exists (there is no certified entry). By linearity b_k(y) = b_k(0) XOR l_k(y) with l_k
   the undriven response to y; 'differs_from_zero_seed' counts k < K with l_k(y) = 1, which stays
   small: the divergence is carried by the drive, not by the seed.
Writes adv_rule90.json.
"""
import json
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = (0, 1, 1, 1)


def G90(y):
    for c in D:
        y = ((y << 1) | c) ^ (y >> 1)
    return y


def main():
    t0 = time.time()
    K = 1 << 15
    seeds = [0, 1, 3, 5, 15, 2354, 46826, 12345, 1 << 20, (1 << 40) - 1]
    out = dict(K=K, seeds={})
    for s in seeds:
        y, b = s, []
        for _ in range(K):
            b.append(y & 1)
            y = G90(y)
        if s == 0:
            b0 = b
            mism = [k for k in range(1, K) if b[k] != (k.bit_length() - 1) % 2]
            out["zero_seed_formula_mismatches"] = mism[:10]
            out["zero_seed_formula_holds_k_lt_2^15"] = not mism and b[0] == 0
        pref = [0]
        for v in b:
            pref.append(pref[-1] + v)
        out["seeds"][s] = {("N_2^%d" % e): pref[1 << e] for e in range(4, 16)}
        out["seeds"][s]["differs_from_zero_seed"] = sum(u != v for u, v in zip(b, b0))
        out["seeds"][s]["ratio_at_K/2"] = round(pref[K // 2] / (K // 2), 4)
        out["seeds"][s]["ratio_at_K"] = round(pref[K] / K, 4)
        out["seeds"][s]["last_bad"] = max(k for k in range(K) if b[k]) if any(b) else None
    out["seconds"] = round(time.time() - t0, 1)
    (HERE / "adv_rule90.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
