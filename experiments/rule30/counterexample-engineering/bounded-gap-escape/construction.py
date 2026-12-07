from __future__ import annotations

import csv
import json
from collections import deque
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "proof-sprint-20261009/workarounds/origin_coverage"
sys.path.insert(0, str(SOURCE))
from escape_audit import components, projected_graph, return_graph


WORDS = {"P": (1, 1, 0, 0, 0, 0, 0), "Q": (1, 1, 0, 0, 0, 0, 0, 0, 0)}


def schedule(count):
    heads, choices = [], []
    stage = 1
    while len(heads) < count:
        for name in ["P"] + ["Q"] * stage:
            choices.append({"block": len(heads), "cycle": name, "stage": stage})
            heads.extend(WORDS[name])
        stage += 1
    return heads[:count], [choice for choice in choices if choice["block"] < count]


def path(graph, start, finish, required_heads):
    layer = {start: [start]}
    for head in required_heads:
        following = {}
        for source in sorted(layer):
            for target in sorted(graph[source]):
                if target & 1 == head and target not in following:
                    following[target] = layer[source] + [target]
        layer = following
    return layer[finish]


def cycle_through_edge(returns, vertices, edge):
    source, target, gap, death = edge
    queue = deque([(target, [])])
    seen = {target}
    while queue:
        current, suffix = queue.popleft()
        if current == source:
            return [edge] + suffix
        for next_state, g, d in sorted(returns[current]):
            if next_state in vertices and next_state not in seen:
                seen.add(next_state)
                queue.append((next_state, suffix + [(current, next_state, g, d)]))
    raise AssertionError("Internal edge must lie on a cycle")


def graph_certificate():
    graph, births = projected_graph()
    returns = return_graph(graph, births, 9)
    live = []
    for group in components(returns):
        vertices = set(group)
        edges = sorted((s, t, g, d) for s in group for t, g, d in returns[s] if t in vertices)
        if not edges:
            continue
        labels = sorted({(g, d) for s, t, g, d in edges})
        live.append({
            "vertices": group,
            "labels": labels,
            "cycle_witnesses": [cycle_through_edge(returns, vertices, next(e for e in edges if e[2:] == label)) for label in labels],
        })
    loops = {}
    for name, word in WORDS.items():
        assert (455, len(word), 2) in returns[455]
        vertices = path(graph, 455, 455, list(word[1:]) + [1])
        extensions = []
        for source, target in zip(vertices, vertices[1:]):
            for v in range(16):
                value = source + 2048 * v
                for boundary in (0, 0, 1, 1):
                    value = ((value << 1) | boundary) ^ (value | (value >> 1))
                if value & 2047 == target:
                    extensions.append(v)
                    break
            else:
                raise AssertionError("Missing local extension")
        loops[name] = {"word": word, "vertices": vertices, "extensions": extensions}
    result = {"bound": 9, "birth_vertices": len(births), "live_components": live, "selected_cycles": loops,
              "fixed_schedule": "Concatenate P Q^n for n=1,2,3,...; P=1100000, Q=110000000"}
    (HERE / "cycles.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def inverse_digits(heads):
    depth = 4 * len(heads)
    previous = sum(int(t % 4 >= 2) << t for t in range(depth + 1))
    current = sum((heads[t // 4] if t % 4 == 0 else int(t % 4 == 3)) << t for t in range(depth))
    bits = [current & 1]
    for j in range(2, depth + 1):
        current, previous = ((current >> 1) ^ (current | previous)) & ((1 << (depth + 1 - j)) - 1), current
        bits.append(current & 1)
    return [sum(bits[4 * n + j] << j for j in range(4)) for n in range(len(heads))]


def main():
    graph = graph_certificate()
    heads, choices = schedule(2001)
    digits = inverse_digits(heads)
    table = [f"{n:4d}  " + "".join(format(d, "x") for d in digits[n:n + 80]) for n in range(0, len(digits), 80)]
    (HERE / "digits.txt").write_text("\n".join(table) + "\n")
    for choice in choices:
        n = choice["block"]
        choice["next_digit_P"] = digits[n]
        choice["next_digit_Q"] = digits[n]
        choice["zero_possible"] = digits[n] == 0
        choice["reason"] = "Both cycles start with head 1; digit b_N depends only on e_0..e_N"
        effective = n + 7
        if effective < len(heads):
            common = heads[:n] + list(WORDS["P"])
            choice["first_effective_block"] = effective
            choice["first_effective_P_digit"] = inverse_digits(common + [1])[-1]
            choice["first_effective_Q_digit"] = inverse_digits(common + [0])[-1]
            zero_options = [name for name in WORDS if choice[f"first_effective_{name}_digit"] == 0]
            choice["greedy_zero_options"] = "/".join(zero_options) if zero_options else "NONE"
        else:
            choice["first_effective_block"] = effective
            choice["first_effective_P_digit"] = "outside table"
            choice["first_effective_Q_digit"] = "outside table"
            choice["greedy_zero_options"] = "outside table"
    fields = ["block", "cycle", "stage", "next_digit_P", "next_digit_Q", "first_effective_block",
              "first_effective_P_digit", "first_effective_Q_digit", "greedy_zero_options"]
    with (HERE / "choices.csv").open("w", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(choices)
    data = {"heads": heads, "digits": digits, "choices": choices,
            "digit_convention": "b_N=sum_{j=1}^4 z_(4N+j)(0)*2^(j-1)",
            "fixed_schedule": graph["fixed_schedule"]}
    (HERE / "digits.json").write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps({"bound": 9, "live_components": graph["live_components"], "cycles": graph["selected_cycles"],
                      "digits": len(digits), "nonzero_digits": sum(d != 0 for d in digits),
                      "choice_count": len(choices), "zero_at_choice_blocks": [c["block"] for c in choices if c["zero_possible"]]}, indent=2))


if __name__ == "__main__":
    main()
