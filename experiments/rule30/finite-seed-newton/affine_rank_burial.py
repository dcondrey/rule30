"""Certify the three-edge affine obstruction in one finite history."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from g_root_width import measure
from relay_debt import debt_orbit
from verify import numbered_rows
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent


def verify(saved: dict | None = None) -> dict:
    seed = 1942037642
    orbit = debt_orbit(seed, 3)
    independent = []
    for time, row in enumerate(numbered_rows(assemble(2, seed), 12, DRIVE)):
        if time % 4 == 0:
            layers, core = normalize(sum(bit << j for j, bit in enumerate(row)))
            independent.append((layers - 2, core))
    assert independent == list(orbit)
    assert seed & 3 == 2 and seed & 127 != 2
    assert all(d >= 0 and core & 16383 not in cap_states() for d, core in orbit)
    points = []
    units = 0
    for k, (debt, core) in enumerate(orbit):
        if k:
            units += debt - orbit[k - 1][0] == 1
        points.append({"index": k, "debt": debt, "units": units, **measure(core)})
    assert [point["age"] for point in points] == [3, 0, 1, 2]
    assert all(point["units"] == 0 for point in points)
    vectors = []
    for p, q in zip(points, points[1:]):
        vectors.append([q["eta"] - p["eta"], p["age"] - q["age"],
                        q["debt"] - p["debt"], p["units"] - q["units"]])
    assert vectors == [[-10, 3, 2, 0], [11, -1, -1, 0], [4, -1, 0, 0]]
    multipliers = [1, 2, 1]
    combined = [sum(multiplier * vector[j] for multiplier, vector in zip(multipliers, vectors))
                for j in range(4)]
    assert combined == [16, 0, 0, 0]
    report = {"substance": "certified finite computation", "seed": seed,
              "states": points, "vectors_A_K_C_M": vectors,
              "nonnegative_multipliers": multipliers, "combined_vector": combined,
              "strict_double_combined_upper_bound": -1,
              "unit_only_combined_upper_bound": 0}
    if saved is not None:
        assert report == saved
    return report


if __name__ == "__main__":
    report = verify()
    (HERE / "affine-rank-burial-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))
