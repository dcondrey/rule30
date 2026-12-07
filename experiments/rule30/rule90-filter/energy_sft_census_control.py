"""Control replay of the bounded-run invariant SFT census and of the
zero-background dichotomy for Rules 90, 150, 210 (and Rule 30 as reference).

Uses experiments/rule30/bounded-run-invariant-sft/census.py unchanged, with the
rule table swapped through rule_cell_from_number.

(a) irreducible bounded-run census: essential, strongly connected, constant-free,
    branching F^p-invariant word sets of length m+1 (records
    r30-bounded-run-irreducible-invariant-sft-census);
(b) zero-background dichotomy (r30-invariant-sft-finite-seed-rigidity): irreducible
    branching F^p-invariant sets allowed to contain constants; every model
    containing 0^(m+1) must be the full shift for the theorem to hold.

Run: uv run --no-project python experiments/rule30/rule90-filter/energy_sft_census_control.py
"""
from __future__ import annotations

import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "bounded-run-invariant-sft"))
import census  # noqa: E402


def main():
    mmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    timeout = float(sys.argv[2]) if len(sys.argv) > 2 else 120.0
    for rule in (30, 90, 150, 210):
        cell = census.rule_cell_from_number(rule)
        print(f"\n=== Rule {rule}")
        for p in (1, 2):
            for m in range(1, mmax + 1):
                t0 = time.time()
                r = census.solve(m, p, cell, exclude_constants=True, irreducible=True, branch=True, timeout=timeout)
                ent = [round(census.perron_entropy(frozenset(E), m), 4) for E in r["models"]]
                print(f"(a) m={m} p={p}: {r['status']}, proper irreducible positive-entropy invariant SFTs: {r['solutions']} entropies={ent} cuts={r['cuts']} {r['seconds']}s")
                sys.stdout.flush()
                r2 = census.solve(m, p, cell, exclude_constants=False, irreducible=True, branch=True, timeout=timeout)
                full = (1 << (m + 1))
                with_zero = [E for E in r2["models"] if 0 in E]
                proper_with_zero = [E for E in with_zero if len(E) < full]
                print(f"(b) m={m} p={p}: {r2['status']}, irreducible branching invariant sets: {r2['solutions']}, containing 0^(m+1): {len(with_zero)}, proper ones containing 0^(m+1): {len(proper_with_zero)} {[sorted(E) for E in proper_with_zero][:3]} ({time.time()-t0:.1f}s total)")
                sys.stdout.flush()


if __name__ == "__main__":
    main()
