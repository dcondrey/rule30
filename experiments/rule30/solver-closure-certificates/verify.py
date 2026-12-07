"""Replay every trace written by certify.py, without a solver.

For each word the script checks that the certified residues are exactly the zero
residues of the word (the hypothesis of the cone criterion), that T = r (mod p), and
that the trace refutes the cone formula rebuilt here from the rule number: cumulative
row offsets, rule-table lookup (30 >> (4l + 2c + r)) & 1.  Nothing is shared with
certify.py.  Replay uses the watched-literal RUP checker of
../long-zero-basin-entry/verify_entry.py, which requires the empty clause.

Negative controls, on one small claim: the Rule 90 formula, the flipped target
value, and the trace with its empty clause removed must each be rejected.

Writes verification.json; exits nonzero on any failure.
"""
from __future__ import annotations

import gzip
import json
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "long-zero-basin-entry"))
from verify_entry import must_reject, verify_trace  # noqa: E402


def formula(word: str, T: int, v: int, rule: int = 30) -> tuple[list[list[int]], int]:
    offset, total = [], 0
    for s in range(T + 1):
        offset.append(total)
        total += T + 1 - s
    cell = lambda i, s: offset[s] + i  # noqa: E731
    cls = []
    for s in range(T):
        wall = word[s % len(word)] == "1"
        for i in range(1, T + 1 - s):
            for bits in range(8):
                l, c, r = bits >> 2 & 1, bits >> 1 & 1, bits & 1
                if i == 1 and l != wall:
                    continue
                y = (rule >> (4 * l + 2 * c + r)) & 1
                lits = [] if i == 1 else [cell(i - 1, s) * (-1 if l else 1)]
                lits.append(cell(i, s) * (-1 if c else 1))
                lits.append(cell(i + 1, s) * (-1 if r else 1))
                lits.append(cell(i, s + 1) * (1 if y else -1))
                cls.append(lits)
    goal = cell(1, T)
    cls.append([goal * (1 if v == 0 else -1)])
    return cls, total


def load_claims() -> dict[str, dict[int, tuple[int, int]]]:
    words: dict[str, dict[int, tuple[int, int]]] = defaultdict(dict)
    sb = json.load(open(ROOT / "driven-halfline-settling" / "cone-sat-stage-b.json"))["stage_b"]
    for rec in sb.values():
        if rec["verdict"] == "CLOSED":
            for r, tv in rec["certificate"].items():
                words[rec["rotation"]][int(r)] = tuple(tv)
    cones = json.load(open(ROOT / "two-sided-pin-sieve" / "cones.json"))
    for w in cones["summary"]["fully_forced"]:
        rec = cones["words"][w]
        forced = {int(t): v for t, v in rec["forced_times"].items()}
        for r in rec["zero_residues_mod_p"]:
            t = min(t for t in forced if t % len(w) == r)
            words[w][r] = (t, forced[t])
    for line in open(ROOT / "tail-capture-families" / "tails.jsonl"):
        rec = json.loads(line)
        if rec["closed"]:
            for r, tv in rec["res"].items():
                words[rec["w"]][int(r)] = tuple(tv)
    return words


def trace(word: str, r: int) -> list[str]:
    with gzip.open(HERE / "certificates" / word / f"r{r}.drup.gz", "rt") as f:
        return f.read().splitlines()


def replay(job: tuple[str, int, int, int]) -> dict:
    word, r, T, v = job
    cls, n = formula(word, T, v)
    res = verify_trace(trace(word, r), cls, n)
    return {"word": word, "residue": r, "T": T, "v": v, "added": res["added_RUP_clauses"]}


def main() -> None:
    words = load_claims()
    jobs = []
    for w, certs in sorted(words.items()):
        zeros = {i for i, ch in enumerate(w) if ch == "0"}
        assert set(certs) == zeros, ("certified residues are not the zero residues", w)
        for r, (T, v) in sorted(certs.items()):
            assert T % len(w) == r, (w, r, T)
            jobs.append((w, r, T, v))

    small = min(jobs, key=lambda j: j[2])
    w, r, T, v = small
    lines = trace(w, r)
    controls = [
        must_reject("rule 90", lines, *formula(w, T, v, rule=90)),
        must_reject("flipped value", lines, *formula(w, T, 1 - v)),
        must_reject("empty clause removed", [x for x in lines if x.strip() != "0"],
                    *formula(w, T, v)),
    ]

    added = 0
    with ProcessPoolExecutor(max_workers=8) as pool:
        for k, res in enumerate(pool.map(replay, jobs, chunksize=2), 1):
            added += res["added"]
            if k % 200 == 0:
                print(f"  {k}/{len(jobs)}", flush=True)
    out = {"status": "pass", "words": len(words), "residue_certificates": len(jobs),
           "verified_RUP_additions": added, "negative_controls": controls,
           "max_depth": max(j[2] for j in jobs),
           "checker_sha256": sha256((ROOT / "long-zero-basin-entry" / "verify_entry.py").read_bytes()).hexdigest(),
           "verify_sha256": sha256(Path(__file__).read_bytes()).hexdigest()}
    (HERE / "verification.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: out[k] for k in ("status", "words", "residue_certificates",
                                          "verified_RUP_additions", "max_depth")}))


if __name__ == "__main__":
    main()
