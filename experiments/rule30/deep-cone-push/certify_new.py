"""DRUP certificates for the eight zero residues of 000000010111 (route_b.py's table): CaDiCaL 1.5.3 trace written
here under certificates/, then replayed without a solver by ../solver-closure-certificates/verify.py's own formula
builder and the watched-literal RUP checker of ../long-zero-basin-entry/verify_entry.py, with that script's three
negative controls on residue 8.  Writes certify.json.
Usage: uv run --offline --no-project --with python-sat python -B certify_new.py WORKERS"""
import ctypes, gzip, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "solver-closure-certificates"))
sys.path.insert(0, str(HERE.parent / "long-zero-basin-entry"))
from certify import cone_cnf  # noqa: E402
from verify import formula  # noqa: E402
from verify_entry import must_reject, verify_trace  # noqa: E402

W = "000000010111"
CERT = {0: (36, 0), 1: (337, 1), 2: (338, 1), 3: (339, 1), 4: (328, 1), 5: (329, 1), 6: (30, 1), 8: (20, 0)}


def path(r): return HERE / "certificates" / W / f"r{r}.drup.gz"


def build(r):
    from pysat.solvers import Solver
    T, v = CERT[r]
    if path(r).exists():
        return r, "exists"
    clauses, _ = cone_cnf(W, T, v)
    for _ in range(4):
        with Solver(name="cadical153", bootstrap_with=clauses, with_proof=True) as s:
            if s.solve():
                return r, "SAT"
            ctypes.CDLL(None).fflush(None)
            try:
                proof = s.get_proof()
            except AssertionError:
                proof = None
        if proof and proof[-1].strip() == "0":
            path(r).parent.mkdir(parents=True, exist_ok=True)
            with gzip.open(path(r), "wt") as f:
                f.write("\n".join(proof) + "\n")
            return r, "written"
    return r, "failed"


def replay(r):
    T, v = CERT[r]
    with gzip.open(path(r), "rt") as f:
        lines = f.read().splitlines()
    cls, n = formula(W, T, v)
    return r, verify_trace(lines, cls, n)["added_RUP_clauses"]


if __name__ == "__main__":
    workers = int(sys.argv[1])
    assert sorted(CERT) == [i for i, ch in enumerate(W) if ch == "0"]
    assert all(T % len(W) == r for r, (T, v) in CERT.items())
    with ProcessPoolExecutor(workers) as pool:
        built = dict(pool.map(build, sorted(CERT)))
    print("build", built, flush=True)
    assert all(s in ("written", "exists") for s in built.values()), built
    with gzip.open(path(8), "rt") as f:
        small = f.read().splitlines()
    T, v = CERT[8]
    controls = [must_reject("rule 90", small, *formula(W, T, v, rule=90)),
                must_reject("flipped value", small, *formula(W, T, 1 - v)),
                must_reject("empty clause removed", [x for x in small if x.strip() != "0"], *formula(W, T, v))]
    with ProcessPoolExecutor(workers) as pool:
        added = dict(pool.map(replay, sorted(CERT)))
    out = {"word": W, "certificates": {str(r): list(CERT[r]) for r in sorted(CERT)}, "replayed_RUP_additions": added,
           "negative_controls": controls, "status": "pass"}
    (HERE / "certify.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out), flush=True)
