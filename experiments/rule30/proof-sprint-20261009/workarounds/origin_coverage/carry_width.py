from __future__ import annotations

import hashlib
import json
from collections import Counter
from itertools import product
from pathlib import Path

from coupled_birth_rank import Model, cones
from coupled_image_rank import image_domain
from finite_bridge import block
from first_image_rank import solve
from left_rank import PREFIXES
from signed_refinement import save
from two_carry_rank import features

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def projected(word, d, e, width):
    result = Counter()
    mask = (1 << width) - 1
    for (q1, q2, a), count in features(word, d, e).items():
        result[(q1 + 16 * q2) & mask, a] += count
    return result


def build(state, stable, pred, edges, width):
    model, mask = Model(), (1 << width) - 1
    for s in sorted(stable):
        model.var(("offset", s))
        for q, a in product(range(1 << width), range(3)):
            model.var(("weight", s, q, a))
    for i, c in enumerate(state["live_cycles"]):
        terms = []
        for source, a, target, b in c["edges"]:
            terms += [(("weight", c["p"], (source[1] + 16 * source[-1]) & mask, b), 1),
                      (("weight", c["s"], (source[0] + 16 * source[1]) & mask, a), -1)]
        model.row(terms, 0, ("live_cycle", i, c["f"], c["s"], c["p"], c["r"]))
    for s in sorted(stable):
        for q, a in product(range(1 << width), range(3)):
            model.row([(("weight", s, q, a), -1)], 0, ("nonnegative", s, q, a))
    for i, c in enumerate(state["basis"]):
        d, e = c["branches"]
        g, f = c["third_branch"], PREFIXES.index(tuple(c["word"][:4]))
        before = projected(c["word"], d, e, width)
        after = projected(c["following"], e, g, width)
        for (s, p), r in sorted(edges.items()):
            if f not in pred[s] or (s & 1, p & 1, block(p & 31) & 1) != (d, e, g):
                continue
            terms = [(("offset", p), 1), (("offset", s), -1)]
            terms += [(("weight", p, q, a), n) for (q, a), n in after.items()]
            terms += [(("weight", s, q, a), -n) for (q, a), n in before.items()]
            model.row(terms, -int(d == 0 and e == 1), ("transition", i, f, s, p, r))
    return model


def main():
    state = json.loads((HERE / "carry_width_input.json").read_text())
    cone_rows = cones()
    stable, pred, edges = image_domain(cone_rows)
    data = {"right_cones": cone_rows, "stable_controls": sorted(stable),
            "predecessor_heads": [[s, sorted(pred[s])] for s in sorted(stable)], "results": [],
            "residue": 1, "all_word_rank_proved": False, "all_onset_exclusion_proved": False,
            "representatives_closed": [], "finite_masters_only": True}
    sources = (Path(__file__), HERE / "two_carry_rank.py", HERE / "first_image_rank.py",
               HERE / "CARRY_WIDTH_PREREGISTRATION.md")
    data["source_sha256"] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    data["artifact_sha256"] = {"carry_width_input.json": hashlib.sha256((HERE / "carry_width_input.json").read_bytes()).hexdigest()}
    for width in range(4, 8):
        model = build(state, stable, pred, edges, width)
        result = {"width": width, "variables": len(model.variables), "inequalities": len(model.rows),
                  "model_sha256": model.digest()}
        print(json.dumps(result), flush=True)
        try:
            answer = solve(model, HERE / f"carry_width_numeric_{width}.json")
        except AssertionError as error:
            result.update(status="unresolved", error=str(error))
        else:
            result.update({k: v for k, v in answer.items() if k != "values"})
            if "values" in answer:
                result["values"] = [str(v) for v in answer["values"]]
                result["uniform_all_word_lower_bound"] = str(min(answer["values"][model.indices["offset", s]] for s in stable))
        data["results"].append(result)
        save(HERE / "carry_width.json", data)
        print(json.dumps({k: v for k, v in result.items() if k not in ("values", "witness")}), flush=True)


if __name__ == "__main__":
    main()
