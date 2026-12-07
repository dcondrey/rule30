"""Scope checks for the relay-buffer theorem (W = argv[1]):
- z with F(z) >= 1 whose seed E^F(z) is NOT certified at block 0 (adv_lib.certified, any m);
- the absorbed-process entry maximum and the width of its argmax seed; max F for z < 2^8;
- for the plain orbits, entry block vs last bad block (both in blocks)."""
import json, sys
from multiprocessing import Pool
from adv_lib import certified as cert_any
from dev_lib import G, orbit
from dev_relay_buffer import absorbed, E_m


def work(rng):
    unc, n1, best, gaps, maxF8 = 0, 0, (0, None), {}, 0
    for z in range(*rng):
        F, k, _ = absorbed(z)
        if k > best[0]:
            best = (k, z)
        if z < 256:
            maxF8 = max(maxF8, F)
        if F >= 1:
            n1 += 1
            unc += cert_any(E_m(z, F)) is None
        rows, e, _ = orbit(z)
        bad = [i for i, r in enumerate(rows) if r & 1]
        if bad:
            g = e - bad[-1]
            gaps[g] = gaps.get(g, 0) + 1
    return unc, n1, best, gaps, maxF8


if __name__ == "__main__":
    W = int(sys.argv[1])
    U = N1 = M8 = 0
    B, GAP = (0, None), {}
    with Pool(3) as p:
        for unc, n1, best, gaps, m8 in p.imap_unordered(work, [(a, a + 4096) for a in range(0, 1 << W, 4096)]):
            U += unc; N1 += n1; M8 = max(M8, m8)
            if best[0] > B[0]:
                B = best
            for g, c in gaps.items():
                GAP[g] = GAP.get(g, 0) + c
    out = dict(W=W, F_ge_1=N1, E_F_uncertified_at_block0=U, absorbed_entry_max=B[0], argmax_seed=B[1],
               argmax_width=B[1].bit_length(), maxF_z_lt_256=M8,
               entry_minus_last_bad_hist=dict(sorted(GAP.items())[:30]), max_gap=max(GAP))
    print(json.dumps(out))
    json.dump(out, open(f"dev_scope_W{W}.json", "w"), indent=1)
