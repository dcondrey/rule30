"""Specified complement-sparse dyadic samples, driven by c=011.

The base word has rho[n]=0 exactly when n=2**j-1, j>=0.
Its phase -1 has zeros at powers of two and starts with rho[0]=1.
Phases 0,1,2 are successive sample shifts.  Finite SAT is not realization.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from fibonacci_gap_cones import HERE, query
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'r1-isolated-column'))
from drat_trim import drat_trim


def base_bit(n: int) -> str:
    return "0" if n >= 0 and ((n + 1) & n) == 0 else "1"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=int, default=60)
    parser.add_argument("--checker", type=Path, default=None)
    args = parser.parse_args()
    directory = HERE / "dyadic-gap-certificates"
    directory.mkdir(exist_ok=True)
    output = HERE / "dyadic-gap-cones.json"
    assert not output.exists(), "Preserve previous outputs."
    result = {
        "evidence": "C", "drive": "011",
        "definition": "base rho[n]=0 iff n=2**j-1 for some j>=0; phase s reads base[n+s]; base[-1]=1",
        "scope": "Specified finite prefixes only; no infinite SAT claim.",
        "cases": [],
    }
    for phase in (-1, 0, 1, 2):
        name = f"dyadic-shift{phase}"
        target = "".join(base_bit(n + phase) for n in range(128))
        record = {"name": name, "bit_shift": phase, "queries": []}
        cache = {}
        def solve(n):
            if n not in cache:
                cache[n] = query("011", target[:n], 30, args.seconds)
                record["queries"].append(cache[n])
                print(json.dumps({"case": name, **{k: v for k, v in cache[n].items() if k != "initial_right_row"}}), flush=True)
            return cache[n]["sat"]
        lo = 0
        hi = None
        for length in (16, 32, 64, 128):
            sat = solve(length)
            if sat is not True:
                if sat is False:
                    hi = length
                else:
                    record["status"] = "timeout"
                break
            lo = length
        if hi is not None:
            while hi - lo > 1:
                middle = (lo + hi) // 2
                sat = solve(middle)
                if sat is None:
                    break
                if sat:
                    lo = middle
                else:
                    hi = middle
            record.update(sat_lower_bound=lo, unsat_upper_bound=hi)
            if hi - lo == 1:
                solved = query("011", target[:hi], 30, args.seconds, proof=True)
                assert isinstance(solved, tuple), solved
                data, clauses, proof = solved
                cnf = directory / (name + ".cnf")
                drup = directory / (name + ".drup")
                log = directory / (name + ".drat-trim.log")
                cnf.write_text(f"p cnf {data['variables']} {len(clauses)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in clauses))
                drup.write_text("\n".join(proof) + "\n")
                checked = subprocess.run([str(args.checker or drat_trim()), str(cnf), str(drup)], capture_output=True, text=True, timeout=args.seconds)
                log.write_text(checked.stdout + checked.stderr)
                assert checked.returncode == 0 and "s VERIFIED" in checked.stdout, checked.stdout + checked.stderr
                record.update(
                    status="shortest_prefix_unsat", shortest_infeasible_prefix=hi,
                    forbidden_prefix=target[:hi], predecessor=cache[lo],
                    proof_verified=True, certificate=data,
                    files={str(path.relative_to(HERE)): hashlib.sha256(path.read_bytes()).hexdigest() for path in (cnf, drup, log)},
                )
        elif lo == 128:
            record.update(status="sat_through_128", longest_sat=cache[128])
        control_length = hi if hi else max(16, lo)
        record["rule90_control"] = query("011", target[:control_length], 90, args.seconds)
        assert record["rule90_control"]["sat"] is True
        result["cases"].append(record)
        output.write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps({"case": name, "status": record.get("status"), "shortest": record.get("shortest_infeasible_prefix")}), flush=True)


if __name__ == "__main__":
    main()
