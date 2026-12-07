"""Certify A327972's all-time edge formula using an exact closed cycle."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CYCLE = [(19, 21), (59, 43), (19, 17), (59, 55),
         (19, 5), (59, 27), (19, 1), (59, 7)]
DEPTH_BY_RESIDUE = [1, 2, 1, 4, 1, 2, 1, 5]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def prefix_step(p: int, rule: int) -> int:
    if rule == 30:
        return ((p << 2) ^ ((p << 1) | p)) & 63
    require(rule == 150, "Unexpected prefix rule")
    return ((p << 2) ^ (p << 1) ^ p) & 63


def truth_step(cells: set[int], rule: int) -> set[int]:
    return {
        i for i in range(min(cells) - 1, max(cells) + 2)
        if (rule >> (4 * (i - 1 in cells) + 2 * (i in cells) + (i + 1 in cells))) & 1
    }


def terms(identifier: str) -> list[int]:
    result = []
    for line in (HERE / "sources" / f"{identifier}.seq").read_text().splitlines():
        if line[:2] in ("%S", "%T", "%U"):
            result.extend(int(x) for x in line.split(" ", 2)[2].split(",") if x)
    return result


def main() -> None:
    sources = json.loads((HERE / "xor-sources.json").read_text())
    for source in sources:
        data = (HERE / "sources" / (source["id"] + ".seq")).read_bytes()
        require(hashlib.sha256(data).hexdigest() == source["sha256"], "Snapshot changed")
    local_checks = 0
    for rule in (30, 150):
        for p in range(64):
            bit = lambda j: (p >> j) & 1 if j >= 0 else 0
            numbered = sum(
                ((rule >> (4 * bit(j - 2) + 2 * bit(j - 1) + bit(j))) & 1) << j
                for j in range(6)
            )
            require(prefix_step(p, rule) == numbered, "Prefix map/truth table differs")
            local_checks += 1
    advance = lambda pair: (prefix_step(pair[0], 30), prefix_step(pair[1], 150))
    require(advance((1, 1)) == (7, 7), "Initial transition differs")
    require(advance((7, 7)) == CYCLE[0], "Cycle entry differs")
    require(len(set(CYCLE)) == 8, "Cycle is not eight distinct states")
    for i, pair in enumerate(CYCLE):
        require(advance(pair) == CYCLE[(i + 1) % 8], "Certificate does not close")
        difference = pair[0] ^ pair[1]
        require(difference != 0, "Missing discrepancy")
        depth = (difference & -difference).bit_length() - 1
        require(depth == DEPTH_BY_RESIDUE[(i + 2) % 8], "Residue indexing differs")

    identifiers = [row["id"] for row in sources]
    horizon = max(len(terms(identifier)) for identifier in identifiers)
    cells = {rule: {0} for rule in (30, 150, 86, 124)}
    rows = {rule: [] for rule in cells}
    prefix_pair = (1, 1)
    for t in range(horizon + 1):
        for rule in cells:
            rows[rule].append(sum(1 << (t - i) for i in cells[rule]))
        actual_pair = tuple(
            sum(int(-t + j in cells[rule]) << j for j in range(6))
            for rule in (30, 150)
        )
        require(actual_pair == prefix_pair, f"Physical edge orientation differs at t={t}")
        require(rows[30][-1] == int(bin(rows[86][-1])[2:][::-1], 2), "Mirror mismatch")
        difference = rows[30][-1] ^ rows[150][-1]
        if t >= 2:
            require(difference.bit_length() - 1 == 2 * t - DEPTH_BY_RESIDUE[t % 8],
                    f"Full-row leading bit differs at t={t}")
        else:
            require(difference == 0, "Small-index exception differs")
        cells = {rule: truth_step(state, rule) for rule, state in cells.items()}
        prefix_pair = advance(prefix_pair)
    derived = {
        "A327972": [a ^ b for a, b in zip(rows[30], rows[150])],
        "A327971": [a ^ b for a, b in zip(rows[30], rows[86])],
        "A327973": [rows[30][n] ^ (rows[30][n - 1] << 1) for n in range(1, horizon + 1)],
        "A327976": [rows[30][n] ^ (rows[86][n - 1] << 1) for n in range(1, horizon + 1)],
        "A328103": [a ^ b for a, b in zip(rows[30], rows[124])],
        "A328104": [a | (a << 1) for a in rows[30]],
    }
    matched = {}
    for identifier, actual in derived.items():
        expected = terms(identifier)
        require(actual[:len(expected)] == expected, f"Published prefix differs: {identifier}")
        matched[identifier] = len(expected)
    proof_files = [HERE / "verify_xor_left_edge.py", HERE / "XOR-LEFT-EDGE.md", HERE / "a327972.txt"]
    proof_files += [HERE / "sources" / (row["id"] + ".seq") for row in sources]
    receipt = {
        "status": "PASS",
        "scope": "Exact closed finite-prefix cycle proves the formula for every n>=2; scalar/data checks support orientation only.",
        "prefix_width": 6, "transient": 2, "period": 8,
        "initial_pairs": [[1, 1], [7, 7]], "cycle": CYCLE,
        "closing_pair": CYCLE[0], "depth_by_n_mod_8": DEPTH_BY_RESIDUE,
        "prefix_maps_checked_against_numbered_rules": local_checks,
        "independent_scalar_horizon": horizon,
        "listed_prefix_terms_matched": matched,
        "source_sha256": {
            str(path.relative_to(HERE)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in proof_files
        },
    }
    (HERE / "xor-left-edge-verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({key: receipt[key] for key in ("status", "transient", "period", "depth_by_n_mod_8", "listed_prefix_terms_matched")}))


if __name__ == "__main__":
    main()
