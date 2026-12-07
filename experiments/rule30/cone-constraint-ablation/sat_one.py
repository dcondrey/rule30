"""One SAT query on the right cone, run as a subprocess so the caller can enforce a hard timeout
(pysat's CaDiCaL cannot be interrupted).

Usage: uv run --with python-sat python sat_one.py WORD T RULE TARGET [WIDTH] [FREECLASS]
  Right cells 1..T+1 at time 0 are variables (cells beyond WIDTH fixed 0 when WIDTH >= 0); cell 0 is the drive
  WORD[t mod p], except that at times t = FREECLASS mod p it is a fresh variable when FREECLASS >= 0.
  Asks for x_1(T) = TARGET.  Prints one JSON line: {"sat": bool, "row": [cells 1..] , "drive": [...]}.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "two-sided-pin-sieve"))
from common import CNF  # noqa: E402
from pysat.solvers import Solver  # noqa: E402


def main():
    word, T, rule, target = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    width = int(sys.argv[5]) if len(sys.argv) > 5 else -1
    free = int(sys.argv[6]) if len(sys.argv) > 6 else -1
    p = len(word)
    cnf = CNF()
    row0 = {i: (cnf.new() if (width < 0 or i <= width) else cnf.const(0)) for i in range(1, T + 2)}
    cur = dict(row0)
    drive = []
    for t in range(T):
        cur[0] = cnf.new() if (free >= 0 and t % p == free) else cnf.const(int(word[t % p]))
        drive.append(cur[0])
        cur = {i: cnf.gate3(rule, cur[i - 1], cur[i], cur[i + 1]) for i in range(1, T + 1 - t)}
    x1 = cur[1]
    with Solver(name="cadical195", bootstrap_with=cnf.clauses) as s:
        sat = s.solve(assumptions=[x1 if target else -x1])
        out = {"sat": sat}
        if sat:
            m = set(l for l in s.get_model() if l > 0)
            val = lambda lit: int((lit in m) if lit > 0 else (-lit not in m))
            out["row"] = [val(row0[i]) for i in range(1, T + 2)]
            out["drive"] = [val(d) for d in drive]
    print(json.dumps(out))


if __name__ == "__main__":
    main()
