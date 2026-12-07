"""Check a finite transfer-matrix certificate valid at every preimage width."""

from collections import deque
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def require(condition, message):
    if not condition:
        raise ValueError(message)


def terms(identifier):
    result = []
    for line in (HERE / "sources" / f"{identifier}.seq").read_text().splitlines():
        if line[:2] in ("%S", "%T", "%U"):
            result.extend(int(x) for x in line.split(" ", 2)[2].split(",") if x)
    return result


def successor(state, bit):
    p, q, r, s = state
    return q, bit ^ (p | q), s, bit ^ (r | s)


def row_times(row, matrix):
    return [sum(row[i] * matrix[i][j] for i in range(len(row)))
            for j in range(len(row))]


def matrix_times(matrix, vector):
    return [sum(a * b for a, b in zip(row, vector)) for row in matrix]


def check_preimage_certificate():
    initial = (0, 0, 0, 1)
    queue, states = deque([initial]), [initial]
    while queue:
        state = queue.popleft()
        for bit in (0, 1):
            image = successor(state, bit)
            if image not in states:
                states.append(image)
                queue.append(image)
    index = {state: i for i, state in enumerate(states)}
    size = len(states)
    matrix = [[0] * size for _ in states]
    for i, state in enumerate(states):
        for bit in (0, 1):
            matrix[i][index[successor(state, bit)]] += 1
    terminal = [int((state[:2] == (1, 0)) != (state[2:] == (1, 0)))
                for state in states]
    start = [int(state == initial) for state in states]
    start = row_times(start, matrix)
    m2t = matrix_times(matrix, matrix_times(matrix, terminal))
    m3t = matrix_times(matrix, m2t)
    residual = [a - b - 2 * c for a, b, c in zip(m3t, m2t, terminal)]
    require(not any(residual), "Transfer-operator polynomial identity fails")
    row, counts = start, []
    for _ in range(40):
        counts.append(sum(a * b for a, b in zip(row, terminal)))
        row = row_times(row, matrix)
    require(counts[:3] == [1, 2, 2], "Recurrence initial values differ")
    a, b = terms("A077949"), terms("A078044")
    require(counts[:len(b)] == list(map(abs, b)), "A078044 prefix differs")
    require(all(abs(b[n]) == a[n] + a[n - 1] for n in range(1, min(len(a), len(b)))),
            "A077949 sum identity differs")
    require(a[2] == 1 != 3, "Composition-comment counterexample fails")
    return {
        "states": states, "transition_matrix": matrix, "start_row": start,
        "terminal_column": terminal, "polynomial": "z^3-z^2-2",
        "residual_column": residual,
        "all_width_argument": "(M^3-M^2-2I)t=0 implies q M^j (M^3-M^2-2I)t=0 for every j>=0",
        "width_L_count": "q M^(L-2) t for L>=2",
        "initial_values": counts[:3], "gf": "(1+x)/(1-x-2*x^3)",
        "A078044_terms_matched": len(b),
        "A077949_comment_counterexample": {"n": 2, "listed_value": a[2], "parts_1_and_two_colored_2_count": 3},
    }


def check_diagonal_encodings():
    binary, decimal = terms("A364773"), terms("A364774")
    require([int(str(x), 2) for x in binary] == decimal[:len(binary)],
            "Periodic-word base conversion differs")
    periods = terms("A094605")
    require([len(str(x)) for x in binary] == periods[:len(binary)],
            "Periodic-word lengths differ")
    for i, word in enumerate(binary[1:], 1):
        if periods[i] == 2 * periods[i - 1]:
            s = str(word)
            half = len(s) // 2
            require(all(a != b for a, b in zip(s[:half], s[half:])),
                    "Period-doubling complement property differs")
    source = (HERE / "sources" / "A094604.seq").read_text()
    require("1ULL << j" in source and "max_j = 128" in source,
            "Inspected C++ shift expression has changed")
    return {
        "base_encodings_checked": len(binary),
        "period_lengths_checked": len(binary),
        "doubling_complement_blocks_checked": sum(periods[i] == 2 * periods[i - 1] for i in range(1, len(binary))),
        "Cplusplus_shift_issue": "1ULL is at least 64 bits, not the type of the receiving __uint128_t; on ordinary 64-bit unsigned long long, j=64 is undefined",
    }


def main():
    sources = sorted({"A077949", "A078044", "A094604", "A094605", "A364773", "A364774"})
    report = {
        "scope": "All-width half-line preimage counting identity; finite checks of diagonal encodings. No center-column nonperiodicity conclusion.",
        "preimage_certificate": check_preimage_certificate(),
        "diagonal_checks": check_diagonal_encodings(),
        "source_sha256": {f"sources/{name}.seq": hashlib.sha256((HERE / "sources" / f"{name}.seq").read_bytes()).hexdigest() for name in sources},
        "checker_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    (HERE / "diagonal-preimage-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"states": len(report["preimage_certificate"]["states"]),
                      "all_width_recurrence_certified": True,
                      "diagonal_checks": report["diagonal_checks"]}, indent=2))


if __name__ == "__main__":
    main()
