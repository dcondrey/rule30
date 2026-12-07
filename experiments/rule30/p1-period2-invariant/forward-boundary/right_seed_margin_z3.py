"""Post hoc to PREREGISTRATION-RIGHT-SEED-MARGIN.md (Z3) and (Z2), written after the run.

(Z3) as pre-registered used the dictionary's direct identity run_c(e_0..e_(n-1)) = S_n(s), which
holds only for seeds with cut_0 = c (a finite row at t = -1, RESULTS-FORWARD-ENDPOINT-DICTIONARY.md
I8); the margin configurations (xhat_1..xhat_w, y) have no such row in general.  The identity for
an arbitrary seed is I10 "Shifted": run_c(e_1..e_(n+1)) = S_(n+2)(s) at scale n+1.  This script
recomputes the argmax configurations at every (n, c), and for each one computes three numbers
that must agree: (i) the prediction from the zero run z through the prefix lemma,
floor((z+1)/2) - 1 for c = 2 (w = 2n+3) and floor(z/2) for c = 3 (w = 2n+4 with leading 11);
(ii) S_(n+2)(s) by forward simulation of the pinned left half-line from the seed (the archive's
definition, pin at 2k+1 and hard-core junction); (iii) seam_history_inheritance.run on the
shifted source e_1..e_(n+1), the archive's own endpoint-form run.  Then checks (iii) <= the
joint run j_(n+1)(c) of RESULTS-REALIZABLE-RUN.md section 7 (whose sources range over all of
R_(n+1), of which the width-16 traces are a subset).

(Z2) refinement: the 50 deepest distinct-rho runs are grouped into events (same a, z): two rho
words sharing a prefix through the run are one event, not a shared cylinder.
"""
import json
import sys

import numpy as np

HERE = __file__.rsplit("/", 1)[0] if "/" in __file__ else "."
P1 = HERE + "/.."
sys.path.insert(0, HERE)
sys.path.insert(0, P1)
from right_seed_margin import JOINT, pack, reconstruct, right_traces, unpack, hexseed  # noqa: E402
from psi_kernel import Endpoint  # noqa: E402
from seam_history_inheritance import run as sh_run  # noqa: E402


def pinned_left_survival(seed_row, m_from, steps):
    """S_m(s): consecutive k >= m with x(2k,-2) != x(2k,-1) and not (x(2k-2,-1) = x(2k,-1) = 0),
    for the left half-line evolved from the time-0 row seed_row (index m = cell -m, index 0 = pin)."""
    L = len(seed_row) + 2 * steps + 4
    row = np.zeros(L, np.uint8)
    row[1:len(seed_row) + 1] = seed_row
    col1 = []
    for t in range(2 * steps + 2):
        row[0] = t & 1
        col1.append((int(row[1]), int(row[2])))
        new = np.zeros(L, np.uint8)
        new[1:-1] = row[2:] ^ (row[1:-1] | row[:-2])
        row = new
    count = 0
    for k in range(m_from, steps):
        l2k, x2 = col1[2 * k]
        pin = x2 != l2k
        junction_ok = not (col1[2 * k - 2][0] == 0 and l2k == 0)
        if pin and junction_ok:
            count += 1
        else:
            break
    return count


def main():
    M, WIDTH = 4096, 16
    N = 1 << WIDTH
    CH = 8192
    r_all = np.empty((M, N // 64), np.uint64)
    x_all = np.empty((M, N // 64), np.uint64)
    for c in range(N // CH):
        seeds = np.arange(c * CH, (c + 1) * CH)
        sbits = ((seeds[None, :] >> np.arange(WIDTH)[:, None]) & 1).astype(np.uint8)
        r = right_traces(pack(sbits), M)
        r_all[:, c * CH // 64:(c + 1) * CH // 64] = r
        x_all[:, c * CH // 64:(c + 1) * CH // 64] = reconstruct(r[0::2], M)
    rho = unpack(r_all[0::2], N).T
    X = unpack(x_all[:160], N).T  # (N, 160): xhat_1..xhat_160
    print("Z3 (corrected translation, I10 shifted): n c | w z seed | predicted S_(n+2) | forward S_(n+2) | archive run(e_1..e_(n+1)) | doc j_(n+1)(c)")
    all_ok = True
    tight = 0
    rows = []
    for n in range(13, 41):
        for c in (2, 3):
            w = 2 * n + 3 if c == 2 else 2 * n + 4
            ok_seed = X[:, w - 1] == 1
            if c == 3:
                ok_seed &= X[:, w - 2] == 1
            # zero run after w
            after = X[:, w:w + 60]
            first_one = np.where(after.any(axis=1), after.argmax(axis=1), 60)
            gap = np.where(ok_seed, first_one, -1)
            s = int(gap.argmax())
            z = int(gap[s])
            pred = (z + 1) // 2 - 1 if c == 2 else z // 2
            seed_row = X[s, :w].astype(np.uint8)
            fwd = pinned_left_survival(seed_row, n + 2, n + 2 + z + 8)
            e = [1 if b else 2 for b in rho[s, :n + 40]]
            src = tuple(e[1:n + 2])
            st = Endpoint()
            for sym in src:
                st.append(sym)
            rr, forced = sh_run(st, src, n + 1, c, "wide", 60)
            forced_ok = tuple(forced) == tuple(e[n + 2:n + 2 + len(forced)])
            j = JOINT[n + 1][0 if c == 2 else 1]
            # identity: forward S = archive run; bound: the two-sided count pred <= S (the left-only
            # run continues past an odd-position refusal with its own, possibly unrealizable, rho),
            # and pred <= doc joint (its sources range over all of R_(n+1)).  S > pred exactly when
            # the forced continuation is not the seed's own trace.
            ok = fwd == rr and pred <= fwd and pred <= j and (forced_ok == (fwd == pred))
            all_ok &= ok
            tight += pred == j
            rows.append((n, c, w, z, hexseed(s, WIDTH), pred, fwd, rr, j))
            print(f"  {n:2d} {c} | {w:3d} {z:2d} {hexseed(s, WIDTH)} | {pred:2d} | {fwd:2d} | {rr:2d} forced=seed's own: {forced_ok} | {j}"
                  f"{'' if ok else '   <-- MISMATCH'}{'  (tight)' if pred == j else ''}"
                  f"{'  [odd refusal, left-only run continues]' if fwd > pred else ''}")
    print(f"Z3 corrected: forward S_(n+2) = archive run at all {len(rows)} cells, and the two-sided count "
          f"floor((z+1)/2)-1 (c=2) / floor(z/2) (c=3) <= both and <= the doc's joint j_(n+1)(c): "
          f"{'PASS' if all_ok else 'FAIL'}; equality with the doc's joint maximum at {tight} of {len(rows)} cells")

    rec = json.load(open(HERE + "/right_seed_margin.json"))
    top = rec["top"][:50]
    events = {}
    for t in top:
        events.setdefault((t["a"], t["z"]), []).append(t["seed"])
    wins = {}
    for (a, z), seeds in sorted(events.items(), key=lambda kv: (-kv[0][1], kv[0][0])):
        s = int(seeds[0], 16)
        k0, k1 = (a + 1) // 2, (a + z - 1) // 2
        win = "".join(map(str, rho[s, k0:k1 + 1]))
        ctx = "".join(map(str, rho[s, max(0, k0 - 12):k1 + 5]))
        wins.setdefault(win, []).append((a, z, hexseed(s, WIDTH), ctx))
    mult = sorted((len(v) for v in events.values()), reverse=True)
    print(f"Z2 refined: the 50 deepest distinct-rho runs are {len(events)} events (same a, z); "
          f"multiplicities {mult[:12]}; distinct pinned rho windows among the events: {len(wins)}")
    print("  pinned window (rho_(ceil(a/2))..rho_(floor((a+z-1)/2))) : events (a, z, seed, rho context -12..+4)")
    for win, evs in sorted(wins.items(), key=lambda kv: -len(kv[1])):
        print(f"  {win:16s} x{len(evs)}: " + "; ".join(f"({a},{z},{sd}) {ctx}" for a, z, sd, ctx in evs[:4]))
    json.dump(dict(rows=rows, all_ok=all_ok, tight=tight, events=len(events), windows=len(wins), multiplicities=mult),
              open(HERE + "/right_seed_margin_z3.json", "w"), indent=1)


if __name__ == "__main__":
    main()
