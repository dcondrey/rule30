#!/usr/bin/env python3
"""Collect search outputs into the tree artifacts.

Usage: uv run --offline --no-project -p 3.13 python -B collect.py RUN_DIR [RUN_DIR ...]

Every *.json written by arctic_sat.py, natural_search.py or factor_lp.py under the given directories is
read.  Writes
  search-results.json      one row per solver run (parameters, verdict, sizes, time); certificates omitted;
  factor-refutations.json  the exact Farkas certificates of factor_lp.py (objects and multipliers only).
Runs whose log shows no result (killed at the wall-clock limit) are listed with verdict "unknown (killed)".
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> None:
    rows, refs = [], []
    for d in sys.argv[1:]:
        for log in sorted(Path(d).glob("*.log")):
            js = log.with_suffix(".json")
            if js.exists():
                r = json.loads(js.read_text())
            else:
                text = log.read_text().strip()
                first = text.splitlines()[0] if text else ""
                try:
                    r = json.loads(first)
                except json.JSONDecodeError:
                    rows.append({"run": log.stem, "result": "unknown (killed or no output)"})
                    continue
            if "m" in r and "window_types" in r:
                row = {k: r.get(k) for k in ("dual", "m", "k", "domain", "sign", "window_types", "sample_len",
                                              "initial_word_rows", "rows_final", "cegis_iterations",
                                              "decrease_graph_nodes", "verdict", "seconds")}
                row["class"] = "a: padded window counts"
                rows.append(row)
                if r.get("verdict", "").startswith("refuted"):
                    refs.append({k: r[k] for k in ("dual", "m", "k", "domain", "sign")} |
                                {"certificate": r["certificate"]})
            else:
                row = {k: r.get(k) for k in ("dual", "semiring", "dim", "bound", "xbound", "k", "steps", "domain",
                                              "product_states", "product_edges", "vars", "clauses", "result",
                                              "solve_seconds", "seconds", "solver")}
                rows.append(row)
    (HERE / "search-results.json").write_text(json.dumps(rows, indent=1) + "\n")
    (HERE / "factor-refutations.json").write_text(json.dumps(refs) + "\n")
    print(len(rows), "runs;", len(refs), "factor refutations")


if __name__ == "__main__":
    main()
