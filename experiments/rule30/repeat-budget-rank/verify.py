"""Check repeat-rank impossibility certificates without Z3, SciPy, or NumPy.

Regenerate image-language DFAs and graph rows. The local Rule 30 scan is
implemented directly here, independently of the synthesis transducer calls.
All multiplier signs and cancellations are checked with exact fractions.
"""

import argparse
import json
import sys
from collections import defaultdict, deque
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ENGINE = HERE.parent / "image-dfa" / "image_dfa.py"
sys.path.insert(0, str(ENGINE.parent))
from image_dfa import image, legal_states


def step(h, x):
    u = (h >> 2) & 1
    v = (h >> 1) & 1
    previous = h & 1
    a = x >> 1
    b = x & 1
    vv = v ^ (previous | b)
    uu = u ^ (vv | a)
    return 2 * uu + vv, 4 * uu + 2 * vv + a


def graph(tag, domain, first_symbols):
    if tag.startswith("nonnegative"):
        kind = "nonnegative"
        q = int(tag.split("_")[1])
        s = None
    elif tag.startswith("descent"):
        kind = "descent"
        q, s = map(int, tag.split("_")[1:])
    else:
        raise AssertionError(f"Unexpected constraint graph: {tag}")

    def transition(v, x):
        hi, ho, k, dq = v
        y, hin = step(hi, x)
        hon = step(ho, y)[1] if kind != "nonnegative" else 0
        kn = 2 if k == 1 and x == 3 - q else int(x == 3 * q)
        return hin, hon, kn, domain.delta[dq][x]

    def accepting(v):
        hi, _ho, k, dq = v
        if not domain.acc[dq]:
            return False
        return k == 2 if kind == "nonnegative" else ((hi >> 1) == 3 * s and k == 2)

    first = {transition((0, 0, 0, domain.start), x) for x in first_symbols}
    reached = set(first)
    queue = deque(first)
    back = defaultdict(set)
    while queue:
        v = queue.popleft()
        for x in range(4):
            vn = transition(v, x)
            back[vn].add(v)
            if vn not in reached:
                reached.add(vn)
                queue.append(vn)
    live = {v for v in reached if accepting(v)}
    queue = deque(live)
    while queue:
        for vn in back[queue.popleft()]:
            if vn not in live:
                live.add(vn)
                queue.append(vn)
    return kind, q, s, {v: i for i, v in enumerate(sorted(live))}, transition, accepting


def verify(path):
    report = json.loads(Path(path).read_text())
    domain = legal_states()
    assert report["with_initial_cap"] is False
    assert report["z3_verdict"] == "unsat"
    assert report["sector"] in (0, 1)
    assert len(report["requirements"]) == 2
    for rel, expected in report["source_sha256"].items():
        assert sha256((HERE / rel).read_bytes()).hexdigest() == expected, rel
    for _ in range(report["image_depth"]):
        domain = image(domain, cap=100000)
    first_symbols = (2 + report["sector"],)
    assert len(domain) == report["domain_dfa_states"]
    graphs = {}
    cancel = defaultdict(Fraction)
    rhs = Fraction()
    n = 0
    for term in report["certificate"]:
        tag, case, *args = term["constraint"]
        if tag not in graphs:
            graphs[tag] = graph(tag, domain, first_symbols)
        kind, q, s, ids, transition, accepting = graphs[tag]
        row = defaultdict(int)
        b = 0

        def weight(phase, h, x, co=1, row=row):
            row[f"w_{phase}_{h}_{x}"] += co

        def tau(phase, h, co=1, row=row):
            row[f"tau_{phase}_{h}"] += co

        def C(phase, co=1, row=row):
            row[f"C_{phase}"] += co

        def pot(v, co=1, row=row, tag=tag, ids=ids):
            row[f"p_{tag}_{ids[v]}"] += co

        if case in ("first", "edge"):
            if case == "first":
                x, vn = args
                v = (0, 0, 0, domain.start)
                vn = tuple(vn)
                assert x in first_symbols
            else:
                v, x, vn = args
                v = tuple(v)
                vn = tuple(vn)
                pot(v)
            assert transition(v, x) == vn and vn in ids
            hi, ho, _k, _dq = v
            y, _ = step(hi, x)
            if kind == "nonnegative":
                weight(q, hi, x)
            else:
                weight(q, hi, x)
                weight(s, ho, y, -1)
            pot(vn, -1)
        else:
            assert case == "last"
            v = tuple(args[0])
            assert accepting(v)
            hi, ho, _k, _dq = v
            pot(v)
            if kind == "nonnegative":
                C(q)
                tau(q, hi)
            else:
                app = 3 - s
                hf = step(ho, app)[1]
                C(q)
                tau(q, hi)
                b = int(q == s)
                C(s, -1)
                weight(s, ho, app, -1)
                tau(s, hf, -1)
        row = {x: a for x, a in row.items() if a}
        assert row == term["A"], (term, row)
        assert b == term["b"]
        lam = Fraction(term["multiplier"])
        assert lam >= 0
        for x, a in row.items():
            cancel[x] += lam * a
        rhs += lam * b
        n += 1
    assert all(a == 0 for a in cancel.values()) and rhs == 1
    assert n == report["farkas_terms"]
    return {
        "artifact": str(Path(path).resolve().relative_to(HERE))
        if Path(path).resolve().is_relative_to(HERE)
        else str(Path(path).resolve()),
        "artifact_sha256": sha256(Path(path).read_bytes()).hexdigest(),
        "image_depth": report["image_depth"],
        "sector": report["sector"],
        "regenerated_graphs_used": len(graphs),
        "certificate_terms": n,
        "exact_rational_sum": "0 >= 1",
        "passed": True,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificates", nargs="*", type=Path)
    parser.add_argument("--output", type=Path, default=HERE / "verification.json")
    args = parser.parse_args()
    paths = args.certificates or [HERE / "sector0.json", HERE / "sector1.json"]
    results = [verify(path) for path in paths]
    out = {
        "solver_free": True,
        "passed": all(row["passed"] for row in results),
        "certificates": results,
    }
    args.output.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
