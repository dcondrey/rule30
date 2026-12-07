"""Window-collision horizon for orbit-only quarter-wave boundary corrections.

Reads orbit_current.c records and runs the gates and searches of
PREREGISTRATION.md. Prints JSON; --output writes it too.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import subprocess
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RECORD = np.dtype([("P", "<i8"), ("K", "<i8"), ("W", "<u8"), ("c", "u1")])
RMAX = 31
GATE_T = 4096
WITNESSES = [(5, 20, 31), (2, 29, 41)]


def windows(W: np.ndarray, r: int) -> np.ndarray:
    return (W >> np.uint64(RMAX - r)) & np.uint64((1 << (2 * r + 1)) - 1)


def pair_kill(a: np.ndarray, b: np.ndarray, k: np.ndarray) -> tuple[int, int, tuple[int, int] | None]:
    """Repeated (a_t, b_t) pairs, and a first repeated pair with unequal k."""
    order = np.lexsort((k, b, a))
    a, b, k = a[order], b[order], k[order]
    same = (a[1:] == a[:-1]) & (b[1:] == b[:-1])
    clash = same & (k[1:] != k[:-1])
    if not clash.any():
        return int(same.sum()), 0, None
    i = int(np.argmax(clash))
    s, t = sorted((int(order[i]), int(order[i + 1])))
    return int(same.sum()), int(clash.sum()), (s, t)


def return_kill(w: np.ndarray, K: np.ndarray) -> dict:
    """lambda = 1: consecutive returns of one window fix rho = dS/dt."""
    S = np.concatenate(([0], np.cumsum(K[:-1])))
    order = np.lexsort((np.arange(len(w)), w))
    ws, ts = w[order], order
    same = ws[1:] == ws[:-1]
    s, t = ts[:-1][same], ts[1:][same]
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


def uniform_distinct(n: int, T: int) -> float:
    return 2.0**n * -math.expm1(T * math.log1p(-(2.0**-n)))


def birthday_radius(T: int) -> int:
    return max(r for r in range(RMAX + 1) if T * T >= 2 ** (2 * r + 2))


def scan(W: np.ndarray, Wnext: np.ndarray, K: np.ndarray) -> list[dict]:
    """E1 on the pairs (W[t], Wnext[t]) labelled K[t]; E2 on returns of W."""
    rows = []
    for r in range(RMAX + 1):
        w = windows(W, r)
        rep, clashes, first = pair_kill(w, windows(Wnext, r), K)
        ret = return_kill(w, K)
        rows.append({
            "r": r, "distinct": int(len(np.unique(w))),
            "uniform_expected": uniform_distinct(2 * r + 1, len(w)),
            "repeated_pairs": rep, "killing_pairs": clashes,
            "first_killing_pair": first, **ret,
        })
    return rows


def horizons(rows: list[dict]) -> dict:
    top = lambda key: max([x["r"] for x in rows if x[key]], default=-1)
    return {"r_pair": top("killing_pairs"), "r_one": top("all_rho"),
            "r_half": top("half")}


def python_rows(T: int) -> tuple[list[int], list[int], list[int], list[int]]:
    """Independent set-based evolution with the literal Rule 30 table."""
    rule = (0, 1, 1, 1, 1, 0, 0, 0)
    row = {0}
    Ps, Ks, Ws, cs = [], [], [], []
    for t in range(T):
        x = lambda j: int(j in row)
        Ps.append(sum(x(j) for j in range(1, t + 1, 4)) - sum(x(j) for j in range(3, t + 1, 4)))
        q = lambda i: 2 * x(i) * (x(i + 1) | x(i + 2)) + x(i + 1) * x(i + 2)
        Ks.append(sum(q(i) - q(i + 2) for i in range(0, t + 1, 4)))
        Ws.append(sum(x(k - RMAX) << k for k in range(2 * RMAX + 1)))
        cs.append(x(0))
        row = {j for j in range(-t - 1, t + 2)
               if rule[4 * x(j - 1) + 2 * x(j) + x(j + 1)]}
    return Ps, Ks, Ws, cs


def center_column(T: int, work: Path) -> np.ndarray:
    src = HERE.parent / "shell-maximum-o-n" / "center_sim.c"
    exe, out = work / "center_sim", work / "center.bin"
    subprocess.run(["cc", "-O3", "-o", str(exe), str(src)], check=True)
    subprocess.run([str(exe), str(T), str(out)], check=True)
    return np.unpackbits(np.fromfile(out, dtype=np.uint8))[:T]


def null_model(K: np.ndarray, seed: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Independent uniform rows of radius 32, each paired with its own Rule 30
    image, so (W, Wnext) has the orbit's one-step dependence and no time
    structure. Currents are the orbit's, permuted."""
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


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", default=str(HERE / "orbit.bin"))
    ap.add_argument("--output")
    ap.add_argument("--seed", type=int, default=20260919)
    args = ap.parse_args()

    raw = Path(args.records).read_bytes()
    rec = np.frombuffer(raw, dtype=RECORD)
    T = len(rec)
    P, K, W, c = (rec[f].copy() for f in ("P", "K", "W", "c"))
    gates = {}

    work = HERE / "_work"
    work.mkdir(exist_ok=True)
    col = center_column(T - T % 8, work)
    gates["G1_centre_column"] = bool((col == c[: len(col)]).all())

    gates["G2_identity"] = bool((c[:-1].astype(np.int64) == P[1:] - P[:-1] + K[:-1]).all())

    Pp, Kp, Wp, cp = python_rows(GATE_T)
    gates["G3_python_rows"] = bool(
        (P[:GATE_T] == Pp).all() and (K[:GATE_T] == Kp).all()
        and (W[:GATE_T] == np.array(Wp, dtype=np.uint64)).all()
        and (c[:GATE_T] == cp).all())
    witness_ok = True
    for r, s, t in WITNESSES:
        w = windows(W, r)
        witness_ok &= bool(w[s] == w[t] and w[s + 1] == w[t + 1] and K[s] != K[t])
        _, _, first = pair_kill(w[: t + 1], w[1: t + 2], K[: t + 1])
        witness_ok &= first is not None
    gates["G3_witnesses"] = witness_ok

    orbit = scan(W[:-1], W[1:], K[:-1])
    null = scan(*null_model(K[:-1], args.seed))
    rb = birthday_radius(T)
    gates["G4_null_within_2_of_birthday"] = all(
        abs(v - rb) <= 2 for v in horizons(null).values())

    result = {
        "T": T, "records_sha256": hashlib.sha256(raw).hexdigest(),
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "gates": gates, "r_birthday": rb,
        "orbit_horizons": horizons(orbit), "null_horizons": horizons(null),
        "orbit": orbit, "null": null, "null_seed": args.seed,
    }
    text = json.dumps(result, indent=1)
    print(text)
    if args.output:
        Path(args.output).write_text(text + "\n")


if __name__ == "__main__":
    main()
