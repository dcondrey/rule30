"""Q3 of SCOPE.md: the source column at -1 on a driven half-plane.

With the centre c periodic and rho = column 1 arbitrary, left permutivity gives
    Rule 30 : l_t = c_(t+1) XOR (c_t OR rho_t)
    Rule 210: l_t = c_(t+1) XOR ((NOT c_t) AND rho_t)
and the Rule 90 split source at -1 is s_t = l_t (1 - c_t) for Rule 30 (source
q AND NOT r of F_30 = F_90 XOR q(1-r), evaluated at cells (-1, 0)); for Rule 210
the analogous decomposition F_210 = F_90 XOR q r gives s_t = l_t c_t.

Exhaustively over every rho word of length M and every centre word of period
<= 6 (all rotations, so every phase), check
  (i)  s_t = 0 off the zero set of c (Rule 30) and s_t = c_(t+1) XOR rho_t on it;
  (ii) the number of rho words whose zero-set restriction has period exactly q,
       against the same count for the source restriction, for q = 1..Q.
Output: driven_source.json.
"""
from __future__ import annotations

import json
import time
from itertools import product
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def exact_periods(vals: np.ndarray, m: int, Q: int) -> dict[str, int]:
    """Count of sequences (bit m-1-k = element k) whose minimal period is q <= Q."""
    out = {}
    minimal = np.zeros(vals.shape, dtype=np.int64)
    for q in range(1, Q + 1):
        if q >= m:
            break
        mask = np.uint32((1 << (m - q)) - 1)
        per = ((vals ^ (vals >> np.uint32(q))) & mask) == 0
        newly = per & (minimal == 0)
        minimal[newly] = q
        out[str(q)] = int(newly.sum())
    return out


def main(M: int = 20, Q: int = 8) -> None:
    t0 = time.time()
    rho = np.arange(1 << M, dtype=np.uint32)
    bits = [(rho >> np.uint32(M - 1 - t)) & np.uint32(1) for t in range(M)]
    results = []
    identity_failures = 0
    for p in range(1, 7):
        for w in product("01", repeat=p):
            c = [int(ch) for ch in w]
            if p > 1 and any(w == w[:d] * (p // d) for d in range(1, p) if p % d == 0):
                continue  # non-primitive: already covered at its primitive period
            cs = [c[t % p] for t in range(M + 1)]
            zs = [t for t in range(M) if cs[t] == 0]
            l30 = [np.uint32(cs[t + 1]) ^ (np.uint32(cs[t]) | bits[t]) for t in range(M)]
            l210 = [np.uint32(cs[t + 1]) ^ (np.uint32(1 - cs[t]) & bits[t]) for t in range(M)]
            s30 = [l30[t] & np.uint32(1 - cs[t]) for t in range(M)]
            s210 = [l210[t] & np.uint32(cs[t]) for t in range(M)]
            # (i) the identity on and off the zero set
            for t in range(M):
                if cs[t] == 1:
                    identity_failures += int((s30[t] != 0).sum())
                else:
                    identity_failures += int((s30[t] != (np.uint32(cs[t + 1]) ^ bits[t])).sum())
                    identity_failures += int((s210[t] != 0).sum())
            rec = {"word": "".join(w), "period": p, "zero_count": len(zs)}
            if zs:
                m = len(zs)
                pack = lambda seq: sum((seq[t].astype(np.uint32) << np.uint32(m - 1 - k))
                                       for k, t in enumerate(zs)) if m else None
                rho_z = pack(bits)
                s_z = pack(s30)
                rec["rho_on_zero_set_periods"] = exact_periods(rho_z, m, Q)
                rec["source30_on_zero_set_periods"] = exact_periods(s_z, m, Q)
                rec["source30_equals_rho_xor_next_centre"] = bool(
                    np.array_equal(s_z, rho_z ^ pack([np.full_like(bits[0], cs[t + 1]) for t in range(M)])))
                # Rule 210 source lives on the one set: compare there
                os_ = [t for t in range(M) if cs[t] == 1]
                if os_:
                    m1 = len(os_)
                    pk1 = lambda seq: sum((seq[t].astype(np.uint32) << np.uint32(m1 - 1 - k))
                                          for k, t in enumerate(os_))
                    rec["rho_on_one_set_periods"] = exact_periods(pk1(bits), m1, Q)
                    rec["source210_on_one_set_periods"] = exact_periods(pk1(s210), m1, Q)
            results.append(rec)
            print(f"[{time.time()-t0:6.1f}s] {''.join(w)} zeros={len(zs)}", flush=True)
    out = {"date": "2026-09-29", "M": M, "Q": Q, "identity_failures": identity_failures,
           "wall_seconds": time.time() - t0, "results": results}
    (HERE / "driven_source.json").write_text(json.dumps(out, indent=1))
    print("identity_failures", identity_failures)


if __name__ == "__main__":
    main()
