from __future__ import annotations

import hashlib
import json
import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts/research-pipeline")]
from research_catalog import catalog_transaction, load_records
from build_source_index import source_files
from build_research_atlas import resolve_proof_dependency


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def protection():
    baseline = json.loads((HERE / "preservation_baseline.json").read_text())
    actual = {name: digest(ROOT / name) for name in baseline["protected_sha256"]}
    assert actual == baseline["protected_sha256"] and len(actual) == 41
    guard = hashlib.sha256(json.dumps(actual, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    assert guard == baseline["guard_digest_sha256"]
    prior = json.loads((ROOT / "experiments/rule30/p3-regeneration-transfer/query-restricted/state-synthesis-six/final_verification.json").read_text())
    d1 = ROOT / "docs/rule30/RESULTS-p3/RESULTS-p3-actual-orbit-decoder-causality.md"
    assert digest(d1) == prior["canonical_D1_sha256"]
    return {"protected_files": 41, "guard_digest_sha256": guard, "canonical_D1_sha256": digest(d1)}


def environment():
    env = dict(os.environ)
    env.update(PYTHONDONTWRITEBYTECODE="1", HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
               TOKENIZERS_PARALLELISM="false")
    return env


def prepare():
    protection()
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    parent = Path("/Volumes/A/.rule30-snapshots")
    parent.mkdir(exist_ok=True)
    snapshot = parent / ("period4-workarounds-" + head[:12])
    suffix = 1
    while snapshot.exists():
        snapshot = parent / ("period4-workarounds-" + head[:12] + f"-v{suffix}")
        suffix += 1
    snapshot.mkdir(exist_ok=False)
    captured_names = ["data/research-metadata/rule30_research_db.jsonl",
                      "data/research-metadata/research_synthesis.json",
                      "data/research-metadata/research_document_classes.json"]
    with catalog_transaction(write=False):
        captured = {name: (ROOT / name).read_bytes() for name in captured_names}
        records = load_records()
    for directory in ("data/research-metadata", "scripts/research-pipeline", "rule30-proof-atlas",
                      "experiments/rule30/p3-regeneration-transfer"):
        shutil.copytree(ROOT / directory, snapshot / directory)
    files = set(source_files())
    def source_references(value):
        if isinstance(value, dict):
            for key, item in value.items():
                if key == "sources" and isinstance(item, list):
                    for name in item:
                        if isinstance(name, str):
                            path = ROOT / name
                            assert path.is_file(), ("missing referenced source", name)
                            files.add(path)
                else:
                    source_references(item)
        elif isinstance(value, list):
            for item in value:
                source_references(item)

    for name in ("research_routes.json", "research_synthesis.json"):
        source_references(json.loads((ROOT / "data/research-metadata" / name).read_text()))
    files.update(p for p in ROOT.iterdir() if p.is_file() and
                 (p.suffix == ".py" or p.name.startswith(("research_", "rule30_research"))))
    baseline = json.loads((HERE / "preservation_baseline.json").read_text())
    files.update(ROOT / p for p in baseline["protected_sha256"])
    immutable_data = {"origins.json", "returns.json", "abstraction.json", "actual_cascade.json",
                      "verification.json", "preservation_baseline.json", "catalog_receipt.json"}
    files.update(p for p in HERE.rglob("*") if p.is_file() and
                 (p.suffix in (".py", ".gz") or p.name in immutable_data))
    files.add(ROOT / "experiments/rule30/long-zero-basin-entry/verify_entry.py")
    artifacts = []
    for record in records:
        for item in record.get("proof_and_checker_artifacts", []):
            path = ROOT / item["path"]
            if path.is_file():
                files.add(path)
                if item["kind"] == "saved_artifact":
                    artifacts.append(path)

    def dependencies(value, base):
        if isinstance(value, list):
            for item in value:
                dependencies(item, base)
        elif isinstance(value, dict):
            for key, item in value.items():
                if key in ("sources", "source_sha256") and isinstance(item, dict):
                    for name, expected in item.items():
                        if isinstance(expected, str) and len(expected) == 64:
                            files.add(resolve_proof_dependency(name, base))
                else:
                    dependencies(item, base)

    for path in artifacts:
        dependencies(json.loads(path.read_text()), path.parent)
    hashes = {}
    for path in sorted(files):
        name = path.relative_to(ROOT).as_posix()
        dest = snapshot / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        raw = path.read_bytes()
        dest.write_bytes(raw)
        hashes[name] = hashlib.sha256(raw).hexdigest()
    for name, raw in captured.items():
        assert (ROOT / name).read_bytes() == raw, "catalog input changed while copying"
        (snapshot / name).write_bytes(raw)
    project_python_env = Path(sys.executable).parent.parent
    (snapshot / ".venv").symlink_to(project_python_env, target_is_directory=True)
    # Files touched by the seven gates are copied, never hard-linked.
    assert all(digest(ROOT / name) == expected for name, expected in hashes.items())
    state = {"snapshot": str(snapshot), "head": head, "input_sha256": hashes,
             "captured_sha256": {name: hashlib.sha256(raw).hexdigest() for name, raw in captured.items()},
             "protection": protection(), "scope": "Copied immutable build input; third-party Python environment reused read-only."}
    (HERE / "frozen_input.json").write_text(json.dumps(state, indent=2) + "\n")
    old = baseline["head"]
    changes = subprocess.check_output(["git", "diff", "--name-status", old, head, "--",
                                       "experiments/rule30/proof-sprint-20261009", "data/research-metadata"],
                                      cwd=ROOT, text=True)
    (HERE / "foreign_landing.json").write_text(json.dumps({"baseline_head": old, "retained_head": head,
        "changed_paths": changes.splitlines(), "resolution": "Retained the concurrent period-two landing without editing its claims; indexed it in the frozen source corpus. Period-four code and certificates are disjoint. No foreign claim is adopted as a new theorem."}, indent=2) + "\n")
    print(json.dumps({"snapshot": str(snapshot), "input_files": len(hashes)}), flush=True)


def run_logged(command, cwd, name):
    with (HERE / name).open("w") as log:
        result = subprocess.run(command, cwd=cwd, env=environment(), stdout=log, stderr=subprocess.STDOUT)
    if result.returncode:
        raise RuntimeError(f"Command failed ({result.returncode}), see {HERE / name}")


def gates():
    state = json.loads((HERE / "frozen_input.json").read_text())
    snapshot = Path(state["snapshot"])
    before = protection()
    prior = json.loads((ROOT / "experiments/rule30/p3-regeneration-transfer/query-restricted/consumer_final_verification.json").read_text())
    assert len(prior["checks"]) == 7
    checks = []
    for i, old in enumerate(prior["checks"], 1):
        command = shlex.split(old["command"])
        assert command[:5] == ["uv", "run", "--offline", "--no-project", "python"]
        run_logged(command, snapshot, f"gate{i}.log")
        receipt = snapshot / old["receipt"]
        assert digest(receipt) == old["receipt_sha256"], f"gate {i} receipt differs"
        checks.append({"command": old["command"], "exit_code": 0, "receipt_sha256": digest(receipt)})
        print(f"gate {i}/7 PASS", flush=True)
    assert protection() == before
    (HERE / "seven_checkers.json").write_text(json.dumps({"verified": True, "checks": checks,
        "live_protection": before, "snapshot": str(snapshot)}, indent=2) + "\n")


def rebuild():
    snapshot = Path(json.loads((HERE / "frozen_input.json").read_text())["snapshot"])
    commands = [
        ("source-index.log", ["scripts/research-pipeline/build_source_index.py"]),
        ("embeddings.log", ["scripts/research-pipeline/build_embeddings.py"]),
        ("atlas.log", ["scripts/research-pipeline/build_research_atlas.py", "--write-db"]),
        ("snapshot-verification.log", ["scripts/research-pipeline/verify_research_snapshot.py"]),
    ]
    for log, args in commands:
        run_logged(["uv", "run", "--offline", "--no-project", "python", *args], snapshot, log)
        print(log + " PASS", flush=True)


def land():
    state = json.loads((HERE / "frozen_input.json").read_text())
    snapshot = Path(state["snapshot"])
    changed = [name for name, expected in state["input_sha256"].items() if digest(ROOT / name) != expected]
    assert not changed, ("input changed since freeze; resolve and rebuild", changed)
    verified = json.loads((snapshot / "research_snapshot_verification.json").read_text())
    assert verified["verified"]
    outputs = ["research_source_manifest.json", "research_source_sections.jsonl", "research_source_chunks.jsonl",
               "research_source_vectors.npy", "research_source_vectors.json", "research_snapshot_verification.json"]
    outputs.extend(p.relative_to(snapshot).as_posix() for p in (snapshot / "data/research-metadata").iterdir()
                   if p.is_file() and digest(p) != digest(ROOT / p.relative_to(snapshot)))
    with catalog_transaction() as tx:
        for name, expected in state["captured_sha256"].items():
            assert digest(ROOT / name) == expected, "catalog changed since freeze"
        for name in outputs:
            dest = ROOT / name
            raw = (snapshot / name).read_bytes()
            if dest.exists() and dest.read_bytes() == raw:
                continue
            temporary = dest.with_name(dest.name + f".{os.getpid()}.period4-landing")
            temporary.write_bytes(raw)
            temporary.replace(dest)
    protection()
    (HERE / "snapshot_landing.json").write_text(json.dumps({"verified": True, "outputs": outputs,
        "database_sha256": digest(ROOT / "data/research-metadata/rule30_research_db.jsonl"),
        "snapshot": str(snapshot)}, indent=2) + "\n")
    print(json.dumps({"landed": len(outputs), "verified": True}), flush=True)


if __name__ == "__main__":
    actions = {"prepare": prepare, "gates": gates, "rebuild": rebuild, "land": land}
    if len(sys.argv) != 2 or sys.argv[1] not in actions:
        raise SystemExit("usage: snapshot_gate.py prepare|gates|rebuild|land")
    actions[sys.argv[1]]()
