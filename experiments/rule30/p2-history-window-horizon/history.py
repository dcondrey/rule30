"""History-depth window-collision horizon for orbit-only quarter-wave boundary corrections.

Runs the gates and searches of PREREGISTRATION.md. A correction remembering the
last d windows of radius r is a function of the single window of radius r+d-1 at
the earliest of those times, so the class is the existing instrument with the
current lagged by L = d-1. Reuses the lone-seed records of
../p2-orbit-window-horizon/orbit.bin. Prints JSON; --output writes it too.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "p2-orbit-window-horizon"
RECORD = np.dtype([("P", "<i8"), ("K", "<i8"), ("W", "<u8"), ("c", "u1")])
RMAX = 31
LAGS = (0, 1, 2, 3, 4, 5, 6, 8, 10, 12)
LMAX = max(LAGS)
RECORDS_SHA256 = "550184d89b8174bf7c750cf21e01357df2f1b93923e82a6a84ecf09d2dd6a53d"
NULL_SEED = 20260919
SHAPE_R = 18  # the radius whose killing pair carries Claim S; r_pair of the fixture.
RATE_R = 9  # the single radius for the pre-registered equal-current rate.


def windows(W: np.ndarray, r: int, c: int = 0) -> np.ndarray:
    """Cells [c-r, c+r] of each row, as an integer. Bit k of W is cell k - RMAX."""
    return (W >> np.uint64(RMAX + c - r)) & np.uint64((1 << (2 * r + 1)) - 1)


def pair_kill(a: np.ndarray, b: np.ndarray,
              k: np.ndarray) -> tuple[int, int, tuple[int, int] | None]:
    """Repeated (a_u, b_u) pairs, and a first repeated pair with unequal k.

    Verbatim from ../p2-orbit-window-horizon/horizon.py, so that gate G2 compares
    one implementation against the committed fixture rather than two.
    """
    order = np.lexsort((k, b, a))
    a, b, k = a[order], b[order], k[order]
    same = (a[1:] == a[:-1]) & (b[1:] == b[:-1])
    clash = same & (k[1:] != k[:-1])
    if not clash.any():
        return int(same.sum()), 0, None
    i = int(np.argmax(clash))
    s, t = sorted((int(order[i]), int(order[i + 1])))
    return int(same.sum()), int(clash.sum()), (s, t)


def vertex_returns(w: np.ndarray) -> tuple[np.ndarray, np.ndarray, int]:
    """Consecutive returns of one window. Lag-independent, so computed once per radius."""
    order = np.lexsort((np.arange(len(w)), w))
    same = w[order][1:] == w[order][:-1]
    return order[:-1][same], order[1:][same], int(same.sum())


def return_kill(cum: np.ndarray, lag: int, s: np.ndarray, t: np.ndarray,
                count: int) -> dict:
    """lambda = 1: each return fixes rho = (sum_(s<=u<t) K_(u+lag)) / (t-s)."""
    out = {"returns": count, "all_rho": False, "half": False}
    if count == 0:
        return out
    dS = cum[t + lag] - cum[s + lag]
    dt = (t - s).astype(np.int64)
    g = np.gcd(dS, dt)
    num, den = dS // g, dt // g
    out["all_rho"] = bool(((num != num[0]) | (den != den[0])).any())
    out["half"] = bool((2 * dS != dt).any())
    out["rho_first"] = [int(num[0]), int(den[0])]
    return out


def birthday_radius(T: int, width_offset: int) -> int:
    """Largest r with T^2 >= 2^(2r + offset); offset 4 for pairs, 2 for returns."""
    return max(r for r in range(RMAX + 1) if 2 * math.log2(T) >= 2 * r + width_offset)


def scan(W: np.ndarray, Wnext: np.ndarray, K: np.ndarray, lags: tuple[int, ...],
         N: int) -> dict[int, list[dict]]:
    """E1 on the pairs (W[u], Wnext[u]) labelled K[u+L]; E2 on vertex returns of W[u].

    Every lag reads u in [0, N), so the window data is bitwise identical across
    lags and only the labels move. That is gate G5.
    """
    cum = np.concatenate(([0], np.cumsum(K)))
    rows: dict[int, list[dict]] = {L: [] for L in lags}
    for r in range(RMAX + 1):
        w, wnext = windows(W, r)[:N], windows(Wnext, r)[:N]
        distinct = int(len(np.unique(w)))
        rs, rt, count = vertex_returns(w)
        for L in lags:
            rep, clashes, first = pair_kill(w, wnext, K[L:L + N])
            rows[L].append({
                "r": r, "distinct": distinct,
                "repeated_pairs": rep, "killing_pairs": clashes,
                "first_killing_pair": first, **return_kill(cum, L, rs, rt, count),
            })
    return rows


def horizons(rows: list[dict]) -> dict:
    top = lambda key: max([x["r"] for x in rows if x[key]], default=-1)
    return {"r_pair": top("killing_pairs"), "r_one": top("all_rho"),
            "r_half": top("half")}


def null_model(K: np.ndarray, seed: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Independent uniform rows of radius 32, each paired with its own Rule 30
    image, so (W, Wnext) has the orbit's one-step dependence and no time
    structure. Currents are the orbit's, permuted. Verbatim from
    ../p2-orbit-window-horizon/horizon.py."""
    rng = np.random.default_rng(seed)
    T = len(K)
    weights = np.uint64(1) << np.arange(2 * RMAX + 1, dtype=np.uint64)
    W = np.zeros(T, dtype=np.uint64)
    Wnext = np.zeros(T, dtype=np.uint64)
    for lo in range(0, T, 1 << 16):
        u = rng.integers(0, 2, size=(min(1 << 16, T - lo), 2 * RMAX + 3), dtype=np.uint8)
        left, mid, right = u[:, :-2], u[:, 1:-1], u[:, 2:]
        step = left ^ (mid | right)
        W[lo:lo + len(u)] = (mid.astype(np.uint64) * weights).sum(axis=1)
        Wnext[lo:lo + len(u)] = (step.astype(np.uint64) * weights).sum(axis=1)
    return W, Wnext, rng.permutation(K)


def fixture_gate(rows: list[dict], prior: Path) -> bool:
    """G2: the full-range lag-zero scan reproduces the committed horizon.json,
    which predates this directory. Round-trip so a tuple compares equal to a list."""
    ref = json.loads(prior.read_text())["orbit"]
    mine = json.loads(json.dumps(rows))
    keys = ("r", "distinct", "repeated_pairs", "killing_pairs", "returns",
            "all_rho", "half", "first_killing_pair")
    return len(ref) == len(mine) and all(
        all(a.get(k) == b.get(k) for k in keys) for a, b in zip(ref, mine))


def shape_gate(W: np.ndarray, K: np.ndarray, pair: tuple[int, int] | None) -> tuple[bool, dict]:
    """G4, Claim S: at a killing pair of radius SHAPE_R every function of the cells
    in [-SHAPE_R, SHAPE_R] is constant on the pair and on its successor, whatever
    its shape, so the refutation is shape-independent. Checked on every off-centre
    window inside that neighbourhood, and controlled by a cell outside it that
    does separate the two rows."""
    out: dict = {"radius": SHAPE_R, "pair": list(pair) if pair else None}
    if pair is None:
        return False, out
    s, t = pair
    rows = W[[s, t, s + 1, t + 1]]
    shapes = [(c, r) for c in range(-SHAPE_R, SHAPE_R + 1)
              for r in range(0, SHAPE_R - abs(c) + 1)]
    agree = all(bool(v[0] == v[1] and v[2] == v[3])
                for v in (windows(rows, r, c) for c, r in shapes))
    inside = ((1 << (2 * SHAPE_R + 1)) - 1) << (RMAX - SHAPE_R)
    outside = ((1 << (2 * RMAX + 1)) - 1) & ~inside
    sep_row = int(W[s] ^ W[t]) & outside
    sep_next = int(W[s + 1] ^ W[t + 1]) & outside
    out.update(off_centre_shapes=len(shapes), all_shapes_agree=agree,
               currents=[int(K[s]), int(K[t])], current_differs=bool(K[s] != K[t]),
               separating_cells_outside=[c - RMAX for c in range(2 * RMAX + 1)
                                         if (sep_row >> c) & 1],
               successor_separating_cells_outside=[c - RMAX for c in range(2 * RMAX + 1)
                                                   if (sep_next >> c) & 1])
    out["control_met"] = bool(out["separating_cells_outside"]
                              or out["successor_separating_cells_outside"])
    return bool(agree and out["current_differs"] and out["control_met"]), out


def light_cone_gate(W: np.ndarray) -> bool:
    """G7: the one step section 3's reduction rests on. Rule 30 applied to the
    2j+3 cells of W_(j+1)(u) gives the interior 2j+1 cells as W_j(u+1), at every
    radius and every time. Exact, so it does not go vacuous where nothing repeats."""
    one = np.uint64(1)
    for j in range(RMAX):
        v = windows(W, j + 1)[:-1]
        step = ((v << one) ^ (v | (v >> one))) >> one
        if not bool((step & np.uint64((1 << (2 * j + 1)) - 1) == windows(W, j)[1:]).all()):
            return False
    return True


def equal_current_rate(orbit: dict[int, list[dict]], null: dict[int, list[dict]],
                       lags: tuple[int, ...]) -> dict:
    """The one pre-registered descriptive statistic: equal lagged current at
    repeated window pairs at radius RATE_R, every lag, orbit against null, no
    pooling and no selection. Flag at |z| >= 3, Bonferroni over the lags."""
    out = {}
    for L in lags:
        o = orbit[L][RATE_R]
        n = null[L][RATE_R]
        oe = o["repeated_pairs"] - o["killing_pairs"]
        ne = n["repeated_pairs"] - n["killing_pairs"]
        z = (oe - ne) / math.sqrt(oe + ne) if oe + ne else 0.0
        out[str(L)] = {"orbit_equal": oe, "orbit_pairs": o["repeated_pairs"],
                       "null_equal": ne, "null_pairs": n["repeated_pairs"],
                       "z": round(z, 3), "flagged": abs(z) >= 3}
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", default=str(PRIOR / "orbit.bin"))
    ap.add_argument("--fixture", default=str(PRIOR / "horizon.json"))
    ap.add_argument("--output")
    ap.add_argument("--seed", type=int, default=NULL_SEED)
    args = ap.parse_args()

    raw = Path(args.records).read_bytes()
    rec = np.frombuffer(raw, dtype=RECORD)
    T = len(rec)
    P, K, W, c = (rec[f].copy() for f in ("P", "K", "W", "c"))
    N = T - 1 - LMAX

    gates = {"G1_records_sha256": hashlib.sha256(raw).hexdigest() == RECORDS_SHA256}
    gates["G3_identity"] = bool(
        (c[:-1].astype(np.int64) == P[1:] - P[:-1] + K[:-1]).all())
    gates["G7_light_cone"] = light_cone_gate(W)

    full = scan(W[:-1], W[1:], K[:-1], (0,), T - 1)[0]
    gates["G2_lag0_matches_committed_fixture"] = fixture_gate(full, Path(args.fixture))
    g4, shape = shape_gate(W, K, full[SHAPE_R]["first_killing_pair"])
    gates["G4_shape_independence"] = g4

    orbit = scan(W[:-1], W[1:], K[:-1], LAGS, N)
    null = scan(*null_model(K[:-1], args.seed), LAGS, N)

    gates["G5_repeated_pairs_lag_invariant"] = all(
        [x["repeated_pairs"] for x in side[L]] == [x["repeated_pairs"] for x in side[LAGS[0]]]
        for side in (orbit, null) for L in LAGS)

    predicted = {"r_pair": birthday_radius(T, 4), "r_half": birthday_radius(T, 2)}
    orbit_h = {L: horizons(orbit[L]) for L in LAGS}
    null_h = {L: horizons(null[L]) for L in LAGS}
    gates["G6_null_within_2_of_birthday"] = all(
        abs(null_h[L]["r_pair"] - predicted["r_pair"]) <= 2
        and abs(null_h[L]["r_half"] - predicted["r_half"]) <= 2
        and abs(null_h[L]["r_one"] - predicted["r_half"]) <= 2
        for L in LAGS)

    result = {
        "T": T, "common_range": N, "lags": list(LAGS),
        "records_sha256": hashlib.sha256(raw).hexdigest(),
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "gates": gates, "claim_s": shape, "null_seed": args.seed,
        "predicted_birthday": predicted,
        "orbit_horizons": {str(L): v for L, v in orbit_h.items()},
        "null_horizons": {str(L): v for L, v in null_h.items()},
        "equal_current_rate_r9": equal_current_rate(orbit, null, LAGS),
        "full_range_lag0": full,
        "orbit": {str(L): v for L, v in orbit.items()},
        "null": {str(L): v for L, v in null.items()},
    }
    text = json.dumps(result, indent=1)
    print(text)
    if args.output:
        Path(args.output).write_text(text + "\n")


if __name__ == "__main__":
    main()
