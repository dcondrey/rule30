"""Reconstruct and independently check the registered two-ordinal formula."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from two_ordinal_cover import (ENDPOINT, HERE, INPUT_WIDTH, LAST_ENDPOINT, PREFIX,
                               build, fixtures, require_failure)


def verify() -> dict:
    decision = json.loads((HERE / f"{PREFIX}-decision.json").read_text())
    assert decision["satisfiable"] is False
    assert decision["input_width"] == INPUT_WIDTH and decision["horizon"] == ENDPOINT
    assert decision["last_selected_endpoint"] == LAST_ENDPOINT
    assert decision["world_order"] == [None, 1, 2, 3, 4, 5, 6]
    encoding, least = build()
    checked = fixtures(encoding, least)
    require_failure(encoding, least)
    assert (encoding.variables, len(encoding.clauses)) == (decision["variables"], decision["clauses"])
    formula, proof = HERE / f"{PREFIX}-formula.cnf", HERE / f"{PREFIX}-proof.drat"
    encoding.write_cnf(formula)
    formula_hash = hashlib.sha256(formula.read_bytes()).hexdigest()
    proof_hash = hashlib.sha256(proof.read_bytes()).hexdigest()
    assert formula_hash == decision["formula_sha256"] and proof_hash == decision["proof_sha256"]
    pinned = json.loads((HERE.parent / "family-seam" / "toolchain.json").read_text())["drat_trim"]
    log = HERE / f"{PREFIX}-drat-check.log"
    with TemporaryDirectory(prefix="rule30-two-ordinal-cover-") as directory:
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
            result = subprocess.run([str(source / "drat-trim"), str(formula), str(proof)],
                                    stdout=output, stderr=subprocess.STDOUT)
    assert result.returncode == 0 and "s VERIFIED" in log.read_text()
    report = {"substance": "certified finite computation; independent DRAT verification",
              "scope": "196: two-first-original-ones cover for all finite normalized head01 inputs at sources0..20",
              "variables": encoding.variables, "clauses": len(encoding.clauses),
              "formula_sha256": formula_hash, "proof_sha256": proof_hash,
              "fixtures": checked, "checker": pinned,
              "checker_source_sha256": source_hash, "checker_exit_code": result.returncode,
              "verdict": "s VERIFIED"}
    (HERE / f"{PREFIX}-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    print(json.dumps(verify()), flush=True)
