"""Harvest the Berlekamp-Massey battery at the deepest checkpoint every stream reached.

`billion_bm_profile.c` flushes a row at every power of two, so a run still in
flight toward its registered terminal depth is readable at any completed
checkpoint. This collects the rows, picks the deepest depth present in EVERY
stream, and scores the registered requirements at that depth.

Registered in PREREGISTRATION-billion-scale-battery.md §3 Test B, as amended by
DEVIATIONS D1 (each test carries its own verdict, so a Test B short of its
registered 2^26 is reported at the depth reached rather than dragging Tests A
and C to INCONCLUSIVE) and D2 (the boundary control's period is tied to the
depth, `n = 2k + 10`, so the harvest depth must match a boundary stream built
for it -- `bm_boundary_2p24` at 2^24, `bm_boundary_2p25` at 2^25).

Requirements scored:
  lfsr32       L(n) must equal exactly 32.
  boundary     L(n) must fall at least 3 below the MINIMUM L(n) over the i.i.d.
               null seeds at the same n.
Ledger: L, J, Hbar at the terminal depth only. Sdef is reported, not tested
(§1: D(n) = 1/4 - Sdef(n)/n identically for even n, so it is an integer
indicator rescaled by 1/n rather than a statistic with a spread).

    uv run python billion_bm_harvest.py <bm_out_dir> <outdir>
"""

from __future__ import annotations

import json
import pathlib
import re
import statistics
import sys

ROW = re.compile(r'\{"n":.*?\}')
NULLS = [f"bm_iid_{k:02d}" for k in range(5)]
BOUNDARY_FOR = {1 << 24: "bm_boundary_2p24", 1 << 25: "bm_boundary_2p25",
                1 << 26: "bm_boundary"}


def rows(path: pathlib.Path) -> dict[int, dict]:
    if not path.is_file():
        return {}
    return {r["n"]: r for r in (json.loads(m) for m in ROW.findall(path.read_text()))}


def main() -> None:
    src, outdir = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    outdir.mkdir(parents=True, exist_ok=True)
    have = {p.stem: rows(p) for p in src.glob("*.json")}

    core = ["rule30", *NULLS]
    depths = set.intersection(*(set(have.get(s, {})) for s in core)) if all(
        have.get(s) for s in core) else set()
    # Deepest depth that ALSO has a boundary stream built for exactly that depth.
    usable = sorted(d for d in depths
                    if d in BOUNDARY_FOR and d in have.get(BOUNDARY_FOR[d], {}))
    if not usable:
        raise SystemExit(f"no depth has both all core streams and its own boundary "
                         f"control; core depths {sorted(depths)[-3:]}")
    n = usable[-1]
    bname = BOUNDARY_FOR[n]

    at = {s: have[s][n] for s in core}
    at[bname] = have[bname][n]
    null_L = [at[s]["L"] for s in NULLS]
    null_J = [at[s]["J"] for s in NULLS]
    null_H = [at[s]["Hbar"] for s in NULLS]
    r30, bnd = at["rule30"], at[bname]

    lf = have.get("lfsr32", {})
    lf_depth = max(lf) if lf else 0
    lf_L = lf[lf_depth]["L"] if lf else None

    def band(x, vals):
        m = len(vals)
        return {"value": x, "null_min": min(vals), "null_max": max(vals),
                "inside_null_band": bool(min(vals) <= x <= max(vals)),
                # The non-parametric p is the one to quote. A standard deviation
                # estimated from 5 samples is itself noisy, so z_vs_5_seed is
                # reported for reference and is NOT the operative statistic.
                "nonparametric_p_below_min": 1.0 / (m + 1),
                "nonparametric_p_outside_band": 2.0 / (m + 1),
                "z_vs_5_seed": ((x - statistics.mean(vals)) / statistics.stdev(vals))
                if statistics.stdev(vals) else None}

    out = {
        "schema": "rule30.billion-bm-harvest.v1",
        "preregistration": "PREREGISTRATION-billion-scale-battery.md (§3 Test B; D1, D2)",
        "harvest_depth_n": n,
        "a18_baseline_depth": 1 << 18,
        "extension_factor": n // (1 << 18),
        "registered_terminal_depth": 1 << 26,
        "reached_registered_depth": n == (1 << 26),
        "null_seeds": len(NULLS),
        "controls": {
            "lfsr32": {"depth": lf_depth, "L": lf_L, "requirement": "L == 32",
                       "fires": lf_L == 32},
            "boundary": {
                "stream": bname, "L": bnd["L"], "period_k": n // 2 - 5,
                "gcd_correction": (n // 2 - 5) - bnd["L"],
                "null_min_L": min(null_L), "deficit_below_null_min": min(null_L) - bnd["L"],
                "requirement": "L at least 3 below min null L",
                "fires": (min(null_L) - bnd["L"]) >= 3},
        },
        "ledger_3_hypotheses_at_terminal_depth": {
            "L": band(r30["L"], null_L),
            "J": band(r30["J"], null_J),
            "Hbar": band(r30["Hbar"], null_H),
        },
        "reported_not_tested": {
            "Sdef": {"rule30": r30["Sdef"], "nulls": [at[s]["Sdef"] for s in NULLS],
                     "note": "D(n) = 1/4 - Sdef(n)/n identically for even n"},
        },
        "rows_at_depth": {k: v for k, v in at.items()},
    }
    (outdir / "bm_harvest.json").write_text(json.dumps(out, indent=2) + "\n")

    c = out["controls"]
    print(f"depth n = {n} ({n // (1 << 18)}x the a18 baseline of 2^18); "
          f"registered terminal 2^26 reached: {out['reached_registered_depth']}")
    print(f"  lfsr32   L={c['lfsr32']['L']} fires={c['lfsr32']['fires']}")
    print(f"  boundary L={c['boundary']['L']} is {c['boundary']['deficit_below_null_min']} "
          f"below min null, fires={c['boundary']['fires']}")
    for k, v in out["ledger_3_hypotheses_at_terminal_depth"].items():
        print(f"  {k:5s} {v['value']} null [{v['null_min']}, {v['null_max']}] "
              f"inside={v['inside_null_band']} z5={v['z_vs_5_seed']:+.2f}")


if __name__ == "__main__":
    main()
