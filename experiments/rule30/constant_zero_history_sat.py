"""Exact guarded Z CNF and independently checked UNSAT certificate.

The saved instance is C_41(0**22)=empty.  This is a finite zero-count
certificate, not a cumulative information inequality or mortality theorem.
Default verification needs only the standard library and the frozen oracle.
"""
from __future__ import annotations

import argparse
import hashlib
from itertools import product
import json
from pathlib import Path
import signal
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "p1-period2-invariant"))
from verify_drup import check_proof, parse_dimacs
from aperiodic_mortality_audit import load_oracle, oracle_step

PROOFS = HERE / "constant-zero-history-sat"
CNF = PROOFS / "r41-n22.cnf"
PROOF = PROOFS / "r41-n22.drup"
OUTPUT = HERE / "constant-zero-history-sat.json"


class Encoder:
    """Literal 1 is fixed false; literal -1 is consequently true."""

    def __init__(self):
        self.top = 1
        self.clauses = [[-1]]
        self.operations = []

    def fresh(self):
        self.top += 1
        return self.top

    def either(self, a, b):
        if a == -1 or b == -1:
            return -1
        if a == 1:
            return b
        if b == 1 or a == b:
            return a
        if a == -b:
            return -1
        c = self.fresh()
        self.clauses.extend(([-a, c], [-b, c], [a, b, -c]))
        self.operations.append((c, "or", a, b))
        return c

    def xor(self, a, b):
        if a == 1:
            return b
        if b == 1:
            return a
        if a == -1:
            return -b
        if b == -1:
            return -a
        if a == b:
            return 1
        if a == -b:
            return -1
        c = self.fresh()
        self.clauses.extend(([-a, -b, -c], [a, b, -c],
                             [a, -b, c], [-a, b, c]))
        self.operations.append((c, "xor", a, b))
        return c


def encode(r, tape):
    """SAT iff some original legal length-r word emits this complete tape.

    Every introduced gate has a unique output for its input literals.
    Each chronological layer uses the full preceding layer plus its actual
    birth symbol; both terminal bits are pinned to that layer's scalar.
    """
    assert r >= 1 and set(tape) <= {"0", "1"}
    e = Encoder()
    word = [(e.fresh(), e.fresh()) for _ in range(r)]
    initial = tuple(word)
    e.clauses.append([word[0][0]])
    for scalar in map(int, tape):
        u = v = previous = 1
        output = []
        for a, b in word:
            v = e.xor(v, e.either(previous, b))
            u = e.xor(u, e.either(v, a))
            output.append((u, v))
            previous = a
        e.clauses.extend(([u if scalar else -u],
                          [v if scalar else -v]))
        word = output + [(-1, -1 if scalar == 0 else 1)]
    return e, initial


def dimacs(e):
    return (f"p cnf {e.top} {len(e.clauses)}\n" +
            "\n".join(" ".join(map(str, c)) + " 0" for c in e.clauses) + "\n")


def evaluate(e, initial, word):
    values = {1: False}
    for (a, b), x in zip(initial, word):
        values[a], values[b] = bool(x >> 1), bool(x & 1)
    def value(lit):
        return values[abs(lit)] == (lit > 0)
    for c, operation, a, b in e.operations:
        av, bv = value(a), value(b)
        values[c] = av or bv if operation == "or" else av != bv
    return all(any(value(lit) for lit in clause) for clause in e.clauses)


def gate_controls():
    """Every signed/constant input combination and every candidate output."""
    checked = 0
    for operation in ("or", "xor"):
        for a, b in product((1, -1, 2, -2, 3, -3), repeat=2):
            for av, bv in product((False, True), repeat=2):
                e = Encoder()
                assert (e.fresh(), e.fresh()) == (2, 3)
                c = e.either(a, b) if operation == "or" else e.xor(a, b)
                for cv in ((False, True) if e.top == 4 else (False,)):
                    values = {1: False, 2: av, 3: bv, 4: cv}
                    value = lambda lit: values[abs(lit)] == (lit > 0)
                    expect = value(a) or value(b) if operation == "or" else value(a) != value(b)
                    valid = all(any(value(lit) for lit in clause) for clause in e.clauses)
                    assert valid == (value(c) == expect)
                    checked += 1
    return checked


def oracle_controls():
    """Directed new-encoder controls, not an original-frontier census."""
    oracle = load_oracle()
    words = ("2", "3", "32", "30", "320", "300", "3011", "3030",
             "210123", "201200", "303000000", "3210202130")
    records = []
    for original in words:
        initial_word = tuple(map(int, original))
        for bits in product("01", repeat=3):
            tape = "".join(bits)
            word, expected = initial_word, True
            for scalar in map(int, tape):
                answer = oracle_step(word, oracle)
                if answer is None or answer[1] != scalar:
                    expected = False
                    break
                word = answer[0]
            e, initial = encode(len(initial_word), tape)
            assert evaluate(e, initial, initial_word) == expected
            records.append({"original": original, "tape": tape,
                            "cnf_accepts_iff_frozen_oracle_accepts": True,
                            "accepted": expected})
    return records


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=int, default=20)
    args = parser.parse_args()
    if not 1 <= args.seconds <= 20:
        raise ValueError("require a time cap between 1 and 20 seconds")
    signal.signal(signal.SIGALRM, lambda *_: (_ for _ in ()).throw(TimeoutError("verification time cap")))
    signal.alarm(args.seconds)
    started = time.monotonic()
    gates = gate_controls()
    controls = oracle_controls()
    e, _ = encode(41, "0" * 22)
    assert CNF.read_text() == dimacs(e), "saved CNF differs from the exact guarded encoder"
    verification = check_proof(parse_dimacs(CNF), PROOF.read_text().splitlines())
    result = {
        "schema": "rule30.constant-zero-history-sat.v1",
        "complete": True,
        "scope": "Finite exact original-ancestry emptiness certificate; no all-length mortality claim",
        "r": 41, "tape": "0" * 22, "D": 21,
        "exact_original_ancestor_count": 0,
        "variables": e.top, "clauses": len(e.clauses),
        "gate_truth_table_controls": gates,
        "frozen_oracle_controls": controls,
        "proof": {"producer": "PySAT Glucose4", "lines": len(PROOF.read_text().splitlines()),
                  "independent_rup_check": verification},
        "excluded_discovery_result": {
            "producer": "PySAT CaDiCaL195",
            "status": "UNSAT result not used as a certificate",
            "reason": "its exported proof failed the final-empty-clause RUP check, including an independent final unit-propagation check",
        },
        "source_hashes": {str(p.relative_to(HERE)): sha(p) for p in
                          (Path(__file__).resolve(), HERE / "aperiodic_mortality_audit.py",
                           HERE / "p1-period2-invariant" / "verify_drup.py",
                           HERE / "panel" / "cert33.py", CNF, PROOF)},
        "elapsed_seconds": time.monotonic() - started,
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: result[k] for k in ("complete", "r", "tape", "exact_original_ancestor_count", "variables", "clauses", "elapsed_seconds")}))


if __name__ == "__main__":
    main()
