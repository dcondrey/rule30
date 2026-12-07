"""Recheck and import existing cone exclusions into the avoidance product."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
RUNG = HERE.parent / "ladder-rung2"
FAMILY = HERE.parent / "family-seam"
sys.path.insert(0, str(RUNG))
from periodic_neighbor_probe import cone_cnf


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--checker", type=Path, required=True)
    args = parser.parse_args()
    jobs = []
    family = json.loads((FAMILY / "diagnostic-results.json").read_text())
    for row in family["rows"]:
        certificate = json.loads((FAMILY / f"certificate-k{row['k']}.json").read_text())
        jobs.append(
            (
                f"family-k{row['k']}",
                row["forbidden_prefix"],
                FAMILY,
                certificate["files"],
            )
        )
    uniform = json.loads((FAMILY / "uniform-seam-certificate.json").read_text())
    jobs.append(("family-uniform", uniform["word"], FAMILY, uniform["files"]))
    periodic = json.loads((RUNG / "periodic-neighbor-results.json").read_text())
    for row in periodic["candidates"]:
        if row["status"] != "cone_killed":
            continue
        cert = row["certificate"]
        jobs.append(
            (
                f"periodic-{row['rho']}",
                row["forbidden_prefix"],
                RUNG,
                {cert["cnf"]: cert["cnf_sha256"], cert["drup"]: cert["drup_sha256"]},
            )
        )
    out = {
        "cycles": [],
        "source": "pre-existing exact cone certificates; rechecked this review",
    }
    for name, word, root, files in jobs:
        for filename, wanted in files.items():
            assert hashlib.sha256((root / filename).read_bytes()).hexdigest() == wanted
        cnf = next(root / p for p in files if p.endswith(".cnf"))
        drup = next(root / p for p in files if p.endswith(".drup"))
        variables, clauses = cone_cnf(word)
        exact = f"p cnf {variables} {len(clauses)}\n" + "".join(
            " ".join(map(str, c)) + " 0\n" for c in clauses
        )
        assert cnf.read_text() == exact
        checked = subprocess.run(
            [str(args.checker.resolve()), str(cnf), str(drup)],
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
        assert checked.returncode == 0 and "s VERIFIED" in checked.stdout
        out["cycles"].append(
            {
                "name": name,
                "queries": [
                    {
                        "status": "certified_unsat",
                        "word": word,
                        "samples": len(word),
                        "proof_checked": True,
                        "exact_frozen_cnf": True,
                        "files": {
                            os.path.relpath(root / p, HERE): digest
                            for p, digest in files.items()
                        },
                    }
                ],
            }
        )
        (HERE / "prior-cones.json").write_text(json.dumps(out, indent=2) + "\n")
        print(name, len(word), "VERIFIED", flush=True)


if __name__ == "__main__":
    main()
