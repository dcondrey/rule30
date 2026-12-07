"""Deduce the original 2^D bound at depth ten from saved exact certificates.

No transfer arrays, BDDs, or original frontiers are recomputed. Small r uses
the depth-ten mean-forcing minima and the coding lemma. All r>=22 use the
previous six-symbol maximum-principle tail bound and prefix containment.
"""
from fractions import Fraction
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def checked_source(name):
    data = json.loads((HERE/name).read_text())
    assert data["complete"]
    hashes = data.get("source_sha256", data.get("contract", {}).get("source_sha256", {}))
    assert hashes
    for source, digest in hashes.items():
        path = HERE/source
        if source == "cert33.py" and not path.exists():
            path = HERE/"panel/cert33.py"
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, source
    return data


def main():
    ten = checked_source("average-forced-depth10.json")
    old = checked_source("cumulative-history-transfer.json")
    assert ten["summary"]["depth"] == 10
    assert ten["summary"]["status"] == "all_original_lengths_certified"
    six = next(row for row in old["by_tape_length"] if row["tape_length"] == 6)
    cutoff = six["tail_cutoff"]
    assert cutoff == 22 and six["tail_four_power_bound_for_all_larger_lengths"]
    ceiling = Fraction(six["normalized_column_ceiling"])
    assert ceiling*4**5 <= 1
    assert ceiling*2**9 <= 1
    rows = {row["r"]: row for row in ten["records"] if row["kind"] == "length"}
    minima = []
    for r in range(1, cutoff):
        row = rows[r]
        worst = row["worst"]
        if worst is not None:
            ratio = Fraction(worst["mean_per_repeat"])
            assert ratio == Fraction(worst["Q"], worst["G"]*worst["D"])
            assert ratio >= 1
            minima.append(ratio)
        # worst=None means no nonempty class with D>0. D=0 only needs G<=2^m.
    names = ("average-forced-depth10.json", "cumulative-history-transfer.json")
    result = {
        "schema": "rule30.depth10-original-count-bound.v1", "complete": True,
        "theorem": "|C_r(alpha)|*2^D(alpha)<=2^(2r-1) for all r and |alpha|<=10",
        "new_temporal_depth": 10, "earlier_depths": "previous through-nine theorem",
        "finite_original_lengths": [1, cutoff-1],
        "finite_tape_length_pairs_reused": (cutoff-1)*2**10,
        "minimum_saved_mean_per_repeat_in_finite_range": str(min(minima)),
        "all_larger_original_lengths_start_at": cutoff,
        "tail_prefix_length": 6, "tail_probability_ceiling": str(ceiling),
        "tail_weighted_ceiling": str(ceiling*2**9),
        "new_frontier_enumerations": 0, "new_transfer_calculations": 0,
        "input_sha256": {name: hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in names},
        "source_sha256": {Path(__file__).name: hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},
        "scope": {"unrestricted_counting_bound_proved": False,
                  "mortality_proved": False, "period_two_excluded": False}}
    (HERE/"average-forced-depth10-original-bound.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
