"""Independently refute the shared-tail word of three shortest returns."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from first_fresh_key import RUPChecker, check_proof
from three_short_returns import DEBTS
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent
INPUT_WIDTH = 49
PROOF = HERE / "short-return-word-proof.drat"
CERTIFICATE = HERE / "short-return-word-certificate.json"


def audit_switches() -> dict:
    from defect_rank import assemble, normalize
    from relay_debt import debt_orbit
    from verify import numbered_rows

    cases = []
    for raw in (138, 14730, 4454, 3814, 1154):
        sigma, core = normalize(raw)
        orbit = [(sigma + d, v) for d, v in debt_orbit(core, 100)]
        stop = next(k for k, (d, v) in enumerate(orbit)
                    if d < 0 or v & 16383 in cap_states())
        observed = orbit[:stop + 1]
        independent = []
        for time, row in enumerate(numbered_rows(assemble(2 + sigma, core), 4 * stop, DRIVE)):
            if time % 4 == 0:
                layers, v = normalize(sum(b << j for j, b in enumerate(row)))
                independent.append((layers - 2, v))
        assert independent == observed
        longest = 0
        for start in range(stop):
            length = 0
            for j in range(min(len(DEBTS), stop - start)):
                if observed[start + j][0] - observed[start][0] != DEBTS[j]:
                    break
                length += 1
            longest = max(longest, length)
        assert longest < len(DEBTS)
        cases.append({"raw_seed": raw, "sigma": sigma, "initial_core": core,
                      "orbit": [list(state) for state in observed],
                      "first_exit": stop, "longest_debt_word_prefix": longest})
    return {"substance": "certified finite computation", "cases": cases}


def numbered_formula() -> tuple[int, list[tuple[int, ...]]]:
    variables = INPUT_WIDTH
    row = list(range(1, INPUT_WIDTH + 1))
    clauses = [(-row[0],), (row[1],)]
    microsteps = 4 * (len(DEBTS) - 1)
    for time in range(microsteps + 1):
        if time % 4 == 0:
            debt = DEBTS[time // 4]
            relays = sum(2 << (7 * j) for j in range(debt))
            for j in range(7 * debt):
                clauses.append((row[j] if relays >> j & 1 else -row[j],))
            core = row[7 * debt:]
            clauses.append(tuple(-core[j] if 2 >> j & 1 else core[j] for j in range(7)))
            for cap in sorted(cap_states()):
                clauses.append(tuple(-core[j] if cap >> j & 1 else core[j] for j in range(14)))
        if time == microsteps:
            break
        successor = []
        for position in range(len(row) + 1):
            inputs = (bool(DRIVE[time % 4]) if position == 0 else row[position - 1],
                      row[position] if position < len(row) else False,
                      row[position + 1] if position + 1 < len(row) else False)
            variables += 1
            successor.append(variables)
            for assignment in range(8):
                bits = (assignment >> 2, assignment >> 1 & 1, assignment & 1)
                clause = []
                for variable, bit in zip(inputs, bits):
                    if type(variable) is bool:
                        if variable != bool(bit):
                            break
                    else:
                        clause.append(-variable if bit else variable)
                else:
                    clause.append(variables if 30 >> assignment & 1 else -variables)
                    clauses.append(tuple(clause))
        row = successor
    assert len(row) == 81
    return variables, clauses


def complete_proof(variables: int, clauses: list[tuple[int, ...]]) -> None:
    lines = [line[2:] if line.startswith("i ") else line for line in PROOF.read_text().splitlines()]
    assert lines[-1] == "0"
    checker = RUPChecker(variables, clauses)
    for index, line in enumerate(lines[:-1], 1):
        fields = line.split()
        if fields[0] == "d":
            continue
        clause = tuple(map(int, fields[:-1]))
        assert checker.proves(clause), f"unchecked clause at line {index}"
        checker.add(clause)
    additions = []
    while not checker.proves(()):
        changed = False
        fixed = set(checker.units)
        for variable in range(1, variables + 1):
            if variable in fixed or -variable in fixed:
                continue
            for literal in (variable, -variable):
                if checker.proves((literal,)):
                    checker.add((literal,))
                    additions.append(f"{literal} 0")
                    changed = True
                    break
            if checker.proves(()):
                break
        if not changed:
            raise AssertionError("missing checked final contradiction")
    PROOF.write_text("\n".join(lines[:-1] + additions + ["0"]) + "\n")


def produce() -> dict:
    variables, clauses = numbered_formula()
    if RUPChecker(variables, clauses).proves(()):
        PROOF.write_text("0\n")
        order = list(range(1, variables + 1))
    else:
        import z3

        with TemporaryDirectory(prefix="rule30-short-return-word-") as directory:
            source = Path(directory) / "formula.cnf"
            with source.open("w") as stream:
                stream.write(f"p cnf {variables} {len(clauses)}\n")
                for clause in clauses:
                    stream.write(" ".join(map(str, clause)) + " 0\n")
            solver = z3.Tactic("sat").solver()
            solver.set(**{"drat.file": str(PROOF), "drat.binary": False,
                          "elim_vars": False, "scc": False, "bce": False,
                          "abce": False, "cce": False, "probing": False})
            solver.from_file(str(source))
            mapping = {}
            for line in solver.dimacs().splitlines():
                if not line or line[0] in "cp":
                    continue
                for literal in map(int, line.split()[:-1]):
                    if abs(literal) not in mapping:
                        mapping[abs(literal)] = len(mapping) + 1
            for variable in range(1, variables + 1):
                if variable not in mapping:
                    mapping[variable] = len(mapping) + 1
            decision = solver.check()
            print(f"numbered short-return word: {decision}", flush=True)
            assert decision == z3.unsat
            del solver
        order = [mapping[j] for j in range(1, variables + 1)]
        renamed = [tuple((1 if x > 0 else -1) * order[abs(x) - 1] for x in c) for c in clauses]
        complete_proof(variables, renamed)
    renamed = [tuple((1 if x > 0 else -1) * order[abs(x) - 1] for x in c) for c in clauses]
    checked = check_proof(variables, renamed, PROOF)
    report = {"substance": "certified finite computation", "debts": list(DEBTS),
              "input_width": INPUT_WIDTH, "full_final_width": 81, "microsteps": 32,
              "variables": variables, "clauses": len(clauses),
              "checked_RUP_additions": checked, "literal_map": order,
              "proof_sha256": hashlib.sha256(PROOF.read_bytes()).hexdigest()}
    CERTIFICATE.write_text(json.dumps(report, indent=2) + "\n")
    return report


def verify() -> dict:
    saved = json.loads(CERTIFICATE.read_text())
    assert saved["debts"] == list(DEBTS)
    assert (saved["input_width"], saved["full_final_width"], saved["microsteps"]) == (49, 81, 32)
    assert saved["proof_sha256"] == hashlib.sha256(PROOF.read_bytes()).hexdigest()
    variables, clauses = numbered_formula()
    order = saved["literal_map"]
    assert sorted(order) == list(range(1, variables + 1))
    renamed = [tuple((1 if x > 0 else -1) * order[abs(x) - 1] for x in c) for c in clauses]
    checked = check_proof(variables, renamed, PROOF)
    assert (variables, len(clauses), checked) == (saved["variables"], saved["clauses"], saved["checked_RUP_additions"])
    return {key: saved[key] for key in ("variables", "clauses", "checked_RUP_additions")}


if __name__ == "__main__":
    report = produce() if sys.argv[1:] == ["--produce"] else verify()
    print(json.dumps({key: value for key, value in report.items() if key != "literal_map"}))
