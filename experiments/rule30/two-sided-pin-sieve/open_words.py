"""Step 0: primitive necklaces of period 2..12 and their catalog status.

Usage: PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project python -B open_words.py [pmax]

A necklace is excluded only when a catalog record excludes it for every nonzero finite configuration at every
onset (sources in common.EXCLUDED_RUN_WORDS and common.catalog_exclusion); every other necklace is open.
Writes open-words.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from common import catalog_exclusion, necklaces

HERE = Path(__file__).resolve().parent


def main():
    pmax = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    out = {"date": "2026-10-07", "pmax": pmax, "per_period": {}, "excluded": {}, "open": []}
    for p in range(2, pmax + 1):
        ws = necklaces(p)
        ex = {w: catalog_exclusion(w) for w in ws if catalog_exclusion(w)}
        op = [w for w in ws if w not in ex]
        out["per_period"][str(p)] = {"necklaces": len(ws), "excluded": len(ex), "open": len(op)}
        out["excluded"].update(ex)
        out["open"] += op
        print(p, len(ws), len(ex), len(op), sorted(ex))
    out["total"] = {"necklaces": sum(v["necklaces"] for v in out["per_period"].values()),
                    "excluded": len(out["excluded"]), "open": len(out["open"])}
    print(out["total"])
    (HERE / "open-words.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
