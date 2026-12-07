"""Reconstruct and independently check the registered early degree proof."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from early_chronological_degree import (ENDPOINT, HERE, INPUT_WIDTH, LAST_ENDPOINT,
                                        PREFIX, EarlyDegreeEncoding, add_bound,
                                        check_fixture)


def verify() -> dict:
    decision = json.loads((HERE / f"{PREFIX}-decision.json").read_text())
    assert decision["satisfiable"] is False
    assert decision["input_width"] == INPUT_WIDTH and decision["horizon"] == ENDPOINT
    assert decision["last_selected_endpoint"] == LAST_ENDPOINT
    assert decision["world_order"][:2] == [None, 1]
    encoding = EarlyDegreeEncoding()
    fixtures = check_fixture(encoding)
    edges = [encoding.conjunction([encoding.initial[1], encoding.neg(encoding.world_units[1])])]
    add_bound(encoding, edges)
    for removed in decision["world_order"][2:]:
        encoding.add_world(removed)
        edges.append(encoding.conjunction([encoding.initial[removed], encoding.neg(encoding.world_units[removed])]))
        add_bound(encoding, edges)
    assert (encoding.variables, len(encoding.clauses)) == (decision["variables"], decision["clauses"])
    formula, proof = HERE / f"{PREFIX}-formula.cnf", HERE / f"{PREFIX}-proof.drat"
    encoding.write_cnf(formula)
    formula_hash = hashlib.sha256(formula.read_bytes()).hexdigest()
    proof_hash = hashlib.sha256(proof.read_bytes()).hexdigest()
    assert formula_hash == decision["formula_sha256"] and proof_hash == decision["proof_sha256"]
    pinned = json.loads((HERE.parent / "family-seam" / "toolchain.json").read_text())["drat_trim"]
    log = HERE / f"{PREFIX}-drat-check.log"
    with TemporaryDirectory(prefix="rule30-early-chronological-degree-") as directory:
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
              "input_width": INPUT_WIDTH, "horizon": ENDPOINT,
              "last_selected_endpoint": LAST_ENDPOINT, "initial_sigma": 0,
              "world_order": decision["world_order"], "variables": encoding.variables,
              "clauses": len(encoding.clauses), "formula_sha256": formula_hash,
              "proof_sha256": proof_hash, "fixtures": fixtures,
              "checker": pinned, "checker_source_sha256": source_hash,
              "checker_exit_code": checked.returncode, "verdict": "s VERIFIED",
              "scope": "chronological degree193 for all finite normalized head01 inputs at sources0..20"}
    (HERE / f"{PREFIX}-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    print(json.dumps(verify()), flush=True)
