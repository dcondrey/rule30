import sys, json
from concurrent.futures import ProcessPoolExecutor
import enum_rows as e
def one(job):
    r = e.case(job)
    if r["capped"] or r["n"] == 0: return dict(job=job, T=r["T"], n=r["n"], capped=r["capped"])
    rows = r["rows"]; n = len(rows[0])
    free = [i for i in range(n) if len({x[i] for x in rows}) > 1]
    first_free = free[0] if free else n
    last_fixed = max([i for i in range(n) if i not in set(free)] or [-1])
    return dict(job=job, T=r["T"], n=r["n"], capped=False, first_free=first_free, last_fixed=last_fixed, nfree=len(free), width=n)
if __name__ == "__main__":
    maxp, WMAX = int(sys.argv[1]), int(sys.argv[2])
    jobs = [(w, f, W) for w in e.words(maxp) for f in range(len(w)) for W in range(4, WMAX + 1)]
    with ProcessPoolExecutor(8) as ex, open(sys.argv[3], "w") as fh:
        for r in ex.map(one, jobs, chunksize=4): fh.write(json.dumps(r) + "\n")
