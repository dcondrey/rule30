"""Emit RUP proof traces for the cone closures that rested on solver verdicts.

Each zero residue r of a word w carries a claim (T, v): T = r (mod p) and x_1(T) = v
in RHP(R, w^infinity) for every infinite right row R, drive c_t = w[t mod p].  The
formula is the exact dependency cone of x_1(T) (cell i at time s for
1 <= i <= T + 1 - s, nothing outside it) plus the unit clause x_1(T) = 1 - v, so
UNSAT is the claim.  CaDiCaL's DRUP trace is written gzipped; replay is the
separate verify.py, which rebuilds the formula itself and imports no solver.

The earlier attempt (driven-halfline-settling/cone_sat_proofcheck.py) exported
traces without the final block: CaDiCaL writes through C stdio, so the trace must
be flushed with fflush before it is read, as long-zero-basin-entry/build_certificates.py
does.  Without it the trace can lack the empty clause or be empty.

Claims come from the stored sweeps:
  ../driven-halfline-settling/cone-sat-stage-b.json   58 single-run words 1^a 0^b
  ../two-sided-pin-sieve/cones.json                   5 fully forced necklaces
  ../tail-capture-families/tails.jsonl                434 closed words 1^L v (the 378 new ones among them)
"""
from __future__ import annotations

import ctypes
import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "certificates"


def var(i: int, s: int, T: int) -> int:
    """Cell i (1 <= i <= T + 1 - s) at time s, numbered row by row from 1."""
    return s * (T + 1) - s * (s - 1) // 2 + i


def cone_cnf(word: str, T: int, v: int) -> tuple[list[list[int]], int]:
    clauses = []
    p = len(word)
    for s in range(T):
        c = int(word[s % p])
        for i in range(1, T + 1 - s):
            out = var(i, s + 1, T)
            for l in (0, 1):
                if i == 1 and l != c:
                    continue
                for m in (0, 1):
                    for r in (0, 1):
                        cl = [] if i == 1 else [-var(i - 1, s, T) if l else var(i - 1, s, T)]
                        cl += [-var(i, s, T) if m else var(i, s, T),
                               -var(i + 1, s, T) if r else var(i + 1, s, T)]
                        y = l ^ (m | r)
                        clauses.append(cl + [out if y else -out])
    target = var(1, T, T)
    clauses.append([target if v == 0 else -target])     # assert x_1(T) = 1 - v
    return clauses, var(1, T, T)


def claims() -> list[tuple[str, str, int, int, int]]:
    """(source, word, residue, T, v) for every certified zero residue."""
    out = []
    sb = json.load(open(ROOT / "driven-halfline-settling" / "cone-sat-stage-b.json"))["stage_b"]
    for name, rec in sorted(sb.items()):
        if rec["verdict"] != "CLOSED":
            continue
        for r, (T, v) in sorted(rec["certificate"].items(), key=lambda kv: int(kv[0])):
            out.append(("single-run", rec["rotation"], int(r), T, v))
    cones = json.load(open(ROOT / "two-sided-pin-sieve" / "cones.json"))
    for w in cones["summary"]["fully_forced"]:
        rec = cones["words"][w]
        p = len(w)
        forced = {int(t): v for t, v in rec["forced_times"].items()}
        for r in rec["zero_residues_mod_p"]:
            T = min(t for t in forced if t % p == r)
            out.append(("necklace", w, r, T, forced[T]))
    for line in open(ROOT / "tail-capture-families" / "tails.jsonl"):
        rec = json.loads(line)
        if not rec["closed"]:
            continue
        for r, (T, v) in sorted(rec["res"].items(), key=lambda kv: int(kv[0])):
            out.append(("tail", rec["w"], int(r), T, v))
    return out


def path_for(word: str, r: int) -> Path:
    return OUT / word / f"r{r}.drup.gz"


def build(job: tuple[str, str, int, int, int]) -> dict:
    from pysat.solvers import Solver
    source, word, r, T, v = job
    assert T % len(word) == r and word[r] == "0", job
    clauses, nvars = cone_cnf(word, T, v)
    proof = None
    for _attempt in range(4):
        # pysat reads the binary trace back from a file; a read that lands before
        # CaDiCaL's buffer is out decodes as garbage.  Re-solve rather than trust it;
        # verify.py replays whatever is kept, so a bad trace cannot pass.
        with Solver(name="cadical153", bootstrap_with=clauses, with_proof=True) as s:
            if s.solve():
                return {"job": job, "sat": True}
            ctypes.CDLL(None).fflush(None)
            try:
                proof = s.get_proof()
            except AssertionError:
                proof = None
        if proof and proof[-1].strip() == "0":
            break
    else:
        return {"job": job, "sat": False, "failed": True}
    dest = path_for(word, r)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(dest, "wt") as f:
        f.write("\n".join(proof) + "\n")
    return {"job": job, "sat": False, "vars": nvars, "clauses": len(clauses),
            "lines": len(proof)}


def main() -> None:
    jobs = claims()
    todo = [j for j in jobs if not path_for(j[1], j[2]).exists()]
    print(f"{len(jobs)} residue claims, {len(todo)} to build", flush=True)
    bad, failed = [], []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for k, res in enumerate(pool.map(build, todo, chunksize=4), 1):
            if res["sat"]:
                bad.append(res["job"])
            elif res.get("failed"):
                failed.append(res["job"])
            if k % 200 == 0:
                print(f"  {k}/{len(todo)}", flush=True)
    if bad:
        print("SATISFIABLE (claim false):", bad)
        sys.exit(1)
    if failed:
        print(f"{len(failed)} traces not exported after retries:", failed[:10])
        sys.exit(2)
    print("all traces written", flush=True)


if __name__ == "__main__":
    main()
