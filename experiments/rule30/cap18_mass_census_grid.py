"""Survivor mass of index 15 at layers 19 and 20, over a nested grid of census boxes.

Pre-registered in PREREGISTRATION-cap18-mass-census-depth20.md. Layers 17 and 18 carry z-pair entries,
so the survivor-mass lemma forces mu_17 = mu_16/2 and mu_18 = mu_17/2, both already confirmed out of
sample by cap18_mass_census.py. Layer 19 is the first layer the lemma leaves open, and the kept
fraction there is the quantity that decides between uniform mortality and unbounded lifetimes.

Reuses `words` from cap18_mass_census.py and `sweep` from cap18_lifetime_census.py, both unmodified.
One sweep per a to the largest b range gives every smaller b range, since each sweep member below the
sweep count is exact; separate accumulators per a range give every a range. A box measures mu_n exactly
when its a range covers the first-star period P_n and every survivor-carrying orbit at depth n divides
its b range; P_19 = 2^14 and P_20 = 2^15, so a < 2^14 covers depth 19 and only a < 2^15 covers 20.

    uv run --offline --no-project --with numpy python cap18_mass_census_grid.py --workers 6
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
import hashlib
import json
import time
from pathlib import Path

import numpy as np

import cap18_lifetime_census as census
from cap18_mass_census import words

HERE = Path(__file__).resolve().parent
HALVING = ("z_pair", "fibre")
BAND = (Fraction(44, 100), Fraction(54, 100))
HALF_SAMPLE_TOLERANCE = Fraction(1, 100)
BAND_DEPTHS = (19, 20)
RECORD_FLOOR = 35

_B_EXPS: tuple[int, ...] = ()


def _init(b_exps):
    global _B_EXPS
    _B_EXPS = b_exps


def row(a):
    """One a: lifetimes over b < 2^max(b_exps), reduced to a histogram and a record per b range."""
    prefix, body1, seam, body2, suffix = words()
    life, censored = census.sweep(prefix+body1*a+seam, body2, suffix, 1 << max(_B_EXPS))
    out = {}
    for e in _B_EXPS:
        part = life[:1 << e]
        best = int(part.max())
        out[e] = (np.bincount(part, minlength=census.STEP_CAP+1).astype(np.int64), best, int(np.argmax(part == best)))
    return a, out, int(censored.size)


def committed_mass(mass_path, old_census_path):
    """mu_1..16 from the lift, extended by the layers the schedule forces to halve, checked against the
    committed out-of-sample census."""
    mass = json.loads(mass_path.read_text())
    mu = {int(n): Fraction(v) for n, v in mass["mass_by_depth"].items()}
    schedule = {int(d): s for d, s in mass["first_star_schedule"].items()}
    n = max(mu)
    while schedule[n+1]["type"] in HALVING:
        n += 1
        mu[n] = mu[n-1]/2
    confirmed = json.loads(old_census_path.read_text())["predictions"]
    for depth, record in confirmed.items():
        assert record["verdict"] == "Y" and mu[int(depth)] == Fraction(record["predicted"]), \
            f"the forced extension disagrees with the confirmed census at depth {depth}"
    return mu, schedule, n


def box_fractions(hist, total):
    tail = np.cumsum(hist[::-1])[::-1]
    return {n: Fraction(int(tail[n]), total) for n in range(1, len(tail)) if tail[n]}


def covering(a_exps, schedule, depth):
    """The a ranges whose period coverage makes a box exact at this depth."""
    return [i for i in a_exps if 1 << i >= schedule[depth]["period"]]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--a-exps", default="13,14,15")
    parser.add_argument("--b-exps", default="19,20,21")
    parser.add_argument("--band-depths", default=",".join(str(d) for d in BAND_DEPTHS))
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--mass", type=Path, default=HERE/"cap18-survivor-mass.json")
    parser.add_argument("--census", type=Path, default=HERE/"cap18-mass-census.json")
    parser.add_argument("--output", type=Path, default=HERE/"cap18-mass-census-20.json")
    args = parser.parse_args()
    a_exps = tuple(sorted(int(x) for x in args.a_exps.split(",")))
    b_exps = tuple(sorted(int(x) for x in args.b_exps.split(",")))
    band_depths = tuple(sorted(int(x) for x in args.band_depths.split(",")))
    started = time.monotonic()
    mu, schedule, exact_through = committed_mass(args.mass, args.census)
    assert exact_through >= min(band_depths)-1, "the forced extension stops before the first open layer"
    for depth in band_depths:
        assert schedule[depth]["type"] not in HALVING, f"layer {depth} is forced to halve, so it is not open"
        assert covering(a_exps, schedule, depth), f"no a range covers P_{depth}"

    hist = {(i, e): np.zeros(census.STEP_CAP+1, np.int64) for i in a_exps for e in b_exps}
    record = {(i, e): (-1, None) for i in a_exps for e in b_exps}
    censored = 0
    with ProcessPoolExecutor(args.workers, initializer=_init, initargs=(b_exps,)) as pool:
        for a, out, cens in pool.map(row, range(1 << max(a_exps)), chunksize=16):
            censored += cens
            for e, (h, best, b) in out.items():
                for i in a_exps:
                    if a < 1 << i:
                        hist[(i, e)] += h
                        if best > record[(i, e)][0]:
                            record[(i, e)] = (best, [a, b])
    assert censored == 0, "a member reached the step cap"

    fractions = {}
    for (i, e), h in hist.items():
        total = 1 << (i+e)
        assert int(h.sum()) == total, f"box a<2^{i} b<2^{e} lost members"
        fractions[(i, e)] = box_fractions(h, total)
    for n in range(1, exact_through+1):
        for key, f in fractions.items():
            assert f[n] == mu[n], f"validation: box a<2^{key[0]} b<2^{key[1]} disagrees with mu_{n}"

    verdicts, measured = {}, dict(mu)
    for depth in band_depths:
        boxes = [(i, e) for i in covering(a_exps, schedule, depth) for e in b_exps]
        values = {fractions[k].get(depth, Fraction(0)) for k in boxes}
        previous = measured.get(depth-1)
        if len(values) > 1 or previous is None:
            verdicts[str(depth)] = {"verdict": "I",
                                    "reason": "the covering boxes disagree" if previous is not None
                                              else f"depth {depth-1} has no exact mass to divide by",
                                    "by_box": {f"a<2^{i},b<2^{e}": str(fractions[(i, e)].get(depth, 0)) for i, e in boxes}}
            continue
        value = values.pop()
        measured[depth] = value
        kept = value/previous if previous else Fraction(0)
        verdicts[str(depth)] = {
            "verdict": "Y" if BAND[0] <= kept <= BAND[1] else "K",
            "mu": str(value), "mu_times_2^n": float(value*2**depth), "kept_fraction": float(kept),
            "kept_fraction_exact": str(kept), "band": [str(BAND[0]), str(BAND[1])],
            "covering_boxes": [f"a<2^{i},b<2^{e}" for i, e in boxes],
            "uniform_mortality_at_this_layer": value == 0,
        }

    half_sample = {}
    if 19 in measured and 19 not in mu:
        exact = measured[19]/measured[18]
        old = json.loads(args.census.read_text())["exploratory_fraction"]
        for name, table in old.items():
            estimate = Fraction(table["19"])/Fraction(table["18"])
            half_sample[name] = {"estimate": float(estimate), "exact": float(exact),
                                 "difference": float(abs(estimate-exact)),
                                 "verdict": "Y" if abs(estimate-exact) <= HALF_SAMPLE_TOLERANCE else "K"}

    largest = (max(a_exps), max(b_exps))
    result = {
        "schema": "rule30.cap18-mass-census-grid.v1",
        "preregistration": "PREREGISTRATION-cap18-mass-census-depth20.md",
        "boxes": {f"a<2^{i},b<2^{e}": [1 << i, 1 << e] for i in a_exps for e in b_exps},
        "validation": {
            "censored": censored,
            "mu_1_to_%d_equal_committed_in_every_box" % exact_through: True,
            "forced_extension_matches_confirmed_census": [17, 18],
        },
        "predictions": {
            "P1_P2_kept_fraction_band": verdicts,
            "P3_half_sample_predicts_k19": half_sample,
            "P4_record": {"floor": RECORD_FLOOR, "max_ell": record[largest][0],
                          "least_pair": record[largest][1], "box": f"a<2^{largest[0]},b<2^{largest[1]}",
                          "verdict": "Y" if record[largest][0] >= RECORD_FLOOR else "K"},
        },
        "exploratory_fraction_times_2^n": {
            f"a<2^{i},b<2^{e}": {str(n): float(f*2**n) for n, f in sorted(fractions[(i, e)].items()) if n > exact_through}
            for i in a_exps for e in b_exps},
        "exploratory_fraction": {f"a<2^{i},b<2^{e}": {str(n): str(f) for n, f in sorted(fractions[(i, e)].items())}
                                 for i in a_exps for e in b_exps},
        "exploratory_dyadic_maxima": {f"a<2^{i},b<2^{e}": {"max_ell": record[(i, e)][0], "least_pair": record[(i, e)][1]}
                                      for i in a_exps for e in b_exps},
        "histograms": {f"a<2^{i},b<2^{e}": {str(n): int(c) for n, c in enumerate(hist[(i, e)]) if c}
                       for i in a_exps for e in b_exps},
        "source_sha256": {p: hashlib.sha256((HERE/p).read_bytes()).hexdigest()
                          for p in ("cap18_mass_census_grid.py", "cap18_mass_census.py", "cap18_lifetime_census.py",
                                    "panel/cert33.py")},
        "inputs_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (args.mass, args.census)},
        "seconds": time.monotonic()-started,
        "scope": f"Index 15, a < 2^{max(a_exps)}, b < 2^{max(b_exps)}. Exact at depth n only in the boxes whose a "
                 "range covers P_n and whose b range covers every survivor-carrying orbit; beyond depth 20 no box "
                 "here covers P_n, so those fractions are not the mass. The census carries no column classes, so "
                 "it does not measure the mass on z or rotation cycles.",
    }
    args.output.write_text(json.dumps(result, indent=1)+"\n")
    print(json.dumps({"predictions": result["predictions"], "seconds": result["seconds"]}, indent=1))


if __name__ == "__main__":
    main()
