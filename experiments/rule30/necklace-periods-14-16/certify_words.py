"""Route B and DRUP certification for every fully forced word of a sweep output (cones-r30.json by default) (PREREGISTRATION.md).

For each word: column 0 from the forced residues, the left column recursion
x_t(j+1) = x_(t+1)(j) XOR (x_t(j) OR x_t(j-1)) over p-periodic columns to its pair cycle, the latest first-one time
(must be <= p - 1); then a CaDiCaL 1.5.3 DRUP trace per residue certificate under certificates/<word>/, replayed
without a solver by ../solver-closure-certificates/verify.py's formula builder and the RUP checker of
../long-zero-basin-entry/verify_entry.py, with that checker's three negative controls on each word's shallowest
residue.  Writes certify.json.
Usage: uv run --offline --no-project --with python-sat python -B certify_words.py WORKERS [CONES=cones-r30.json] [OUT=certify.json]"""
import ctypes, gzip, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "solver-closure-certificates"))
sys.path.insert(0, str(HERE.parent / "long-zero-basin-entry"))
from certify import cone_cnf  # noqa: E402
from verify import formula  # noqa: E402
from verify_entry import must_reject, verify_trace  # noqa: E402


# 1^a 0^b words excluded by catalog records that common.catalog_exclusion lists only to period 12
_RUNS = {}
for _a, _bs in {2: range(8, 22), 1: range(10, 16)}.items():
    _RUNS.update({(_a, _b): "r30-dhs-residual-sieve-twentytwo-closed" for _b in _bs})
_RUNS.update({(4, 12): "r30-dhs-residual-sieve-twentytwo-closed", (8, 16): "r30-dhs-residual-sieve-twentytwo-closed"})
for _a, _bs in {1: [7, *range(16, 22)], 3: [16, *range(18, 22)], 4: [7, 9, 10, 11, *range(13, 22)], 5: range(12, 22),
                6: range(14, 22), 7: [12, 13, *range(15, 22)], 8: [2, *range(17, 22)]}.items():
    _RUNS.update({(_a, _b): "r30-dhs-refutation-sieve-fiftyeight-closed" for _b in _bs})


def prior(w):
    a = w.count("1")
    return _RUNS.get((a, len(w) - a)) if w == "0" * (len(w) - a) + "1" * a else None


def table():
    d = json.loads((HERE / SRC).read_text())
    out = {}
    for w in d["summary"]["fully_forced"]:
        res = d["words"][w]["residues"][str(len(w))]
        out[w] = {int(r): (x["depth"], x["value"]) for r, x in res.items()}
    return out


def route_b(W, cert):
    p = len(W)
    assert sorted(cert) == [i for i, ch in enumerate(W) if ch == "0"], W
    assert all(T % p == r for r, (T, v) in cert.items())
    col0 = [1 ^ int(W[(s + 1) % p]) if W[s] == "1" else int(W[(s + 1) % p]) ^ cert[s][1] for s in range(p)]
    cm1, c0, seen, j, worst, ok = [int(x) for x in W], col0, {}, 0, 0, True
    while (tuple(cm1), tuple(c0)) not in seen:
        seen[(tuple(cm1), tuple(c0))] = j
        c1 = [c0[(t + 1) % p] ^ (c0[t] | cm1[t]) for t in range(p)]
        if 1 not in c1:
            ok = False
        else:
            worst = max(worst, c1.index(1))
        cm1, c0, j = c0, c1, j + 1
    start = seen[(tuple(cm1), tuple(c0))]
    return {"col0": "".join(map(str, col0)), "cycle_start": start, "cycle_len": j - start,
            "max_first_one": worst, "ok": ok and worst <= p - 1}


def path(W, r): return HERE / "certificates" / W / f"r{r}.drup.gz"


SRC = sys.argv[2] if len(sys.argv) > 2 else "cones-r30.json"
OUT = sys.argv[3] if len(sys.argv) > 3 else "certify.json"


def build(job):
    from pysat.solvers import Solver
    W, r, T, v = job
    if path(W, r).exists():
        return job, "exists"
    clauses, _ = cone_cnf(W, T, v)
    for _ in range(4):
        with Solver(name="cadical153", bootstrap_with=clauses, with_proof=True) as s:
            if s.solve():
                return job, "SAT"
            ctypes.CDLL(None).fflush(None)
            try:
                proof = s.get_proof()
            except AssertionError:
                proof = None
        if proof and "0" in (x.strip() for x in proof):
            # CaDiCaL may append clause deletions after the empty clause; the trace ends at the first empty clause.
            proof = proof[:[x.strip() for x in proof].index("0") + 1]
            path(W, r).parent.mkdir(parents=True, exist_ok=True)
            with gzip.open(path(W, r), "wt") as f:
                f.write("\n".join(proof) + "\n")
            return job, "written"
    return job, "failed"


def replay(job):
    W, r, T, v = job
    with gzip.open(path(W, r), "rt") as f:
        lines = f.read().splitlines()
    cls, n = formula(W, T, v)
    return job, verify_trace(lines, cls, n)["added_RUP_clauses"]


if __name__ == "__main__":
    workers = int(sys.argv[1])
    tab = table()
    rb = {W: route_b(W, c) for W, c in tab.items()}
    for W in tab:
        print(W, rb[W], flush=True)
    jobs = [(W, r, T, v) for W, c in tab.items() for r, (T, v) in sorted(c.items())]
    with ProcessPoolExecutor(workers) as pool:
        built = list(pool.map(build, jobs))
    bad = [j for j, s in built if s not in ("written", "exists")]
    assert not bad, bad
    controls = {}
    for W, c in tab.items():
        r = min(c, key=lambda k: c[k][0]); T, v = c[r]
        with gzip.open(path(W, r), "rt") as f:
            small = f.read().splitlines()
        controls[W] = [must_reject("rule 90", small, *formula(W, T, v, rule=90)),
                       must_reject("flipped value", small, *formula(W, T, 1 - v)),
                       must_reject("empty clause removed", [x for x in small if x.strip() != "0"], *formula(W, T, v))]
    with ProcessPoolExecutor(workers) as pool:
        added = list(pool.map(replay, jobs))
    out = {"words": {W: {"certificates": {str(r): list(tab[W][r]) for r in sorted(tab[W])}, "route_b": rb[W],
                         "replayed_RUP_additions": {str(j[1]): a for j, a in added if j[0] == W},
                         "negative_controls": controls[W]} for W in tab},
           "excluded": sorted(W for W in tab if rb[W]["ok"]), "already_excluded": {W: prior(W) for W in tab if prior(W)},
           "new_exclusions": sorted(W for W in tab if rb[W]["ok"] and not prior(W)), "status": "pass"}
    (HERE / OUT).write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"new_exclusions": out["new_exclusions"], "route_b_fail": sorted(W for W in tab if not rb[W]["ok"])}), flush=True)
