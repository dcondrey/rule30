"""Independently verify the exact final source21 refinement formula."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from plateau_unit_row import HERE, INPUT_WIDTH, SOURCE, PlateauEncoding, check_base


def verify() -> dict:
    decision = json.loads((HERE / "plateau-unit-row-decision.json").read_text())
    assert decision["satisfiable"] is False
    assert decision["input_width"] == INPUT_WIDTH and decision["source"] == SOURCE
    order = decision["world_order"]
    assert order[:2] == [None, 1]
    encoding = PlateauEncoding()
    fixture = check_base(encoding)
    for removed in order[2:]:
        encoding.add_world(removed)
    assert (encoding.variables, len(encoding.clauses)) == (decision["variables"], decision["clauses"])
    formula = HERE / "plateau-unit-row-formula.cnf"
    encoding.write_cnf(formula)
    formula_hash = hashlib.sha256(formula.read_bytes()).hexdigest()
    assert formula_hash == decision["formula_sha256"]
    proof = HERE / "plateau-unit-row-proof.drat"
    proof_hash = hashlib.sha256(proof.read_bytes()).hexdigest()
    assert proof_hash == decision["proof_sha256"]
    pinned = json.loads((HERE.parent / "family-seam" / "toolchain.json").read_text())["drat_trim"]
    log = HERE / "plateau-unit-row-drat-check.log"
    with TemporaryDirectory(prefix="rule30-plateau-checker-") as directory:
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
              "input_width": INPUT_WIDTH, "source": SOURCE, "world_order": order,
              "variables": encoding.variables, "clauses": len(encoding.clauses),
              "formula_sha256": formula_hash, "proof_sha256": proof_hash,
              "fixture": fixture, "checker": pinned, "checker_source_sha256": source_hash,
              "checker_exit_code": checked.returncode, "verdict": "s VERIFIED",
              "scope": "no source21 empty deletion row among finite head01 supersets of33674"}
    (HERE / "plateau-unit-row-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    print(json.dumps(verify()), flush=True)
