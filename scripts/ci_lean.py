"""Compile every Lean file in the repository with the pinned toolchain and reject `sorry`.

Files import Init, Std or sibling files in their own directory; siblings are compiled first into a per-directory
build folder put on LEAN_PATH. A file importing a module from elsewhere (another directory, or the Wolfram Institute's
Rule30PrizeKit) is reported as skipped, not passed.
"""
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
IMPORT = re.compile(r"^import\s+(\S+)", re.M)
SORRY = re.compile(r"\bsorry\b")


def strip_comments(text):
    text = re.sub(r"/-.*?-/", "", text, flags=re.S)
    return re.sub(r"--[^\n]*", "", text)


def main():
    files = sorted(p for p in ROOT.rglob("*.lean") if ".git" not in p.parts and ".lake" not in p.parts)
    prefix = subprocess.run(["lean", "--print-prefix"], capture_output=True, text=True, check=True).stdout.strip()
    core = os.path.join(prefix, "lib", "lean")
    failed, skipped, passed, blocked = [], [], 0, set()
    by_dir = {}
    for f in files:
        by_dir.setdefault(f.parent, []).append(f)
    for directory, group in sorted(by_dir.items()):
        local = {f.stem: f for f in group}
        with tempfile.TemporaryDirectory() as out:
            done, order, missing = set(), [], {}

            def visit(f, stack=()):
                if f in done or f in stack:
                    return
                for mod in IMPORT.findall(f.read_text()):
                    if mod in local:
                        visit(local[mod], stack + (f,))
                    elif not mod.split(".")[0] in ("Init", "Std", "Lean"):
                        missing.setdefault(f, []).append(mod)
                done.add(f)
                order.append(f)

            for f in group:
                visit(f)
            env = dict(os.environ, LEAN_PATH=os.pathsep.join([out, core]))
            for f in order:
                rel = f.relative_to(ROOT).as_posix()
                deps = missing.get(f, []) + [m for m in IMPORT.findall(f.read_text()) if m in local and local[m] in blocked]
                if deps:
                    skipped.append((rel, deps))
                    blocked.add(f)
                    continue
                if SORRY.search(strip_comments(f.read_text())):
                    failed.append((rel, "contains sorry"))
                    continue
                r = subprocess.run(["lean", "-o", os.path.join(out, f.stem + ".olean"), str(f)], env=env, capture_output=True, text=True)
                if r.returncode:
                    failed.append((rel, (r.stdout + r.stderr).strip()[-2000:]))
                else:
                    passed += 1
    for rel, deps in skipped:
        print(f"skipped {rel}: imports {', '.join(deps)} that are not in its directory")
    for rel, why in failed:
        print(f"FAILED {rel}: {why}")
    print(f"lean: {passed} compiled, {len(skipped)} skipped, {len(failed)} failed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
