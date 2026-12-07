"""Focused checks of OEIS definitions, encodings, and quotient-cycle semantics."""

from __future__ import annotations

import ast
from collections import Counter
from itertools import groupby
import hashlib
import json
from math import gcd
from pathlib import Path

HERE = Path(__file__).resolve().parent


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def terms(identifier: str) -> list[int]:
    values = []
    for line in (HERE / "sources" / f"{identifier}.seq").read_text().splitlines():
        if line[:2] in ("%S", "%T", "%U"):
            values.extend(int(x) for x in line.split(" ", 2)[2].split(",") if x)
    return values


def scalar_step(cells: set[int]) -> set[int]:
    return {
        i for i in range(min(cells) - 1, max(cells) + 2)
        if (30 >> (4 * (i - 1 in cells) + 2 * (i in cells) + (i + 1 in cells))) & 1
    }


def runs(word: str) -> list[tuple[str, int]]:
    return [(bit, len(list(group))) for bit, group in groupby(word)]


def seed_checks() -> dict:
    cells, packed = {0}, 1
    rows, columns, weights, run_counts, maximum_zeros = [], [], [], [], []
    flat_rows, flat_runs, exact_hits, max_hits = [], [], [1], [1]
    for t in range(513):
        word = "".join(str(int(i in cells)) for i in range(-t, t + 1))
        require(int(word, 2) == packed, f"Scalar/packed row differs at t={t}")
        row_runs = runs(word)
        zero_lengths = {length for bit, length in row_runs if bit == "0"}
        maximum = max(zero_lengths, default=0)
        rows.append(packed)
        columns.append({i: int(i in cells) for i in (-1, 0, 1, 2)})
        weights.append(word.count("1"))
        run_counts.append(len(row_runs))
        maximum_zeros.append(maximum)
        flat_rows.extend(map(int, word))
        flat_runs.extend(length for _, length in row_runs)
        if len(exact_hits) in zero_lengths and t + 1 > exact_hits[-1]:
            exact_hits.append(t + 1)
        if maximum == len(max_hits) and t + 1 > max_hits[-1]:
            max_hits.append(t + 1)
        cells = scalar_step(cells)
        packed ^= (packed << 1) | (packed << 2)
    center = [row[0] for row in columns]
    derived = {
        "A051023": center,
        "A110240": rows,
        "A070950": flat_rows,
        "A070952": weights,
        "A070951": [2 * t + 1 - weight for t, weight in enumerate(weights)],
        "A226481": flat_runs,
        "A226482": run_counts,
        "A100053": maximum_zeros,
        "A327974": [a ^ b for a, b in zip(center[1:], center)],
        "A327982": [sum(center[:t + 1]) for t in range(len(center))],
        "A327983": [length for _, length in runs("".join(map(str, center)))][:-1],
        "A327984": [t for t, value in enumerate(center) if value],
        "A327985": [t for t, value in enumerate(center) if not value],
        "A328100": [row[2] for row in columns[2:]],
        "A328101": [row[1] for row in columns[1:]],
        "A328102": [row[-1] for row in columns[1:]],
    }
    matched = {}
    for identifier, actual in derived.items():
        expected = terms(identifier)
        require(actual[:len(expected)] == expected, f"Listed terms differ: {identifier}")
        matched[identifier] = len(expected)
    expected = terms("A319606")
    require(exact_hits == expected[:len(exact_hits)], "Exact-run record differs")
    require(max_hits[2] != exact_hits[2] == 5, "Expected exact-run/max-run distinction")
    require(2 in {length for bit, length in runs(bin(rows[4])[2:]) if bit == "0"}
            and maximum_zeros[4] == 3, "Generation-five witness differs")
    for t in range(2, 512):
        require(center[t] == (columns[t][1] | columns[t][2]) ^ columns[t + 1][1],
                f"Sideways evaluation differs at t={t}")
    walk = maximum = 0
    hitting = []
    for k, bit in enumerate(center, 1):
        walk += 2 * bit - 1
        if abs(walk) > maximum:
            maximum = abs(walk)
            hitting.append(k)
    require(hitting == terms("A400323")[:len(hitting)], "Published walk records differ")
    step_terms = terms("A269160")
    require([n ^ ((2 * n) | (4 * n)) for n in range(len(step_terms))] == step_terms,
            "Rule-30 integer map differs")
    return {
        "independent_scalar_seed_through_time": 512,
        "listed_prefix_terms_matched": matched,
        "A269160_terms_matched": len(step_terms),
        "A319606_exact_run_prefix": exact_hits,
        "A319606_maximum_only_prefix": max_hits,
        "A319606_first_disagreement_index": 2,
        "A400323_hitting_prefix": hitting,
        "sideways_checks": 510,
    }


def rotate(row: int, n: int, shift: int = 1) -> int:
    shift %= n
    return ((row << shift) | (row >> (n - shift))) & ((1 << n) - 1)


def ring_step(row: int, n: int) -> int:
    return rotate(row, n) ^ (row | rotate(row, n, n - 1))


def cycles(mapping: dict[int, int]) -> list[list[int]]:
    visited = set()
    found = []
    for start in mapping:
        if start in visited:
            continue
        path, position = [], {}
        current = start
        while current not in visited and current not in position:
            position[current] = len(path)
            path.append(current)
            current = mapping[current]
        if current in position:
            found.append(path[position[current]:])
        visited.update(path)
    return found


def ring_checks() -> dict:
    counts = []
    for n in range(1, 9):
        canonical = lambda row: min(rotate(row, n, s) for s in range(n))
        mapping = {row: ring_step(row, n) for row in range(1 << n)}
        labeled = cycles(mapping)
        quotient = cycles({canonical(row): canonical(image) for row, image in mapping.items()})
        require(len(quotient) == terms("A399055")[n - 1], f"Quotient loops differ at width {n}")
        require(max(map(len, labeled)) == terms("A334497")[n - 1], "Maximum ring period differs")
        path, row = {}, 1
        while row not in path:
            path[row] = len(path)
            row = mapping[row]
        single_period = len(path) - path[row]
        require(single_period == terms("A334496")[n - 1], "Single-seed ring period differs")
        lifted = Counter()
        for loop in quotient:
            q, row = len(loop), loop[0]
            d = next(s for s in range(1, n + 1) if rotate(row, n, s) == row)
            image = row
            for _ in range(q):
                image = mapping[image]
            shift = next(s for s in range(d) if rotate(row, n, s) == image)
            multiplicity = gcd(d, shift)
            lifted[q * d // multiplicity] += multiplicity
        require(lifted == Counter(map(len, labeled)), "Quotient lift formula differs")
        counts.append({
            "width": n, "rotation_quotient_loops": len(quotient),
            "labeled_cycle_lengths_and_multiplicity": dict(sorted(lifted.items())),
            "single_seed_full_state_period": single_period,
        })
    lines = (HERE / "sources/A399055.seq").read_text().splitlines()
    code = "\n".join(line.split(" ", 2)[2] for line in lines if line.startswith("%o "))
    tree = ast.parse(code.removeprefix("(Python)\n"))
    require(all(isinstance(node, ast.FunctionDef) for node in tree.body), "Unexpected OEIS code")
    namespace = {}
    exec(compile(tree, "A399055.seq", "exec"), namespace)
    require([namespace["a"](n) for n in range(1, 9)] == [x["rotation_quotient_loops"] for x in counts],
            "Posted quotient program differs from independent graph")
    return {"complete_state_widths": [1, 8], "results": counts}


def main() -> None:
    manifest = json.loads((HERE / "sources.json").read_text())
    snapshots = manifest["sources"] + manifest["additional_sources"]
    for source in snapshots:
        name = source.get("file", source.get("id", "") + ".seq")
        data = (HERE / "sources" / name).read_bytes()
        require(hashlib.sha256(data).hexdigest() == source["sha256"],
                f"Source snapshot hash differs: {name}")
        require(len(data) == source["bytes"], f"Source snapshot size differs: {name}")
    checks = {"status": "PASS", "seed": seed_checks(), "rings": ring_checks()}
    checks["source_snapshots_match_manifest"] = len(snapshots)
    checks["scope"] = "Small definition and encoding checks; no asymptotic theorem or long search."
    files = sorted((HERE / "sources").glob("*.seq")) + [Path(__file__).resolve()]
    checks["sha256"] = {
        str(path.relative_to(HERE)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in files
    }
    (HERE / "verification.json").write_text(json.dumps(checks, indent=2) + "\n")
    print(json.dumps({
        "status": checks["status"],
        "source_entries_checked": len(checks["seed"]["listed_prefix_terms_matched"]),
        "scalar_horizon": 512, "ring_widths": [1, 8],
        "width8_labeled_cycles": checks["rings"]["results"][-1],
        "A319606_definition_disagreement_at_n": 2,
    }))


if __name__ == "__main__":
    main()
