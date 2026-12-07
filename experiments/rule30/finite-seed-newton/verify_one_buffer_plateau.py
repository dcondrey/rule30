"""Verify the critical one-buffer constructor and preserve the prior formula."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from one_buffer_plateau import BASE_MASK, INPUT_WIDTH, PREFIX, ZERO_POSITIONS
from plateau_unit_row import HERE, SOURCE, PlateauEncoding, check_base


def check_default_formula() -> str:
    previous = json.loads((HERE / "plateau-unit-row-decision.json").read_text())
    encoding = PlateauEncoding()
    for removed in previous["world_order"][2:]:
        encoding.add_world(removed)
    with TemporaryDirectory(prefix="rule30-plateau-default-") as directory:
        path = Path(directory) / "formula.cnf"
        encoding.write_cnf(path)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
    assert digest == previous["formula_sha256"]
    assert hashlib.sha256((HERE / "plateau-unit-row-proof.drat").read_bytes()).hexdigest() == previous["proof_sha256"]
    return digest


def verify() -> dict:
    decision = json.loads((HERE / f"{PREFIX}-decision.json").read_text())
    assert decision["satisfiable"] is False
    assert decision["input_width"] == INPUT_WIDTH and decision["source"] == SOURCE
    assert decision["base_mask"] == BASE_MASK and decision["zero_positions"] == list(ZERO_POSITIONS)
    assert decision["world_order"][:2] == [None, 1]
    default_hash = check_default_formula()
    fixture = check_base(PlateauEncoding(INPUT_WIDTH))
    encoding = PlateauEncoding(INPUT_WIDTH, BASE_MASK, ZERO_POSITIONS)
    for removed in decision["world_order"][2:]:
        encoding.add_world(removed)
    assert (encoding.variables, len(encoding.clauses)) == (decision["variables"], decision["clauses"])
    formula = HERE / f"{PREFIX}-formula.cnf"
    encoding.write_cnf(formula)
    formula_hash = hashlib.sha256(formula.read_bytes()).hexdigest()
    assert formula_hash == decision["formula_sha256"]
    proof = HERE / f"{PREFIX}-proof.drat"
    proof_hash = hashlib.sha256(proof.read_bytes()).hexdigest()
    assert proof_hash == decision["proof_sha256"]
    pinned = json.loads((HERE.parent / "family-seam" / "toolchain.json").read_text())["drat_trim"]
    log = HERE / f"{PREFIX}-drat-check.log"
    with TemporaryDirectory(prefix="rule30-one-buffer-checker-") as directory:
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
              "input_width": INPUT_WIDTH, "source": SOURCE, "base_mask": BASE_MASK,
              "zero_positions": list(ZERO_POSITIONS), "world_order": decision["world_order"],
              "variables": encoding.variables, "clauses": len(encoding.clauses),
              "formula_sha256": formula_hash, "proof_sha256": proof_hash,
              "preserved_default_formula_sha256": default_hash,
              "fixture": fixture, "checker": pinned, "checker_source_sha256": source_hash,
              "checker_exit_code": checked.returncode, "verdict": "s VERIFIED",
              "scope": "the registered one-buffer source21 empty-row constructor is empty"}
    (HERE / f"{PREFIX}-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    print(json.dumps(verify()), flush=True)
