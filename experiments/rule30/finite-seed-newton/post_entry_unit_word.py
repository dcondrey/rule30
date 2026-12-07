"""Numbered refutation of the registered post-entry unit-restoration word."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from first_fresh_key import RUPChecker, check_proof
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent
DEBTS = (0, 1, 0, 0, 1, 1, 1, 1, 1, 1, 1, 2)
INPUT_WIDTH = 72
PROOF = HERE / "post-entry-unit-word-proof.drat"
CERTIFICATE = HERE / "post-entry-unit-word-certificate.json"


def verify_precondition() -> dict:
    from defect_rank import assemble, normalize
    from relay_debt import debt_orbit
    from verify import numbered_rows
    from zero_suffix import stopping_witness

    seed = 114826
    orbit = debt_orbit(seed, 100)
    stop = next((k for k, (d, v) in enumerate(orbit)
                 if d < 0 or v & 16383 in cap_states()), None)
    horizon = 100 if stop is None else stop
    observed = list(orbit[:horizon + 1])
    assert tuple(d for d, _ in observed[:11]) == DEBTS[:-1]
    assert all(v & 16383 not in cap_states() for _, v in observed[:11])
    numbered = []
    for time, row in enumerate(numbered_rows(assemble(2, seed), 4 * horizon, DRIVE)):
        if time % 4:
            continue
        layers, core = normalize(sum(bit << j for j, bit in enumerate(row)))
        numbered.append((layers - 2, core))
    assert numbered == observed
    raw = stopping_witness(seed, 101)
    return {"substance": "certified finite replay", "seed": seed, "sigma": 0,
            "minimum_status": "producer minimum for the ten-block precondition",
            "orbit": [list(state) for state in observed], "first_exit": stop,
            "exit_kind": None if stop is None else "negative" if observed[-1][0] < 0 else "X",
            "raw_checker": {"kind": raw.kind, "block": raw.block},
            "historical_cone_bits": max(18 + 7 * d + 4 * k
                                         for k, (d, _) in enumerate(observed))}


def numbered_formula() -> tuple[int, list[tuple[int, ...]]]:
    variables = INPUT_WIDTH
    row = list(range(1, INPUT_WIDTH + 1))
    clauses = []
    microsteps = 4 * (len(DEBTS) - 1)
    for time in range(microsteps + 1):
        if time % 4 == 0:
            block = time // 4
            debt = DEBTS[block]
            relays = sum(2 << (7 * j) for j in range(debt))
            for j in range(7 * debt):
                clauses.append((row[j] if relays >> j & 1 else -row[j],))
            core = row[7 * debt:]
            clauses.append(tuple(-core[j] if 2 >> j & 1 else core[j]
                                 for j in range(7)))
            for cap in sorted(cap_states()):
                clauses.append(tuple(-core[j] if cap >> j & 1 else core[j]
                                     for j in range(14)))
            if time < microsteps:
                clauses.extend(((-row[0],), (row[1],)))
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
    assert len(row) == 116
    return variables, clauses


def finish_refutation(variables: int, clauses: list[tuple[int, ...]]) -> None:
    lines = [line[2:] if line.startswith("i ") else line
             for line in PROOF.read_text().splitlines()]
    assert lines[-1] == "0"
    checker = RUPChecker(variables, clauses)
    for index, line in enumerate(lines[:-1], 1):
        fields = line.split()
        if fields[0] in ("i", "d"):
            continue
        clause = tuple(map(int, fields[:-1]))
        assert checker.proves(clause), f"producer clause at line {index} lacks a RUP derivation"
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
    import z3

    variables, clauses = numbered_formula()
    with TemporaryDirectory(prefix="rule30-post-entry-word-") as directory:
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
        print(f"numbered post-entry unit word: {decision}", flush=True)
        if decision != z3.unsat:
            raise AssertionError("numbered formula did not refute the registered word")
        del solver
    order = [mapping[j] for j in range(1, variables + 1)]
    renamed = [tuple((1 if x > 0 else -1) * order[abs(x) - 1] for x in c) for c in clauses]
    finish_refutation(variables, renamed)
    additions = check_proof(variables, renamed, PROOF)
    report = {"substance": "certified finite computation", "debts": list(DEBTS),
              "input_width": INPUT_WIDTH, "full_final_width": 116, "microsteps": 44,
              "variables": variables, "clauses": len(clauses),
              "checked_RUP_additions": additions, "literal_map": order,
              "proof_sha256": hashlib.sha256(PROOF.read_bytes()).hexdigest()}
    CERTIFICATE.write_text(json.dumps(report, indent=2) + "\n")
    return report


def verify() -> dict:
    saved = json.loads(CERTIFICATE.read_text())
    assert saved["debts"] == list(DEBTS)
    assert saved["proof_sha256"] == hashlib.sha256(PROOF.read_bytes()).hexdigest()
    assert (saved["input_width"], saved["full_final_width"], saved["microsteps"]) == (72, 116, 44)
    variables, clauses = numbered_formula()
    order = saved["literal_map"]
    assert sorted(order) == list(range(1, variables + 1))
    renamed = [tuple((1 if x > 0 else -1) * order[abs(x) - 1] for x in c) for c in clauses]
    additions = check_proof(variables, renamed, PROOF)
    assert additions == saved["checked_RUP_additions"]
    assert variables == saved["variables"] and len(clauses) == saved["clauses"]
    return {key: saved[key] for key in ("variables", "clauses", "checked_RUP_additions")}


if __name__ == "__main__":
    if sys.argv[1:] == ["--witness"]:
        report = verify_precondition()
        (HERE / "post-entry-unit-precondition.json").write_text(json.dumps(report, indent=2) + "\n")
    else:
        report = produce() if sys.argv[1:] == ["--produce"] else verify()
    print(json.dumps({key: value for key, value in report.items() if key != "literal_map"}))
