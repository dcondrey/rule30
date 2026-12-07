"""Bounded unrestricted-cone checks of the explicit SCC cycle catalogue.

UNKNOWN remains UNKNOWN. SAT witnesses certify only the queried finite prefix.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import threading
from pathlib import Path

import z3

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "ladder-rung2"))
from periodic_neighbor_probe import Glucose3, cone_cnf, numeric_rho, repeat
from torus import build_torus, col_word, verify_torus, word_to_int


def independent_z3(word, timeout_ms):
    solver = z3.Solver()
    solver.set(timeout=timeout_ms)
    row = [z3.Bool(f"x{i}") for i in range(2 * len(word) - 1)]
    for t in range(2 * len(word) - 1):
        if t % 2 == 0:
            solver.add(row[0] == (word[t // 2] == "1"))
        row = [
            z3.Xor(
                z3.BoolVal(bool(t % 2)) if i == 0 else row[i - 1],
                z3.Or(row[i], row[i + 1]),
            )
            for i in range(len(row) - 1)
        ]
    answer = solver.check()
    return str(answer)


def query(word, stem, timeout, checker):
    variables, clauses = cone_cnf(word)
    with Glucose3(bootstrap_with=clauses, with_proof=True) as solver:
        timer = threading.Timer(timeout, solver.interrupt)
        timer.start()
        try:
            verdict = solver.solve_limited(expect_interrupt=True)
        finally:
            timer.cancel()
            timer.join()
        out = {"samples": len(word), "word": word}
        if verdict is None:
            out["status"] = "unknown"
        elif verdict:
            model = set(solver.get_model())
            initial = "".join(str(int(i in model)) for i in range(1, 2 * len(word)))
            seed = sum(int(b) << i for i, b in enumerate(initial))
            assert numeric_rho(seed, len(word)) == word
            out.update(status="finite_sat", initial_row=initial, numeric_replay=True)
        else:
            directory = HERE / "certificates"
            directory.mkdir(exist_ok=True)
            cnf, proof = directory / f"{stem}.cnf", directory / f"{stem}.drup"
            cnf.write_text(
                f"p cnf {variables} {len(clauses)}\n"
                + "".join(" ".join(map(str, c)) + " 0\n" for c in clauses)
            )
            proof.write_text("\n".join(solver.get_proof()) + "\n")
            checked = subprocess.run(
                [str(checker), str(cnf), str(proof)],
                capture_output=True,
                text=True,
                timeout=60,
                check=False,
            )
            assert checked.returncode == 0 and "s VERIFIED" in checked.stdout
            out.update(
                status="certified_unsat",
                proof_checked=True,
                files={
                    str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in (cnf, proof)
                },
                independent_z3=independent_z3(word, round(1000 * timeout)),
            )
            assert out["independent_z3"] != "sat"
        return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--width", type=int, required=True)
    parser.add_argument("--timeout", type=float, default=2)
    parser.add_argument("--checker", type=Path, required=True)
    parser.add_argument("--input", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--samples", type=int, nargs="+", default=[32, 64, 128])
    args = parser.parse_args()
    source = args.input or HERE / f"results-w{args.width}.json"
    target = args.output or HERE / f"cones-w{args.width}.json"
    cycles = json.loads(source.read_text())["representative_gap_cycles"]
    positives = {}
    for gaps, T, V in (
        ((1,), 4, "1100"),
        ((2,), 6, "110100"),
        ((4,), 10, "1101000100"),
        ((1, 4), 14, "11001101000100"),
    ):
        N, cols = build_torus(word_to_int("01" * (T // 2)), word_to_int(V), T, 30)
        assert verify_torus(cols, N, T, 30)[0]
        positives[gaps] = {
            "N": N,
            "T": T,
            "col1": col_word(cols, N, T, 1),
            "forward_rule_verified": True,
        }
    out = {
        "width": args.width,
        "per_query_timeout_seconds": args.timeout,
        "max_samples": max(args.samples),
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "checker_sha256": hashlib.sha256(args.checker.read_bytes()).hexdigest(),
        "catalogue_is_not_all_cycles": True,
        "cycles": [],
    }
    for index, gaps in enumerate(cycles):
        rho = "".join("0" * g + "1" for g in gaps)
        record = {"gaps": gaps, "rho_period": len(rho), "queries": []}
        if tuple(gaps) in positives:
            record.update(status="known_full_torus", torus=positives[tuple(gaps)])
        else:
            for n in args.samples:
                q = query(
                    repeat(rho, n),
                    f"{target.stem}-cycle{index}-n{n}",
                    args.timeout,
                    args.checker.resolve(),
                )
                record["queries"].append(q)
                if q["status"] == "certified_unsat":
                    break
            record["status"] = (
                "excluded"
                if record["queries"][-1]["status"] == "certified_unsat"
                else "unresolved"
            )
        out["cycles"].append(record)
        target.write_text(json.dumps(out, indent=2) + "\n")
        print(
            json.dumps(
                {
                    "width": args.width,
                    "index": index,
                    "gaps": gaps,
                    "status": record["status"],
                }
            ),
            flush=True,
        )


if __name__ == "__main__":
    main()
