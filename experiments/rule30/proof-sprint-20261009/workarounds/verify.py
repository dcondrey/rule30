from __future__ import annotations

import gzip
import hashlib
import json
import sys
from collections import Counter
from itertools import product
from math import lcm
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "long-zero-basin-entry"))
from verify_entry import must_reject, verify_trace


def local(left, center, right):
    return (30 >> (4 * left + 2 * center + right)) & 1


def full_history(end):
    rows = [{0: 1}]
    for t in range(end):
        old = rows[-1]
        rows.append({i: local(old.get(i - 1, 0), old.get(i, 0), old.get(i + 1, 0))
                     for i in range(-t - 1, t + 2)})
    return rows


def encoded_full(row, t):
    return sum(bit << (i + t) for i, bit in row.items())


def independent_origin_cnf(word, max_onset, horizon):
    end = max_onset + horizon - 1
    var = lambda t, i: 2 + t * t + i + t
    clauses = [[-1], [2]]
    for t in range(end):
        for i in range(-t - 1, t + 2):
            inputs = [var(t, j) if -t <= j <= t else 1 for j in (i - 1, i, i + 1)]
            for l, c, r in product((0, 1), repeat=3):
                out = local(l, c, r)
                clauses.append([v if not bit else -v for v, bit in zip(inputs, (l, c, r))]
                               + [var(t + 1, i) if out else -var(t + 1, i)])
    n = (end + 1) ** 2 + 1
    selectors = []
    for onset in range(max_onset + 1):
        for phase in range(4):
            n += 1
            selectors.append(n)
            clauses.extend([-n, var(onset + k, 0) * (1 if word[(k + phase) % 4] == "1" else -1)]
                           for k in range(horizon))
    clauses.append(selectors)
    return clauses, n


def right_block(row):
    state = {i + 1: (row >> i) & 1 for i in range(max(9, row.bit_length()))}
    width = max(state)
    for wall in (0, 0, 1, 1):
        state = {i: local(wall if i == 1 else state.get(i - 1, 0),
                          state.get(i, 0), state.get(i + 1, 0)) for i in range(1, width + 2)}
        width += 1
    return sum(bit << (i - 1) for i, bit in state.items())


def independent_advance(col, width, base, background):
    values = [background, base] + [(col >> i) & 1 for i in range(width)]
    return sum((values[i] ^ (values[i - 1] | values[i - 2])) << (i - 2)
               for i in range(2, width + 2))


def upper(pair, width, y, z):
    m, n = pair
    result = independent_advance(m, width, 0, y), independent_advance(n, width, 1, y)
    return result[::-1] if y or z else result


def ok(pair, width):
    m, n = pair
    if width == 1:
        return bool(m)
    frozen = lambda x: not ((x >> (width - 2)) & 3)
    return frozen(m) == frozen(n)


def successors(s, width, filtered=True):
    m, n, a, b, lower = s
    rho, flag = lower >> 1, lower & 1
    for ell in (".", "T0", "T1"):
        if flag and ell != "T1":
            continue
        u = upper((m, n), width, rho, ell == "T1")
        v = upper((a, b), width, 1 - rho, ell == "T1")
        new_lower = ((rho ^ (ell != ".")) << 1) | (ell == "T0")
        if not filtered or (ok(u, width) and ok(v, width)):
            yield ell, (*u, *v, new_lower)


def J(s):
    return s[2], s[3], s[0], s[1], s[4] ^ 2


def independent_graph(width):
    cols = [p for p in product(range(1 << width), repeat=2) if ok(p, width)]
    states = [(*u, *v, lower) for u, v, lower in product(cols, cols, range(4))]
    ids = {s: i for i, s in enumerate(states)}
    edges = [[(ell, ids[t]) for ell, t in successors(s, width)] for s in states]
    incoming = [[] for _ in states]
    for v, targets in enumerate(edges):
        for _, w in targets:
            incoming[w].append(v)
    seen, order = bytearray(len(states)), []
    for root in range(len(states)):
        if seen[root]:
            continue
        seen[root] = 1
        work = [(root, iter(edges[root]))]
        while work:
            v, it = work[-1]
            for _, w in it:
                if not seen[w]:
                    seen[w] = 1
                    work.append((w, iter(edges[w])))
                    break
            else:
                work.pop()
                order.append(v)
    components, groups = [-1] * len(states), []
    for root in reversed(order):
        if components[root] >= 0:
            continue
        group = []
        stack = [root]
        components[root] = len(groups)
        while stack:
            v = stack.pop()
            group.append(v)
            for w in incoming[v]:
                if components[w] < 0:
                    components[w] = len(groups)
                    stack.append(w)
        groups.append(group)
    return states, ids, edges, components, groups


def check_origins():
    data = json.loads((HERE / "origins.json").read_text())
    assert len(data["records"]) == 3
    assert {r["word"] for r in data["records"]} == {"0001", "0011", "0111"}
    checked, controls = [], []
    history = full_history(100)
    for record in data["records"]:
        word, maximum = record["word"], record["max_onset"]
        assert maximum == 64
        best = max((next(k for k in range(256)
                         if full_history_value(history, t + k) != int(word[(k + phase) % 4])), t, phase)
                   for t in range(maximum + 1) for phase in range(4))
        assert record["longest_match"] == dict(length=best[0], onset=best[1], phase=best[2])
        for case in record["boundary_checks"]:
            h = case["horizon"]
            assert type(h) is int and 1 <= h <= 16
            if case["sat"]:
                t, phase = case["witness"]["onset"], case["witness"]["phase"]
                assert all(history[t + k][0] == int(word[(k + phase) % 4]) for k in range(h))
            else:
                clauses, n = independent_origin_cnf(word, maximum, h)
                with gzip.open(HERE / case["proof"], "rt") as f:
                    lines = f.read().splitlines()
                checked.append({"word": word, "horizon": h,
                                **verify_trace(lines, clauses, n)})
                controls.append(must_reject("onset disjunction removed", lines, clauses[:-1], n))
                controls.append(must_reject("empty clause removed", [], clauses, n))
    for cert in data["origin_certificates"]:
        t = cert["onset"]
        assert type(t) is int and 0 <= t <= 64
        expected = [str(encoded_full(row, k)) for k, row in enumerate(history[:t + 1])]
        assert cert["history"] == expected
        assert cert["full_row_left_to_right"] == "".join(str(history[t][i]) for i in range(-t, t + 1))
        assert cert["right_seed_x1_first"] == "".join(str(history[t][i]) for i in range(1, t + 1))
    return {"RUP": checked, "negative_controls": controls}


def full_history_value(history, t):
    assert t < len(history), "independent history cap reached"
    return history[t][0]


def check_returns():
    data = json.loads((HERE / "returns.json").read_text())
    assert len(data["transitions"]) == 384
    assert len({(r["prefix"], r["incoming"]) for r in data["transitions"]}) == 384
    rises, falls = set(), set()
    for rec in data["transitions"]:
        assert 0 <= rec["prefix"] < 32 and 0 <= rec["incoming"] < 16
        source = rec["prefix"] | rec["incoming"] << 5
        result = right_block(source)
        assert result & 31 == rec["target"]
        assert (source ^ result) & 1 == rec["change"]
        e, a, b, c, d = [(source >> k) & 1 for k in range(5)]
        trigger = (c | d) & ((not e and b) or (e and not a and not b))
        assert trigger == rec["change"]
        assert result & 3
        if rec["change"]:
            (falls if source & 1 else rises).add(result & 7)
    assert sorted(rises) == data["rise_prefixes"] == [7]
    assert sorted(falls) == data["fall_prefixes"] == [2, 6]
    collision = data["first_change_collision"]
    for rec in collision["seeds"]:
        row, old = rec["seed"], rec["seed"] & 1
        assert row & 31 == collision["prefix"]
        assert int(rec["rows_through_return"][0]) == row
        for k in range(1, rec["wait"] + 1):
            row = right_block(row)
            assert row == int(rec["rows_through_return"][k])
            assert ((row & 1) != old) == (k == rec["wait"])
        assert row == int(rec["return_row"])
    assert collision["seeds"][0]["wait"] != collision["seeds"][1]["wait"]
    row = 94
    for rec in data["seed94"]:
        assert row & 511 == rec["prefix"] and row & 1 == rec["e"]
        row = right_block(row)
    actual = data["actual_right_row_collision"]
    if actual:
        for rec in actual["seeds"]:
            history = full_history(rec["onset"])
            assert rec["prehistory"] == [str(encoded_full(r, t)) for t, r in enumerate(history)]
            row = sum(history[-1][i] << (i - 1) for i in range(1, rec["onset"] + 1))
            assert row == int(rec["seed"]) and row & 31 == actual["prefix"]
            old = row & 1
            for k in range(1, rec["wait"] + 1):
                row = right_block(row)
                assert ((row & 1) != old) == (k == rec["wait"])
            assert row == int(rec["return_row"])
        assert actual["seeds"][0]["wait"] != actual["seeds"][1]["wait"]
    return {"edges": 384, "collision_verified": True, "actual_origin_collision": bool(actual)}


def check_abstraction():
    data = json.loads((HERE / "abstraction.json").read_text())
    assert [r["height"] for r in data["heights"]] == [1, 2, 3, 4]
    receipts = []
    for record in data["heights"]:
        width = record["height"]
        states, ids, edges, comp, groups = independent_graph(width)
        recurrent = [c for c in groups if len(c) > 1 or any(t == c[0] for _, t in edges[c[0]])]
        assert len(states) == record["states"]
        assert sum(map(len, recurrent)) == record["recurrent_states"]
        assert {str(k): v for k, v in Counter(map(len, recurrent)).items()} == record["component_sizes"]
        for v, s in enumerate(states):
            assert comp[v] != comp[ids[J(s)]]
            image = dict(edges[ids[J(s)]])
            for ell, w in edges[v]:
                assert states[image[ell]] == J(states[w])
        for pair in record["pairs"]:
            s, t = tuple(pair["representative"]), tuple(pair["partner_representative"])
            assert comp[ids[J(s)]] == comp[ids[t]] != comp[ids[s]]
        toggles = sum(ell != "." and comp[v] == comp[w]
                      for c in recurrent for v in c for ell, w in edges[v])
        assert toggles == record["intra_scc_toggle_edges"]
        receipts.append({"height": width, "states": len(states), "J_fixed_sccs": 0})
    rec = data["witness"]
    s, js, target = map(tuple, (rec["source"], rec["twisted_source"], rec["target"]))
    assert all(len(x) == 5 and all(type(v) is int and 0 <= v < 32 for v in x[:4])
               and 0 <= x[4] < 4 for x in (s, js, target))
    assert J(s) == js
    assert all(ok((x[0], x[1]), 5) and ok((x[2], x[3]), 5) for x in (s, js, target))
    assert dict(successors(s, 5))[rec["letter"]] == target != js
    for x in (s, js, target):
        assert not (ok((x[0] & 15, x[1] & 15), 4) and ok((x[2] & 15, x[3] & 15), 4))
    assert rec["pi_target"] == rec["pi_twisted_source"] == ["escape", js[4]]
    assert rec["refined_target"] != rec["refined_twisted_source"]
    assert data["minimal_failed_height"] == 5
    return {"independent_Kosaraju": receipts, "height_five_witness": True,
            "refinement_separates_witness": True}


def check_actual_cascade():
    data = json.loads((HERE / "actual_cascade.json").read_text())
    count, cuts = 0, 0
    for rec in data["certificates"]:
        assert type(rec["onset"]) is int and 1 <= rec["onset"] <= 64
        history = full_history(rec["onset"])
        assert rec["prehistory"] == [str(encoded_full(r, t)) for t, r in enumerate(history)]
        seed = sum(history[-1][i] << (i - 1) for i in range(1, rec["onset"] + 1))
        assert seed == int(rec["seed"])
        words = [list(map(int, word)) for word in rec["diagonals"]]
        assert words[0] == [1]
        value = lambda k, t: words[k][t % len(words[k])]
        for k, word in enumerate(words[1:], 1):
            assert word[0] == (seed >> (seed.bit_length() - 1 - k)) & 1
            period = lcm(len(word), len(words[k - 1]), len(words[k - 2]) if k >= 2 else 1)
            assert len(word) == 1 or word[:len(word) // 2] != word[len(word) // 2:]
            for t in range(period):
                assert value(k, t + 1) == (value(k, t) ^ (value(k - 1, t) | (value(k - 2, t) if k >= 2 else 0)))
        j, P = rec["run_start"], rec["period"]
        h, q = P // 2, P // 4
        assert j + 5 < seed.bit_length()
        assert all(len(words[k]) == P for k in range(j, j + 6))
        assert len(words[j - 1]) == h and len(words[j - 2]) < h
        states = list(map(tuple, rec["states"]))
        for t, s in enumerate(states):
            laps = []
            for clock in (t, t + q):
                selector = value(j, clock)
                for selector2 in (selector, 1 - selector):
                    laps.append(sum(value(j + k, clock + selector2 * h) << (k - 1) for k in range(1, 6)))
            lower = (value(j - 1, t) << 1) | ((value(j - 1, t - 1) ^ value(j - 1, t))
                                             & (1 - value(j - 2, t - 1)))
            assert s == (*laps, lower)
        assert states[-1] == J(states[0])
        for t, ell in enumerate(rec["letters"]):
            assert dict(successors(states[t], 5, filtered=False))[ell] == states[t + 1]
            count += 1
            s = states[t]
            cuts += ok(s[:2], 5) and ok(s[2:4], 5)
    assert count == data["transition_samples"] and count > 0
    return {"certified_runs": len(data["certificates"]), "actual_transitions": count,
            "pointwise_failure_ok_cuts": cuts, "full_origin_checked": True}


def main():
    result = {"schema": "rule30.period4.workarounds-verification.v1",
              "origin": check_origins(), "returns": check_returns(), "abstraction": check_abstraction(),
              "actual_cascade": check_actual_cascade(),
              "verified": True, "scope": "Independent finite checks and RUP replay; no all-onset exclusion or all-height induction."}
    root = HERE.parents[3]
    sources = list(HERE.glob("*.py")) + [HERE.parents[1] / "long-zero-basin-entry" / "verify_entry.py"]
    result["source_sha256"] = {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                               for p in sources if p.name not in ("catalog_records.py", "snapshot_gate.py")}
    (HERE / "verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"verified": True, "origin_certificates": len(result["origin"]["RUP"]),
                      "return_edges": result["returns"]["edges"], "minimal_abstraction_failure": 5}))


if __name__ == "__main__":
    main()
