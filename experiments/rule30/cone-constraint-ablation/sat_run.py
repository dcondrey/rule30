"""Driver for sat_one.py with a hard per-query timeout.

  widths WORD RES T1,T2,... RULE TIMEOUT OUT.jsonl
      for each class time T: v = empty seed's x_1(T); least W with a width-<=W row giving x_1(T) = 1 - v
      (W*(T)), by upward scan from START (default 0, or the previous T's W* minus 4) then exactness at W*-1.
      Every SAT witness is replayed with sim.py.
  freedrive WORD T RULE TIMEOUT OUT.jsonl
      for each drive class s and each zero class time T' in (T - p, T]: which values of x_1(T') are reachable
      with the drive free on class s.
"""
import json
import subprocess
import sys
from pathlib import Path

from sim import x1_trace

HERE = Path(__file__).resolve().parent
UV = ["uv", "run", "--offline", "--no-project", "--with", "python-sat", "python", "-B", str(HERE / "sat_one.py")]


def query(args, timeout):
    try:
        r = subprocess.run(UV + [str(a) for a in args], capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None
    if r.returncode:
        raise RuntimeError(r.stderr[-500:])
    return json.loads(r.stdout.strip().splitlines()[-1])


def widths(word, res, Ts, rule, timeout, out):
    p = len(word)
    prev = 0
    with open(HERE / out, "a") as fh:
        for T in Ts:
            assert T % p == res
            v = x1_trace(word, [], T, rule)[T]
            W, wstar, status = max(0, prev - 4), None, "exact"
            # upward scan; the first SAT width is W*(T) provided every smaller width tried was UNSAT
            lo_unsat = W - 1 if W > 0 else -1
            if W > 0:
                q = query([word, T, rule, 1 - v, W - 1], timeout)
                if q is None:
                    status, W = "lower-unknown", 0
                elif q["sat"]:
                    W = 0
            while W <= T + 1:
                q = query([word, T, rule, 1 - v, W], timeout)
                if q is None:
                    status = "timeout"
                    break
                if q["sat"]:
                    row = q["row"][:W]
                    assert x1_trace(word, row, T, rule)[T] == 1 - v, "witness replay failed"
                    wstar = W
                    break
                W += 1 if W < 24 else 2
                if W > 24 and status == "exact":
                    status = "exact-to-24-then-step-2"
            rec = {"word": word, "residue": res, "T": T, "rule": rule, "v": v, "Wstar": wstar, "status": status,
                   "witness": ''.join(map(str, q["row"][:wstar])) if wstar is not None else None}
            print(json.dumps(rec), flush=True)
            fh.write(json.dumps(rec) + "\n")
            if wstar is not None:
                prev = wstar


def freedrive(word, T, rule, timeout, out):
    p = len(word)
    zero = [i for i in range(p) if word[i] == "0"]
    with open(HERE / out, "w") as fh:
        for s in [-1] + list(range(p)):
            row = {"word": word, "T": T, "rule": rule, "free_class": s, "by_residue": {}}
            for r in zero:
                Tr = max(t for t in range(T - p + 1, T + 1) if t % p == r)
                vals = []
                for target in (0, 1):
                    q = query([word, Tr, rule, target, -1, s], timeout)
                    vals.append(None if q is None else q["sat"])
                row["by_residue"][str(r)] = {"T": Tr, "x1=0 reachable": vals[0], "x1=1 reachable": vals[1]}
            print(json.dumps(row), flush=True)
            fh.write(json.dumps(row) + "\n")


if __name__ == "__main__":
    if sys.argv[1] == "widths":
        widths(sys.argv[2], int(sys.argv[3]), [int(x) for x in sys.argv[4].split(",")], int(sys.argv[5]),
               float(sys.argv[6]), sys.argv[7])
    else:
        freedrive(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]), sys.argv[6])
