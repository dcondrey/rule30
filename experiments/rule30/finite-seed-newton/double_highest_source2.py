"""Decide the complete highest-deletion counter predicate at source2."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from pysat.solvers import Cadical153

from defect_rank import normalize
from entry_budget_cnf import extract_proof
from post_control_exit_budget import first_exit
from retained_double_family import proper_status
from support_charge_sat import Encoding
from unit_deletion_signature import independent
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent
PREFIX = "double-highest-source2"
WIDTH, SOURCE, ENDPOINT, SHIELD = 64, 2, 3, 4


class DoubleEncoding(Encoding):
    def __init__(self) -> None:
        self.variables = 0
        self.clauses = []
        self.initial = [self.new() for _ in range(WIDTH)]
        self.highest = [self.new() for _ in range(WIDTH)]
        self.counter = self.new()
        self.clause(-self.initial[0])
        self.clause(self.initial[1])
        self.clause(*self.highest)
        for s, chosen in enumerate(self.highest):
            self.clause(-chosen, self.initial[s])
            for t in range(s + 1, WIDTH):
                self.clause(-chosen, -self.initial[t])
                self.clause(-chosen, -self.highest[t])
        erased = [self.conjunction([bit, -chosen]) for bit, chosen in zip(self.initial, self.highest)]
        self.world_rows = []
        self.world_exact = []
        self.world_prefixes = []
        for initial in (self.initial, erased):
            row = [j % 7 == 1 for j in range(7 * SHIELD)] + list(initial)
            rows, exacts, all_prefixes = [], [], []
            for time in range(4 * ENDPOINT + 1):
                if time % 4 == 0:
                    rows.append(tuple(row))
                    maximum = (len(row) + 5) // 7
                    prefixes = [True]
                    for layer in range(maximum):
                        relay = self.conjunction([self.at(row, 7 * layer + j) if j == 1
                                                  else self.neg(self.at(row, 7 * layer + j))
                                                  for j in range(7)])
                        prefixes.append(self.conjunction([prefixes[-1], relay]))
                    prefixes.append(False)
                    exacts.append([self.conjunction([prefixes[m], self.neg(prefixes[m + 1])])
                                   for m in range(maximum + 1)])
                    all_prefixes.append(prefixes)
                if time == 4 * ENDPOINT:
                    break
                successor = []
                for j in range(len(row) + 1):
                    inputs = [bool(DRIVE[time % 4]) if j == 0 else row[j - 1],
                              self.at(row, j), self.at(row, j + 1)]
                    output = self.new()
                    successor.append(output)
                    for assignment in range(8):
                        bits = (assignment >> 2, assignment >> 1 & 1, assignment & 1)
                        clause = [self.neg(v) if bit else v for v, bit in zip(inputs, bits)]
                        self.clause(*clause, output if 30 >> assignment & 1 else -output)
                row = successor
            self.world_rows.append(rows)
            self.world_exact.append(exacts)
            self.world_prefixes.append(all_prefixes)
        caps = sorted(cap_states())
        for k, row in enumerate(self.world_rows[0]):
            self.clause(self.world_prefixes[0][k][SHIELD])
            for m, exact in enumerate(self.world_exact[0][k]):
                for cap in caps:
                    mismatch = [self.neg(self.at(row, 7 * m + j)) if cap >> j & 1
                                else self.at(row, 7 * m + j) for j in range(14)]
                    self.clause(self.neg(exact), *mismatch)
        self.clause(self.disjunction(self.world_exact[0][0][SHIELD:SHIELD + 3]))
        before, after = self.world_exact[0][SOURCE:ENDPOINT + 1]
        doubles = [self.conjunction([literal, after[m + 2]])
                   for m, literal in enumerate(before) if m + 2 < len(after)]
        self.clause(self.disjunction(doubles))
        chosen_time = [self.new() for _ in range(SOURCE + 1)]
        self.clause(*chosen_time)
        for t, chosen in enumerate(chosen_time):
            for other in chosen_time[t + 1:]:
                self.clause(-chosen, -other)
        negative = self.new()
        cap_bits = [self.new() for _ in range(14)]
        for word in range(1 << 14):
            if word not in caps:
                self.clause(*[-bit if word >> j & 1 else bit for j, bit in enumerate(cap_bits)])
        for t, chosen in enumerate(chosen_time):
            self.clause(-self.counter, -chosen, -negative,
                        self.neg(self.world_prefixes[1][t][SHIELD]))
            for m, exact in enumerate(self.world_exact[1][t]):
                for j, cap_bit in enumerate(cap_bits):
                    value = self.at(self.world_rows[1][t], 7 * m + j)
                    self.clause(-self.counter, -chosen, negative, self.neg(exact), self.neg(value), cap_bit)
                    self.clause(-self.counter, -chosen, negative, self.neg(exact), value, -cap_bit)

    def disjunction(self, literals: list) -> int | bool:
        return self.neg(self.conjunction([self.neg(v) for v in literals]))

    def write(self, path: Path) -> None:
        with path.open("w") as output:
            output.write(f"p cnf {self.variables} {len(self.clauses)}\n")
            for clause in self.clauses:
                output.write(" ".join(map(str, clause)) + " 0\n")


def truth(literal: int | bool, model: set[int]) -> bool:
    return literal if type(literal) is bool else literal in model


def fixture_check(encoding: DoubleEncoding) -> list[dict]:
    reports = []
    with Cadical153(bootstrap_with=encoding.clauses) as solver:
        for row in (9626, 336507429606):
            assumptions = [bit if row >> j & 1 else -bit for j, bit in enumerate(encoding.initial)]
            assert solver.solve(assumptions=[*assumptions, -encoding.counter])
            model = set(solver.get_model())
            erased = row ^ (1 << (row.bit_length() - 1))
            for world, source in enumerate((row, erased)):
                actual = independent(source, ENDPOINT)
                for k, exact in enumerate(encoding.world_exact[world]):
                    counts = [m for m, literal in enumerate(exact) if truth(literal, model)]
                    assert counts == [SHIELD + actual[k][0]]
                    observed = sum(truth(bit, model) << j for j, bit in enumerate(encoding.world_rows[world][k]))
                    from defect_rank import assemble
                    assert observed == assemble(SHIELD + actual[k][0], actual[k][1])
            stopped = first_exit(independent(erased, SOURCE))
            assert solver.solve(assumptions=[*assumptions, encoding.counter]) == (stopped is not None)
            reports.append({"row": str(row), "erased": str(erased), "erased_first_exit_through2": stopped})
    return reports


def main() -> None:
    encoding = DoubleEncoding()
    checked = fixture_check(encoding)
    encoding.clause(encoding.counter)
    formula = HERE / f"{PREFIX}-formula.cnf"
    encoding.write(formula)
    print(json.dumps({"status": "deciding", "variables": encoding.variables,
                      "clauses": len(encoding.clauses), "fixtures": checked}), flush=True)
    with Cadical153(bootstrap_with=encoding.clauses, with_proof=True) as solver:
        sat = solver.solve()
        if sat:
            fixed = []
            for bit in reversed(encoding.initial):
                possible_zero = solver.solve(assumptions=[*fixed, -bit])
                fixed.append(-bit if possible_zero else bit)
            assert solver.solve(assumptions=fixed)
            model = set(solver.get_model())
            row = sum(1 << j for j, bit in enumerate(encoding.initial) if bit in model)
            erased = row ^ (1 << (row.bit_length() - 1))
            actual = independent(row, 100)
            probe = independent(erased, SOURCE)
            assert normalize(row)[0] <= 2 and first_exit(actual[:ENDPOINT + 1]) is None
            assert actual[3][0] - actual[2][0] == 2 and first_exit(probe) is not None
            stopped = first_exit(actual)
            report = {"substance": "certified finite234 counter at source2; least registered formula row",
                      "satisfiable": True, "row": str(row), "sigma": normalize(row)[0],
                      "erased_row": str(erased), "erased_sigma": normalize(erased)[0],
                      "erased_first_exit": first_exit(probe), "unrestricted": proper_status(row, SOURCE),
                      "first_game_exit": stopped,
                      "exit_kind": None if stopped is None else ("negative" if actual[stopped][0] < 0 else "X"),
                      "original_states": [[d, str(v)] for d, v in actual[:None if stopped is None else stopped + 1]],
                      "erased_states": [[d, str(v)] for d, v in probe], "fixtures": checked}
        else:
            proof = HERE / f"{PREFIX}-proof.drat"
            proof.write_text("\n".join(extract_proof(solver)) + "\n")
            report = {"substance": "producer UNSAT; independent proof check required",
                      "satisfiable": False, "variables": encoding.variables, "clauses": len(encoding.clauses),
                      "formula_sha256": hashlib.sha256(formula.read_bytes()).hexdigest(),
                      "proof_sha256": hashlib.sha256(proof.read_bytes()).hexdigest(), "fixtures": checked}
    (HERE / f"{PREFIX}-decision.json").write_text(json.dumps(report, indent=2) + "\n")
    if not report["satisfiable"]:
        pinned = json.loads((HERE.parent / "family-seam" / "toolchain.json").read_text())["drat_trim"]
        log = HERE / f"{PREFIX}-drat-check.log"
        with TemporaryDirectory(prefix="rule30-double-highest-") as directory:
            source = Path(directory) / "source"
            with log.open("w") as output:
                subprocess.run(["git", "clone", "--quiet", pinned["repository"] + ".git", str(source)],
                               check=True, stdout=output, stderr=subprocess.STDOUT)
                subprocess.run(["git", "checkout", "--quiet", pinned["commit"]], cwd=source,
                               check=True, stdout=output, stderr=subprocess.STDOUT)
                source_hash = hashlib.sha256((source / "drat-trim.c").read_bytes()).hexdigest()
                assert source_hash == pinned["source_sha256"]
                subprocess.run(["make", "drat-trim"], cwd=source, check=True, stdout=output, stderr=subprocess.STDOUT)
                verdict = subprocess.run([str(source / "drat-trim"), str(formula), str(proof)],
                                         stdout=output, stderr=subprocess.STDOUT)
        assert verdict.returncode == 0 and "s VERIFIED" in log.read_text()
        report.update(substance="certified finite UNSAT; coverage proved in RESULTS.md176",
                      checker_exit_code=verdict.returncode, checker=pinned, checker_source_sha256=source_hash)
        (HERE / f"{PREFIX}-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: v for k, v in report.items()
                      if k not in ("original_states", "erased_states", "unrestricted")}), flush=True)


if __name__ == "__main__":
    main()
