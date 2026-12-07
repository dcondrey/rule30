"""Run clocked.py's registered protocol, unchanged, over every period 1..PMAX.

Imports clocked.py and reuses its scan, null model and gates; only the period
tuple differs. See SCOPE.md. Writes the same JSON layout as clocked.json.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

import clocked as c

HERE = Path(__file__).resolve().parent


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pmax", type=int, default=32)
    ap.add_argument("--records", default=str(c.PRIOR / "orbit.bin"))
    ap.add_argument("--fixture", default=str(c.PRIOR / "horizon.json"))
    ap.add_argument("--output", required=True)
    args = ap.parse_args()
    periods = tuple(range(1, args.pmax + 1))

    raw = Path(args.records).read_bytes()
    rec = np.frombuffer(raw, dtype=c.RECORD)
    T = len(rec)
    P, K, W, cc = (rec[f].copy() for f in ("P", "K", "W", "c"))

    gates = {"G1_records_sha256": hashlib.sha256(raw).hexdigest() == c.RECORDS_SHA256}
    gates["G3_identity"] = bool(
        (cc[:-1].astype(np.int64) == P[1:] - P[:-1] + K[:-1]).all())
    g4, witness = c.witness_gate(W, K)
    gates["G4_period_four_witness"] = g4

    orbit, null = {}, {}
    nullW, nullWn, nullK = c.null_model(K[:-1], c.NULL_SEED)
    for p in periods:  # one period at a time so progress is logged
        orbit[p] = c.scan(W[:-1], W[1:], K[:-1], (p,))[p]
        null[p] = c.scan(nullW, nullWn, nullK, (p,))[p]
        print(f"p={p} done", flush=True)
    gates["G2_p1_matches_committed_fixture"] = c.fixture_gate(orbit[1], Path(args.fixture))

    predicted = {p: {"r_pair": c.birthday_radius(T, p, 4),
                     "r_half": c.birthday_radius(T, p, 2)} for p in periods}
    orbit_h = {p: c.horizons(orbit[p]) for p in periods}
    null_h = {p: c.horizons(null[p]) for p in periods}
    within = {p: (abs(null_h[p]["r_pair"] - predicted[p]["r_pair"]) <= 2
                  and abs(null_h[p]["r_half"] - predicted[p]["r_half"]) <= 2
                  and abs(null_h[p]["r_one"] - predicted[p]["r_half"]) <= 2)
              for p in periods}
    gates["G5_null_within_2_of_birthday"] = all(within.values())

    result = {
        "T": T, "periods": list(periods),
        "preregistered_periods": list(c.PERIODS),
        "records_sha256": hashlib.sha256(raw).hexdigest(),
        "clocked_py_sha256": hashlib.sha256((HERE / "clocked.py").read_bytes()).hexdigest(),
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "gates": gates, "G5_per_period": {str(p): v for p, v in within.items()},
        "witness": witness, "null_seed": c.NULL_SEED,
        "predicted_birthday": {str(p): v for p, v in predicted.items()},
        "orbit_horizons": {str(p): v for p, v in orbit_h.items()},
        "null_horizons": {str(p): v for p, v in null_h.items()},
        "orbit": {str(p): v for p, v in orbit.items()},
        "null": {str(p): v for p, v in null.items()},
    }
    Path(args.output).write_text(json.dumps(result, indent=1) + "\n")


if __name__ == "__main__":
    main()
