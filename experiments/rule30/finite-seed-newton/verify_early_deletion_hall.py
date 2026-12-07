"""Check the registered early Hall formula and proof with the pinned DRAT checker."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from early_deletion_hall import EarlyHallEncoding, HERE, INPUT_WIDTH


def verify(artifact_prefix: str = "early-deletion-hall", input_width: int = INPUT_WIDTH,
           max_initial_relays: int = 0) -> dict:
    decision = json.loads((HERE / f"{artifact_prefix}-decision.json").read_text())
    assert decision["satisfiable"] is False
    proof = HERE / f"{artifact_prefix}-proof.drat"
    proof_hash = hashlib.sha256(proof.read_bytes()).hexdigest()
    assert proof_hash == decision["proof_sha256"]
    encoding = EarlyHallEncoding(input_width, max_initial_relays)
    encoding.add_deficiency()
    assert (encoding.variables, len(encoding.clauses)) == (decision["variables"], decision["clauses"])
    formula = HERE / f"{artifact_prefix}-formula.cnf"
    encoding.write_cnf(formula)
    formula_hash = hashlib.sha256(formula.read_bytes()).hexdigest()
    assert formula_hash == decision["formula_sha256"]
    pinned = json.loads((HERE.parent / "family-seam" / "toolchain.json").read_text())["drat_trim"]
    log = HERE / f"{artifact_prefix}-drat-check.log"
    with TemporaryDirectory(prefix="rule30-early-hall-checker-") as directory:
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
    verdict = log.read_text()
    assert checked.returncode == 0 and "s VERIFIED" in verdict, "independent DRAT verification failed; inspect log"
    report = {"substance": "certified finite computation; independent DRAT verification",
              "input_width": input_width, "max_initial_relays": max_initial_relays,
              "sources": [0, 1, 2], "full_final_width": input_width + 40,
              "variables": encoding.variables, "clauses": len(encoding.clauses),
              "formula_sha256": formula_hash, "proof_sha256": proof_hash,
              "checker": pinned, "checker_source_sha256": source_hash,
              "checker_exit_code": checked.returncode, "verdict": "s VERIFIED",
              "scope": "the registered early Hall formula is empty; finite-tail coverage is proved separately"}
    (HERE / f"{artifact_prefix}-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    print(json.dumps(verify()), flush=True)
