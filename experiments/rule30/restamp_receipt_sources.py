"""Rewrite the source digests embedded in saved receipts (`sources` / `source_sha256` mappings) after the source
documents were edited editorially, and carry a changed receipt digest into any other file that embeds it. Run
before the artifact restamp applier. Usage: restamp_receipt_sources.py [--apply]"""
import hashlib, importlib.util, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/research-pipeline"))
spec = importlib.util.spec_from_file_location("bra", ROOT / "scripts/research-pipeline/build_research_atlas.py")
bra = importlib.util.module_from_spec(spec); spec.loader.exec_module(bra)
apply = "--apply" in sys.argv
recs = [json.loads(l) for l in (ROOT / "data/research-metadata/rule30_research_db.jsonl").read_text().splitlines() if l.strip()]
stale, seen = [], set()


def walk(v, base, rel):
    if isinstance(v, list):
        for i in v: walk(i, base, rel)
    elif isinstance(v, dict):
        for k, i in v.items():
            if k in ("sources", "source_sha256") and isinstance(i, dict):
                for name, exp in i.items():
                    if isinstance(exp, str) and len(exp) == 64:
                        p = bra.resolve_proof_dependency(name, base)
                        act = hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None
                        if act and act != exp: stale.append((rel, exp, act))
            else: walk(i, base, rel)


for r in recs:
    for rel in bra.saved_artifact_paths(r):
        if rel in seen: continue
        seen.add(rel)
        p = ROOT / rel
        try: walk(json.loads(p.read_text()), p.parent, rel)
        except Exception: pass
sys.stdout.write(f"stale embedded digests: {len(stale)} in {len({s[0] for s in stale})} receipts\n")
if apply:
    for rel in sorted({s[0] for s in stale}):
        path = ROOT / rel
        old = hashlib.sha256(path.read_bytes()).hexdigest()
        t = path.read_text()
        for r2, exp, act in stale:
            if r2 == rel: t = t.replace(exp, act)
        path.write_text(t)
        new = hashlib.sha256(path.read_bytes()).hexdigest()
        out = subprocess.run(["grep", "-rIl", "--exclude-dir=.git", "--exclude=rule30_research_db*", "--exclude=research_source_*", "--exclude=atlas-data.json",
                              "--exclude=rule30_research_atlas*", "--exclude=rule30-proof-atlas.html", old, "docs", "experiments", "data/research-metadata"],
                             cwd=ROOT, capture_output=True, text=True).stdout.split()
        for o in out:
            q = ROOT / o; q.write_text(q.read_text().replace(old, new))
        sys.stdout.write(f"{rel}: carried into {out}\n")
