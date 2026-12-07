"""Fetch or check the large data files kept out of git.

artifacts/MANIFEST.tsv lists each file as: path, bytes, sha256, shard. A shard is a tar archive published
as a release asset; every member is stored under its repository path.

  python3 scripts/fetch_artifacts.py            download missing files and verify every sha256
  python3 scripts/fetch_artifacts.py --check    verify the files present, report the missing count
  ARTIFACTS_BASE_URL=...                         where the shards are served (default: the GitHub release)
"""
import hashlib
import os
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "artifacts" / "MANIFEST.tsv"
BASE = os.environ.get("ARTIFACTS_BASE_URL", "https://github.com/dcondrey/rule30/releases/download/artifacts-v1/")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def entries():
    rows = []
    for line in MANIFEST.read_text().splitlines():
        if not line or line.startswith("path\t"):
            continue
        path, size, digest, shard = line.split("\t")
        if Path(path).is_absolute() or ".." in Path(path).parts:
            raise SystemExit(f"unsafe manifest path: {path}")
        rows.append((path, int(size), digest, shard))
    return rows


def state(rows):
    bad, missing = [], []
    for path, size, digest, _ in rows:
        p = ROOT / path
        if not p.is_file():
            missing.append(path)
        elif p.stat().st_size != size or sha256(p) != digest:
            bad.append(path)
    return bad, missing


def fetch(rows, missing):
    want = {}
    for path, _, _, shard in rows:
        if path in missing:
            want.setdefault(shard, set()).add(path)
    for shard, paths in sorted(want.items()):
        with tempfile.TemporaryDirectory() as tmp:
            local = Path(tmp) / shard
            print(f"downloading {shard} ({len(paths)} files)", flush=True)
            urllib.request.urlretrieve(BASE + shard, local)
            with tarfile.open(local) as tar:
                for member in tar.getmembers():
                    if member.name in paths:
                        tar.extract(member, ROOT, filter="data")


def exclude_from_git(rows):
    """Keep fetched files out of `git status` without changing the tracked .gitignore."""
    info = ROOT / ".git" / "info"
    if not info.is_dir():
        return
    exclude = info / "exclude"
    have = exclude.read_text().splitlines() if exclude.exists() else []
    want = ["/" + glob_escape(path) for path, *_ in rows]
    extra = [line for line in want if line not in set(have)]
    if extra:
        exclude.write_text("\n".join(have + ["# release artifacts (scripts/fetch_artifacts.py)"] + extra) + "\n")


def glob_escape(path):
    return "".join("\\" + c if c in "*?[]\\ #!" else c for c in path)


def main():
    rows = entries()
    exclude_from_git(rows)
    bad, missing = state(rows)
    if "--check" not in sys.argv[1:] and missing:
        fetch(rows, set(missing))
        bad, missing = state(rows)
        if missing:
            raise SystemExit(f"{len(missing)} files still missing after fetch, first: {missing[0]}")
    print(f"artifacts: {len(rows)} listed, {len(rows) - len(missing) - len(bad)} verified, {len(missing)} not fetched, {len(bad)} mismatched")
    for path in bad:
        print("sha256 mismatch:", path)
    if bad:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
