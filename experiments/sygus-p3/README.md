# Bounded exact circuit synthesis for the Rule 30 centre column

Measures `k_min(m)`, the minimum length of a Boolean chain over the full two-input basis that computes the Rule 30 centre column `c(n)` (OEIS A051023) for all `n < 2^m`, by complete search with a SAT solver. An unsatisfiable answer at length `k` is a theorem that no chain of that length computes `c` on `[0, 2^m)`; where exactness is out of reach the result is a bracket.

The question, the quantities recorded and the disclosure of calls run before registration are in [PREREGISTRATION.md](PREREGISTRATION.md). Results are the `bracket_*.json` and `null_*` files and the `b5_*.log` and `m4.log` run logs. `bench_solver.py` compares CaDiCaL with Z3 on identical CNF and measures the (m, k) feasibility curve, `null_weighted.py` runs the weight-matched random null at m = 4, and `oeis_check.py` checks the reference simulator against OEIS A051023. Dependencies are declared in `pyproject.toml`.

A bound on `k_min(m)` at finite `m` does not bound the complexity of `c(n)` for all `n`.
