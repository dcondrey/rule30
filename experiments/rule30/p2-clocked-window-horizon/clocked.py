"""Phase-matched window-collision horizon for clocked quarter-wave boundary corrections.

Reuses the lone-seed records of ../p2-orbit-window-horizon/orbit.bin and runs the
gates and searches of PREREGISTRATION.md over the clock periods swept there.
Prints JSON; --output writes it too.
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
PERIODS = (1, 2, 3, 4, 5, 6, 7, 8, 12, 16)
RECORDS_SHA256 = "550184d89b8174bf7c750cf21e01357df2f1b93923e82a6a84ecf09d2dd6a53d"
NULL_SEED = 20260919
# (p, r, s, t): a phase-matched killing pair that must be found, and one that must not.
WITNESS_KILL = (4, 2, 29, 41)
WITNESS_NOT_KILL = (4, 5, 20, 31)


def windows(W: np.ndarray, r: int) -> np.ndarray:
    return (W >> np.uint64(RMAX - r)) & np.uint64((1 << (2 * r + 1)) - 1)


def pair_kill(ph: np.ndarray, a: np.ndarray, b: np.ndarray,
              k: np.ndarray) -> tuple[int, int, tuple[int, int] | None]:
    """Repeated (phase, a_t, b_t) triples, and a first repeated one with unequal k."""
    order = np.lexsort((k, b, a, ph))
    ph, a, b, k = ph[order], a[order], b[order], k[order]
    same = (ph[1:] == ph[:-1]) & (a[1:] == a[:-1]) & (b[1:] == b[:-1])
    clash = same & (k[1:] != k[:-1])
    if not clash.any():
        return int(same.sum()), 0, None
    i = int(np.argmax(clash))
    s, t = sorted((int(order[i]), int(order[i + 1])))
    return int(same.sum()), int(clash.sum()), (s, t)


def return_kill(ph: np.ndarray, w: np.ndarray, S: np.ndarray) -> dict:
    """lambda = 1: consecutive returns of a vertex (phase, window) fix rhobar = dS/dt."""
    order = np.lexsort((np.arange(len(w)), w, ph))
    same = (w[order][1:] == w[order][:-1]) & (ph[order][1:] == ph[order][:-1])
    s, t = order[:-1][same], order[1:][same]
    dS, dt = S[t] - S[s], (t - s).astype(np.int64)
    out = {"returns": int(same.sum()), "all_rho": False, "half": False}
    if len(dt) == 0:
        return out
    g = np.gcd(dS, dt)
    num, den = dS // g, dt // g
    out["all_rho"] = bool(((num != num[0]) | (den != den[0])).any())
    out["half"] = bool((2 * dS != dt).any())
    out["rho_first"] = [int(num[0]), int(den[0])]
    return out


def birthday_radius(T: int, p: int, width_offset: int) -> int:
    """Largest r with T^2 >= p * 2^(2r + width_offset); offset 4 for pairs, 2 for returns."""
    return max(r for r in range(RMAX + 1)
               if 2 * math.log2(T) >= math.log2(p) + 2 * r + width_offset)


def scan(W: np.ndarray, Wnext: np.ndarray, K: np.ndarray,
         periods: tuple[int, ...]) -> dict[int, list[dict]]:
    """E1 on the phase-matched pairs (W[t], Wnext[t]) labelled K[t]; E2 on vertex returns."""
    T = len(W)
    S = np.concatenate(([0], np.cumsum(K[:-1])))
    time = np.arange(T)
    phases = {p: (time % p).astype(np.int64) for p in periods}
    rows: dict[int, list[dict]] = {p: [] for p in periods}
    for r in range(RMAX + 1):
        w, wnext = windows(W, r), windows(Wnext, r)
        distinct = int(len(np.unique(w)))
        for p in periods:
            ph = phases[p]
            rep, clashes, first = pair_kill(ph, w, wnext, K)
            rows[p].append({
                "r": r, "distinct": distinct,
                "repeated_pairs": rep, "killing_pairs": clashes,
                "first_killing_pair": first, **return_kill(ph, w, S),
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
    """G2: p = 1 reproduces the committed horizon.json, which predates the clock."""
    ref = json.loads(prior.read_text())["orbit"]
    # Round-trip so a tuple here compares equal to the fixture's JSON list.
    mine = json.loads(json.dumps(rows))
    keys = ("r", "distinct", "repeated_pairs", "killing_pairs", "returns",
            "all_rho", "half", "first_killing_pair")
    return len(ref) == len(mine) and all(
        all(a.get(k) == b.get(k) for k in keys) for a, b in zip(ref, mine))


def witness_gate(W: np.ndarray, K: np.ndarray) -> dict:
    """G4: the period-four witness of r30-qwc-period-four-clock-no-repair is a
    phase-matched kill; the radius-five pair at phases 0 and 3 is not."""
    out = {}
    for name, (p, r, s, t) in (("kill", WITNESS_KILL), ("not_kill", WITNESS_NOT_KILL)):
        w = windows(W, r)
        matched = bool(s % p == t % p and w[s] == w[t] and w[s + 1] == w[t + 1]
                       and K[s] != K[t])
        out[name] = {"p": p, "r": r, "s": s, "t": t, "phases": [s % p, t % p],
                     "successor_phases": [(s + 1) % p, (t + 1) % p],
                     "phase_matched_kill": matched}
    p, r, _, last = WITNESS_KILL
    w = windows(W, r)
    found = [(s, t) for t in range(1, last + 1) for s in range(t % p, t, p)
             if w[s] == w[t] and w[s + 1] == w[t + 1] and K[s] != K[t]]
    out["all_kills_through_t41"] = found
    ph = np.arange(len(W)) % p
    _, _, first = pair_kill(ph[: last + 1], w[: last + 1], w[1: last + 2], K[: last + 1])
    out["search_finds"] = list(first) if first else None
    return (out["kill"]["phase_matched_kill"] and not out["not_kill"]["phase_matched_kill"]
            and WITNESS_KILL[2:] in found and first is not None), out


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

    gates = {"G1_records_sha256": hashlib.sha256(raw).hexdigest() == RECORDS_SHA256}
    gates["G3_identity"] = bool(
        (c[:-1].astype(np.int64) == P[1:] - P[:-1] + K[:-1]).all())
    g4, witness = witness_gate(W, K)
    gates["G4_period_four_witness"] = g4

    orbit = scan(W[:-1], W[1:], K[:-1], PERIODS)
    null = scan(*null_model(K[:-1], args.seed), PERIODS)
    gates["G2_p1_matches_committed_fixture"] = fixture_gate(orbit[1], Path(args.fixture))

    predicted = {p: {"r_pair": birthday_radius(T, p, 4),
                     "r_half": birthday_radius(T, p, 2)} for p in PERIODS}
    orbit_h = {p: horizons(orbit[p]) for p in PERIODS}
    null_h = {p: horizons(null[p]) for p in PERIODS}
    gates["G5_null_within_2_of_birthday"] = all(
        abs(null_h[p]["r_pair"] - predicted[p]["r_pair"]) <= 2
        and abs(null_h[p]["r_half"] - predicted[p]["r_half"]) <= 2
        and abs(null_h[p]["r_one"] - predicted[p]["r_half"]) <= 2
        for p in PERIODS)

    result = {
        "T": T, "periods": list(PERIODS),
        "records_sha256": hashlib.sha256(raw).hexdigest(),
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "gates": gates, "witness": witness, "null_seed": args.seed,
        "predicted_birthday": {str(p): v for p, v in predicted.items()},
        "orbit_horizons": {str(p): v for p, v in orbit_h.items()},
        "null_horizons": {str(p): v for p, v in null_h.items()},
        "orbit": {str(p): v for p, v in orbit.items()},
        "null": {str(p): v for p, v in null.items()},
    }
    text = json.dumps(result, indent=1)
    print(text)
    if args.output:
        Path(args.output).write_text(text + "\n")


if __name__ == "__main__":
    main()
