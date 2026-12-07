"""Certify the uniform c=011 sampled-zero recurrence bound.

Finite certificate: 10 1^58 is forbidden, whereas 10 1^57 is feasible.
Together with the symbolic prohibition of 100, every zero following a one
forces infinitely many later zeros, with at most 57 intervening ones.
The universal conclusion is shift application of these two finite factors,
not extrapolation of cone sizes.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess

from fibonacci_gap_cones import HERE, query
from verify_general_cones import z3_query
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'r1-isolated-column'))
from drat_trim import drat_trim


def main() -> None:
    word = "10" + "1" * 58
    directory = HERE / "zero-recurrence-011-certificates"
    directory.mkdir(exist_ok=True)
    predecessor = query("011", word[:-1], 30, 60)
    assert predecessor["sat"] is True
    solved = query("011", word, 30, 60, proof=True)
    assert isinstance(solved, tuple), solved
    data, clauses, proof = solved
    cnf = directory / "10-ones58.cnf"
    drup = directory / "10-ones58.drup"
    log = directory / "10-ones58.drat-trim.log"
    cnf.write_text(f"p cnf {data['variables']} {len(clauses)}\n" + "".join(" ".join(map(str, clause)) + " 0\n" for clause in clauses))
    drup.write_text("\n".join(proof) + "\n")
    checked = subprocess.run(
        [drat_trim(), str(cnf), str(drup)],
        capture_output=True, text=True, timeout=60,
    )
    log.write_text(checked.stdout + checked.stderr)
    assert checked.returncode == 0 and "s VERIFIED" in checked.stdout
    assert z3_query(word) == "unsat"
    assert z3_query(word[:-1]) == "sat"
    control = query("011", word, 90, 60)
    assert control["sat"] is True
    result = {
        "evidence": "U/C",
        "drive": "011",
        "forbidden_word": word,
        "factor_samples": len(word),
        "following_ones": 58,
        "maximum_subsequent_ones_run_after_a_10": 57,
        "certificate": data,
        "predecessor": predecessor,
        "proof_verified_by_drat_trim": True,
        "independent_z3_unsat": True,
        "independent_z3_predecessor_sat": True,
        "rule90_control": control,
        "files": {
            str(path.relative_to(HERE)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (cnf, drup, log)
        },
        "scope": "Uniform exclusion of this finite factor and its shift consequences only; no claim of R1 or P1.",
    }
    output = HERE / "zero-recurrence-011.json"
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
