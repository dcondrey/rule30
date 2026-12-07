"""Independently verify the complete one-buffer source21 head exclusion."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from one_buffer_head import INPUT_WIDTH, PREFIX, TABLE, build, check_fixture
from plateau_unit_row import HERE, SOURCE
from verify_one_buffer_plateau import check_default_formula


def verify() -> dict:
    decision = json.loads((HERE / f"{PREFIX}-decision.json").read_text())
    assert decision["satisfiable"] is False
    assert decision["input_width"] == INPUT_WIDTH and decision["source"] == SOURCE
    assert hashlib.sha256(TABLE.read_bytes()).hexdigest() == decision["table_sha256"]
    default_hash = check_default_formula()
    encoding, zero_flags, _ = build()
    fixture = check_fixture(encoding, zero_flags)
    encoding.clause(encoding.world_units[1])
    assert (encoding.variables, len(encoding.clauses)) == (decision["variables"], decision["clauses"])
    formula, proof = HERE / f"{PREFIX}-formula.cnf", HERE / f"{PREFIX}-proof.drat"
    encoding.write_cnf(formula)
    formula_hash = hashlib.sha256(formula.read_bytes()).hexdigest()
    proof_hash = hashlib.sha256(proof.read_bytes()).hexdigest()
    assert formula_hash == decision["formula_sha256"] and proof_hash == decision["proof_sha256"]
    pinned = json.loads((HERE.parent / "family-seam" / "toolchain.json").read_text())["drat_trim"]
    log = HERE / f"{PREFIX}-drat-check.log"
    with TemporaryDirectory(prefix="rule30-one-buffer-head-") as directory:
        source = Path(directory) / "source"
        with log.open("w") as output:
            subprocess.run(["git", "clone", "--quiet", pinned["repository"] + ".git", str(source)],
                           check=True, stdout=output, stderr=subprocess.STDOUT)
            subprocess.run(["git", "checkout", "--quiet", pinned["commit"]], cwd=source,
                           check=True, stdout=output, stderr=subprocess.STDOUT)
            source_hash = hashlib.sha256((source / "drat-trim.c").read_bytes()).hexdigest()
            assert source_hash == pinned["source_sha256"]
            subprocess.run(["make", "drat-trim"], cwd=source, check=True,
                           stdout=output, stderr=subprocess.STDOUT)
            checked = subprocess.run([str(source / "drat-trim"), str(formula), str(proof)],
                                     stdout=output, stderr=subprocess.STDOUT)
    assert checked.returncode == 0 and "s VERIFIED" in log.read_text(), "independent DRAT verification failed"
    report = {"substance": "certified finite computation; independent DRAT verification",
              "input_width": INPUT_WIDTH, "source": SOURCE, "fixed_body_mask": None,
              "variables": encoding.variables, "clauses": len(encoding.clauses),
              "table_sha256": decision["table_sha256"], "formula_sha256": formula_hash,
              "proof_sha256": proof_hash, "preserved_default_formula_sha256": default_hash,
              "fixture": fixture, "checker": pinned, "checker_source_sha256": source_hash,
              "checker_exit_code": checked.returncode, "verdict": "s VERIFIED",
              "scope": "every finite one-buffer F input with a critical admissible source21 unit has a head deletion neighbor"}
    (HERE / f"{PREFIX}-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    print(json.dumps(verify()), flush=True)
