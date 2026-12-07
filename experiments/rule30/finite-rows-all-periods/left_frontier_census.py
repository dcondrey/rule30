"""Left-only (right half unrestricted) exclusion census for every primitive
nonconstant word u with |u| <= PMAX, every rotation, every left depth <= D,
using the exact phase-driven frontier of period3_fiber_probe.py unchanged.

usage: left_frontier_census.py PMAX D [PDEEP DDEEP]
  words with |u| <= PDEEP are also run to depth DDEEP.
Prints one JSON object per (rotation, depth)."""
import json
import sys
from itertools import product
from multiprocessing import Pool

sys.path.insert(0, "..")
from period3_fiber_probe import certify_depth

CAP = 512


def primitive(w):
    p = len(w)
    return all(w[k:] + w[:k] != w for k in range(1, p) if p % k == 0)


def job(args):
    word, depth = args
    r = certify_depth(word, depth, CAP)
    return {"word": "".join(map(str, word)), "p": len(word), "ones": sum(word),
            "d": depth, "first_empty": r.first_empty_time, "peak": r.peak_states}


def main():
    pmax, dmax = int(sys.argv[1]), int(sys.argv[2])
    pdeep = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    ddeep = int(sys.argv[4]) if len(sys.argv) > 4 else dmax
    jobs = []
    for p in range(1, pmax + 1):
        for w in product((0, 1), repeat=p):
            if primitive(w):  # every rotation is itself a primitive word
                top = ddeep if p <= pdeep else dmax
                jobs += [(w, d) for d in range(top + 1)]
    jobs.sort(key=lambda j: j[1])
    with Pool(10) as pool:
        for rec in pool.imap_unordered(job, jobs, chunksize=4):
            print(json.dumps(rec), flush=True)


if __name__ == "__main__":
    main()
