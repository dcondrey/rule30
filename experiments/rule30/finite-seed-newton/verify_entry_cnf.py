"""Independently check the DRAT proof for the already registered entry predicate."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from entry_budget_cnf import EntryEncoding, HERE


def verify() -> dict:
    decision = json.loads((HERE / "initial-width-entry-cnf-decision.json").read_text())
    assert decision["satisfiable"] is False
    proof = HERE / "initial-width-entry-cnf-proof.drat"
    proof_hash = hashlib.sha256(proof.read_bytes()).hexdigest()
    assert proof_hash == decision["proof_sha256"]
    encoding = EntryEncoding()
    encoding.add_budget()
    assert (encoding.variables, len(encoding.clauses)) == (decision["variables"], decision["clauses"])
    formula = HERE / "initial-width-entry-cnf-formula.cnf"
    with formula.open("w") as stream:
        stream.write(f"p cnf {encoding.variables} {len(encoding.clauses)}\n")
        for clause in encoding.clauses:
            stream.write(" ".join(map(str, clause)) + " 0\n")
    pinned = json.loads((HERE.parent / "family-seam" / "toolchain.json").read_text())["drat_trim"]
    log = HERE / "initial-width-entry-cnf-drat-check.log"
    with TemporaryDirectory(prefix="rule30-entry-checker-") as directory:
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
              "input_width": 59, "horizon": 53, "full_final_width": 271,
              "variables": encoding.variables, "clauses": len(encoding.clauses),
              "formula_sha256": hashlib.sha256(formula.read_bytes()).hexdigest(),
              "proof_sha256": proof_hash, "checker": pinned,
              "checker_source_sha256": source_hash, "checker_exit_code": checked.returncode,
              "verdict": "s VERIFIED", "scope": "the registered finite entry falsifier is empty"}
    (HERE / "initial-width-entry-cnf-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    print(json.dumps(verify()), flush=True)
