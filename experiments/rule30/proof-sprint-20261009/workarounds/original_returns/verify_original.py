from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
TABLE = (0, 1, 1, 1, 1, 0, 0, 0)
DRIVE = (0, 0, 1, 1)
WORDS = {"A": [0, 1, 0, 0, 0, 0, 0], "B": [1, 1, 1, 1, 1, 1, 0]}
CAP_PATH = ROOT / "experiments/rule30/safe-invariant-multi/caps.json"
CAPS = {c["name"]: c for c in json.loads(CAP_PATH.read_text())}


def bits(value, length):
    return [(value >> i) & 1 for i in range(length)]


def number(xs):
    return sum(b << i for i, b in enumerate(xs))


def local(l, c, r):
    return TABLE[4 * l + 2 * c + r]


def shrink(xs, boundary):
    padded = [boundary] + xs
    return [local(*padded[i:i + 3]) for i in range(len(xs) - 1)]


def finite_step(xs, boundary):
    padded = [boundary] + xs + [0, 0]
    return [local(*padded[i:i + 3]) for i in range(len(xs) + 1)]


def cap_pattern(certificate):
    return "00" if certificate["prefix"] else ("01" if certificate["cap"] == "X" else "11")


def check_prefix(row, certificate, known_length=None):
    pre = [int(c) for c in certificate["prefix"]] + WORDS[certificate["family"]] * certificate["repetitions"]
    cap = CAPS[certificate["cap"]]
    assert certificate["cap_state"] in cap["states"]
    expected = pre + bits(certificate["cap_state"], cap["window"])
    assert known_length is None or len(expected) <= known_length
    assert row & ((1 << len(expected)) - 1) == number(expected)
    assert certificate["e"] == int(cap_pattern(certificate)[0])
    assert (certificate["family"], certificate["cap"], certificate["prefix"]) in (
        ("A", "X", ""), ("A", "X", "000"), ("B", "Y", ""))


def check_caps_and_relays():
    for word in WORDS.values():
        xs, terminal = word.copy(), []
        for _ in DRIVE:
            terminal.append(xs[-1])
            xs = [local(xs[(i - 1) % 7], xs[i], xs[(i + 1) % 7]) for i in range(7)]
        assert xs == word and terminal == list(DRIVE)
    for cap_name, pattern in (("X", "01"), ("Y", "11")):
        cap = CAPS[cap_name]
        for value in cap["states"]:
            for exterior in range(16):
                xs = bits(value, cap["window"]) + bits(exterior, 4)
                trace = []
                for phase, boundary in enumerate(DRIVE):
                    if phase < 2:
                        trace.append(str(xs[0]))
                    xs = shrink(xs, boundary)
                assert "".join(trace) == pattern and number(xs) in cap["states"]
    for word, incoming, own in ((WORDS["A"], "01", "01"), (WORDS["B"], "11", "11"), ([0, 0, 0], "01", "00")):
        for nonzero in range(4):
            right = [int(incoming[0]), int(incoming[1]), nonzero & 1, nonzero >> 1]
            xs, terminal, head = word.copy(), [], []
            for phase, boundary in enumerate(DRIVE):
                terminal.append(xs[-1])
                if phase < 2:
                    head.append(str(xs[0]))
                padded = [boundary] + xs + [right[phase]]
                xs = [local(*padded[i:i + 3]) for i in range(len(xs))]
            assert xs == word and terminal == list(DRIVE) and "".join(head) == own
    for initial in range(512):
        if initial & 3 == 0:
            continue
        xs, trace = bits(initial, 9), []
        for boundary in DRIVE:
            trace.append(xs[0])
            xs = shrink(xs, boundary)
        assert trace == [initial & 1, 1, 1, 0] and number(xs) & 3


def replay(seed, blocks):
    xs, patterns, changes = bits(seed, max(1, seed.bit_length())), [], []
    previous = xs[0]
    for k in range(blocks):
        phase_trace = []
        for phase, boundary in enumerate(DRIVE):
            if phase < 2:
                phase_trace.append(str(xs[0]))
            xs = finite_step(xs, boundary)
        patterns.append("".join(phase_trace))
        if xs[0] != previous:
            changes.append(k + 1)
        previous = xs[0]
    return number(xs), patterns, changes


def check_case(case, pumping=False):
    initial = WORDS[case["left"]] * case["m"] + WORDS[case["right"]] * case["n"]
    cap_name = case.get("initial_cap", case.get("cap"))
    initial += bits(case["cap_state"], CAPS[cap_name]["window"])
    assert number(initial) == int(case["seed"])
    certificate = case["capture"]
    assert certificate is not None
    row, patterns, changes = replay(int(case["seed"]), certificate["block"])
    assert row == int(certificate["row"])
    assert changes == case["changes"]
    check_prefix(row, certificate)
    if pumping:
        assert patterns == case["masked_patterns"]
        wanted = "01" if case["left"] == "A" else "11"
        lifts = all(pattern == wanted for pattern in patterns) and cap_pattern(certificate) == wanted
        assert lifts == case["lifts"]
        if lifts:
            assert certificate["prefix"] == "" and certificate["family"] == case["left"]
    return certificate["block"], len(changes)


def check_entrance(entry):
    xs = WORDS[entry["left"]] * entry["m"] + WORDS[entry["right"]] * entry["n"]
    assert len(xs) == entry["initial_length"]
    patterns = []
    for _ in range(entry["block"]):
        trace = []
        for phase, boundary in enumerate(DRIVE):
            if phase < 2:
                trace.append(str(xs[0]))
            xs = shrink(xs, boundary)
        patterns.append("".join(trace))
    assert len(xs) == entry["known_length"] and number(xs) == int(entry["known_row"])
    check_prefix(number(xs), entry, len(xs))
    return patterns


def check_front_graph(result):
    period = result["period"]

    def clock(background, position):
        row, trace = WORDS[background].copy(), []
        for t in range(period):
            trace.append(row[(position + t) % 7])
            row = [local(row[(i - 1) % 7], row[i], row[(i + 1) % 7]) for i in range(7)]
        return number(trace)

    def edges(state):
        previous, current, depth = state
        forcing = [((previous >> t) & 1) | ((current >> t) & 1) for t in range(period)]
        for start in (0, 1):
            xs = [start]
            for t in range(period):
                xs.append(xs[-1] ^ forcing[t])
            if xs[-1] == xs[0]:
                yield current, number(xs[:-1]), (depth + 1) % 7

    assert result["closed"] and not result["found"]
    states = {tuple(s) for s in result["reachable_states"]}
    assert len(states) == result["states"] == result["processed"]
    initial = (clock(result["right"], 1), clock(result["right"], 0), 0)
    target = (clock(result["left"], 1), clock(result["left"], 0), 0)
    assert initial in states and target not in states
    reached, queue = {initial}, [initial]
    for state in queue:
        for successor in edges(state):
            assert successor in states
            if successor not in reached:
                reached.add(successor)
                queue.append(successor)
    assert reached == states
    forever = states.copy()
    iterations = 0
    while True:
        removed = {s for s in forever if not any(v in forever for v in edges(s))}
        if not removed:
            break
        forever -= removed
        iterations += 1
    assert len(forever) == 7
    return {"right": result["right"], "period": period, "states": len(states),
            "infinite_path_states": len(forever), "dead_end_pruning_rounds": iterations}


def check_coverage(data):
    groups = {(g["left"], g["n"], g["cap_state"]): g for g in data["groups"]}
    expected = {("A", n, state) for n in range(13) for state in CAPS["Y"]["states"]}
    expected |= {("B", n, state) for n in range(4) for state in CAPS["X"]["states"]}
    assert set(groups) == expected and len(groups) == len(data["groups"]) == 294
    for group in groups.values():
        assert group["base_m"] is not None
        assert [c["m"] for c in group["cases"]] == list(range(1, group["base_m"] + 1))
        assert all(c["capture"] for c in group["cases"])
        assert group["cases"][-1]["lifts"]
        assert all(c["left"] == group["left"] and c["n"] == group["n"] and c["cap_state"] == group["cap_state"] for c in group["cases"])
    expected_exceptions = {(n, state) for n in range(13, 63) for state in CAPS["Y"]["states"]}
    assert {(c["n"], c["cap_state"]) for c in data["exceptions"]} == expected_exceptions
    assert len(data["exceptions"]) == 900
    assert all(c["left"] == "A" and c["right"] == "B" and c["m"] == 1 and c["cap"] == "Y" for c in data["exceptions"])


def must_reject(function, value):
    try:
        function(value)
    except AssertionError:
        return
    raise AssertionError("negative control was accepted")


def main():
    check_caps_and_relays()
    transport = json.loads((HERE / "transport.json").read_text())
    for background, cases in transport["buffers"].items():
        witness = next(c for c in cases if c["sat"])
        seed = int(witness["seed"])
        assert bits(seed, 7) == WORDS[background]
        row, _, _ = replay(seed, witness["blocks"])
        assert (row & 1) != WORDS[background][0]
    domain_cases = json.loads((HERE / "two_domains.json").read_text())["cases"]
    for case in domain_cases:
        check_case(case)
    entrances = json.loads((HERE / "entrances.json").read_text())["cases"]
    traces = {}
    for case in entrances:
        entry = case["entrance"]
        assert entry is not None
        traces[case["left"], case["m"]] = check_entrance(entry)
    selected = {(c["left"], c["m"]): c["entrance"] for c in entrances}
    assert (selected["A", 2]["n"], selected["A", 2]["block"]) == (13, 22)
    assert (selected["A", 1]["n"], selected["A", 1]["block"]) == (63, 108)
    assert (selected["B", 1]["n"], selected["B", 1]["block"]) == (4, 4)
    assert set(traces["A", 2]) == {"01"} and set(traces["B", 1]) == {"11"}
    data = json.loads((HERE / "pumping.json").read_text())
    check_coverage(data)
    base_cases = [c for g in data["groups"] for c in g["cases"]] + data["exceptions"]
    statistics = [check_case(case, pumping=True) for case in base_cases]
    assert max(k for k, _ in statistics) == 209
    malformed = copy.deepcopy(base_cases[0])
    malformed["capture"]["row"] = str(int(malformed["capture"]["row"]) ^ 1)
    must_reject(lambda c: check_case(c, pumping=True), malformed)
    malformed = copy.deepcopy(data)
    malformed["groups"].pop()
    must_reject(check_coverage, malformed)
    malformed = copy.deepcopy(next(c for c in base_cases if not c["lifts"]))
    malformed["lifts"] = True
    must_reject(lambda c: check_case(c, pumping=True), malformed)
    graphs = json.loads((HERE / "maximal_fronts.json").read_text())["searches"]
    graphs += json.loads((HERE / "lifted_fronts.json").read_text())["searches"]
    graph_summary = [check_front_graph(graph) for graph in graphs]
    malformed = copy.deepcopy(graphs[0])
    malformed["reachable_states"].pop()
    must_reject(check_front_graph, malformed)
    from describe_returns import describe
    for case in domain_cases:
        predicted = describe(case["left"], case["m"], case["n"], case["cap_state"])
        row, patterns, changes = replay(int(case["seed"]), predicted["capture_block"])
        assert predicted["masked_patterns_before_capture"] == patterns
        assert predicted["changes"] == changes
        certificate = predicted["closed_prefix_at_capture"]
        certificate["e"] = int(predicted["eventual_masked_pattern"][0])
        check_prefix(row, certificate)
    huge_examples = [describe("A", 10**12, 10**12, 343), describe("B", 10**12, 10**12, 522),
                     describe("A", 10**12, 0, 343), describe("A", 1, 9, 3965)]
    assert [e["capture_block"] for e in huge_examples[:2]] == [22, 4]
    (HERE / "description_examples.json").write_text(json.dumps(huge_examples, indent=2) + "\n")
    sources = [CAP_PATH] + [HERE / name for name in (
        "transport.py", "maximal_fronts.py", "two_domains.py", "entrances.py", "pumping.py",
        "describe_returns.py", "verify_original.py", "RESULTS.md")]
    artifacts = [HERE / name for name in ("transport.json", "maximal_fronts.json", "lifted_fronts.json", "two_domains.json", "entrances.json", "pumping.json", "description_examples.json")]
    receipt = {"verified": True, "method": "independent scalar Rule 30 truth table, exact cap closure, full finite trajectories, causal entrances, relay composition and exhaustive graph closure",
               "all_m_n_capture_bound_blocks": 209, "finite_pumping_groups": 294,
               "finite_proof_cases": len(base_cases), "max_observed_changes_in_proof_cases": max(n for _, n in statistics),
               "two_domain_validation_cases": len(domain_cases), "graph_certificates": graph_summary,
               "negative_controls_rejected": 4,
               "return_description_replayed_cases": len(domain_cases),
               "entrance_masked_traces": {f"{left}{m}": trace for (left, m), trace in traces.items() if (left, m) in (("A", 1), ("A", 2), ("B", 1))},
               "source_sha256": {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
               "artifact_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in artifacts}}
    (HERE / "verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({k: v for k, v in receipt.items() if k not in ("source_sha256", "artifact_sha256", "entrance_masked_traces")}))


if __name__ == "__main__":
    main()
