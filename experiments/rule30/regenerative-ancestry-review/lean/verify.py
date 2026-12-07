import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory


directory = Path(__file__).resolve().parent
kit = Path(os.environ.get("RULE30PRIZE_KIT", "/Volumes/A/Rule30PrizeKit-verifier"))
pin = "5fb591588cfa869bfdc47946799b5ddd70a903d1"
headlines = [
    "Rule30Submission.edge_rigidity",
    "Rule30Submission.rowWord_contextFree_finite",
    "Rule30Submission.physRow_contextFree_finite",
    "Rule30Submission.rowWord_regular_finite",
]


def run(*args, env=None):
    result = subprocess.run(args, cwd=kit, env=env, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError((result.stdout + result.stderr)[-4000:])
    return result.stdout


assert run("git", "rev-parse", "HEAD").strip() == pin
run("git", "diff", "--quiet", pin, "--", "Check.lean", "Rule30PrizeKit.lean", "lean/Ruliology",
    "equivalents/Rule30Equivalents", "lean-toolchain")
source = directory / "Rule30Submission.lean"
assert not re.search(r"\b(?:sorry|axiom|native_decide|bv_decide)\b|decide\s*\+native", source.read_text())
with TemporaryDirectory() as tmp:
    # The temporary directory comes first: the kit's own build directory may hold an unrelated
    # Rule30Submission.olean.
    libraries = [Path(tmp), kit / ".lake/build/lib/lean", kit / "lean/.lake/build/lib/lean",
                 kit / "equivalents/.lake/build/lib/lean",
                 *sorted((kit / ".lake/packages").glob("*/.lake/build/lib/lean"))]
    env = {**os.environ, "LEAN_PATH": os.pathsep.join(map(str, libraries))}
    run("lean", "-R", str(source.parent), "-o", str(Path(tmp) / "Rule30Submission.olean"), str(source), env=env)
    output = run("lean", "--run", "Check.lean", "Rule30Submission", "--claim", "partial",
                 *(arg for name in headlines for arg in ("--headline", name)), env=env)
report, = (json.loads(line) for line in output.splitlines() if line.lstrip().startswith("{"))
assert report["verdict"] == "pass" and report["replay"]["ok"] and report["importsStatements"]
assert not report["newAxioms"] and not report["verifiedTargets"]
assert {h["name"] for h in report["headlines"]} == set(headlines)
for h in report["headlines"]:
    assert h["found"] and not h["problems"]
    assert set(h["axioms"]) <= {"propext", "Quot.sound", "Classical.choice"}
receipt = {"verifier_commit": pin, "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(), "report": report}
(directory / "verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
print(report["verdict"], report["replay"])
