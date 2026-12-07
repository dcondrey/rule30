from __future__ import annotations

import json
from pathlib import Path

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
BACKGROUNDS = {"A": (0, 1, 0, 0, 0, 0, 0), "B": (1, 1, 1, 1, 1, 1, 0)}


def gate(clauses, inputs, output):
    for bits in range(8):
        l, c, r = bits >> 2 & 1, bits >> 1 & 1, bits & 1
        clauses.append([v * (-1 if b else 1) for v, b in zip(inputs, (l, c, r))]
                       + [output * (1 if l ^ (c | r) else -1)])


def front_formula(left: str, right: str, width: int, period: int, displacement: int):
    time = 4 * period
    lo, hi = min(-time, displacement), max(width - 1 + time, width - 1 + displacement)
    rows, count = [], 0
    for t in range(time + 1):
        row = {}
        for x in range(lo - time + t, hi + time - t + 1):
            count += 1
            row[x] = count
        rows.append(row)
    clauses = []
    for x, v in rows[0].items():
        if x < 0 or x >= width:
            background = BACKGROUNDS[left if x < 0 else right]
            clauses.append([v if background[x % 7] else -v])
    for t in range(time):
        for x, v in rows[t + 1].items():
            gate(clauses, [rows[t][x + d] for d in (-1, 0, 1)], v)
    for x, v in rows[-1].items():
        initial = rows[0][x - displacement]
        clauses.extend(([-v, initial], [v, -initial]))
    return clauses, count, rows


def solve_front(left, right, width, period, displacement):
    clauses, variables, rows = front_formula(left, right, width, period, displacement)
    with Solver(name="cadical153", bootstrap_with=clauses) as solver:
        sat = solver.solve()
        model = set(solver.get_model() or ()) if sat else set()
    result = {"left": left, "right": right, "width": width, "period_blocks": period,
              "displacement": displacement, "sat": sat, "variables": variables, "clauses": len(clauses)}
    if sat:
        result["front"] = [int(rows[0][x] in model) for x in range(width)]
        result["history"] = [{"lo": min(row), "bits": [int(v in model) for v in row.values()]}
                             for row in rows]
    return result


def buffer_formula(background: str, blocks: int):
    time, count = 4 * blocks, 2
    rows = []
    for t in range(time + 1):
        row = {}
        for i in range(1, time + 2 - t):
            count += 1
            row[i] = count
        rows.append(row)
    clauses = [[-1], [2]]
    for i, v in rows[0].items():
        if i <= 7:
            clauses.append([v if BACKGROUNDS[background][i - 1] else -v])
    for t in range(time):
        for i, v in rows[t + 1].items():
            left = rows[t][i - 1] if i > 1 else (2 if t % 4 >= 2 else 1)
            gate(clauses, [left, rows[t][i], rows[t][i + 1]], v)
    wanted = 1 - BACKGROUNDS[background][0]
    clauses.append([rows[-1][1] if wanted else -rows[-1][1]])
    return clauses, count, rows


def buffer_test(background: str):
    results = []
    for blocks in range(1, 9):
        clauses, variables, rows = buffer_formula(background, blocks)
        with Solver(name="cadical153", bootstrap_with=clauses) as solver:
            sat = solver.solve()
            model = set(solver.get_model() or ()) if sat else set()
        result = {"background": background, "blocks": blocks, "sat": sat}
        if sat:
            result["seed"] = str(sum(int(v in model) << (i - 1) for i, v in rows[0].items()))
            results.append(result)
            break
        results.append(result)
    return results


def main():
    controls = {}
    for name, background in BACKGROUNDS.items():
        row = list(background)
        trace = []
        for _ in range(4):
            trace.append(row[-1])
            row = [row[(i - 1) % 7] ^ (row[i] | row[(i + 1) % 7]) for i in range(7)]
        assert row == list(background) and trace == [0, 0, 1, 1]
        controls[name] = {"returns": True, "terminal_trace": trace}
    buffers = {name: buffer_test(name) for name in BACKGROUNDS}
    print(json.dumps({"buffers": buffers}), flush=True)
    fronts = []
    for period in (2, 3, 4):
        for width in (7, 14, 21, 28):
            for left, right in (("A", "B"), ("B", "A")):
                result = solve_front(left, right, width, period, -7)
                fronts.append(result)
                print(json.dumps({k: v for k, v in result.items() if k != "history"}), flush=True)
    (HERE / "transport.json").write_text(json.dumps({"controls": controls, "buffers": buffers, "fronts": fronts,
        "scope": "Original Rule 30, real evolving finite tails for buffer witnesses; exact infinite-background transport templates. UNSAT entries are solver verdicts until a separate proof is replayed."}, indent=2) + "\n")


if __name__ == "__main__":
    main()
