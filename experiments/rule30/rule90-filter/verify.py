"""Independent check of the control-family fact and fingerprints of the filter reports."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).parent
REPORTS = ["RESULTS.md", "PROTOCOL.md", "ROUTE-p1-sep.md", "ROUTE-p1-cap18.md", "ROUTE-p1-repeats.md",
           "ROUTE-p1-wedge.md", "ROUTE-p2-energy.md", "ROUTE-p2-spatial.md", "ROUTE-p3-scope.md",
           "LOADBEARING-A.md", "LOADBEARING-B.md", "control_family.py", "control_family.json"]
RULE = {30: lambda q, r: q | r, 90: lambda q, r: r, 150: lambda q, r: q ^ r, 210: lambda q, r: (1 - q) & r}


def centre_by_table(rule, T):
    # independent implementation: rule number lookup on a padded list, not a dict
    table = [(rule >> i) & 1 for i in range(8)]
    row = [0] * (2 * T + 5); row[T + 2] = 1
    out = [1]
    for _ in range(T):
        row = [0] + [table[4 * row[i - 1] + 2 * row[i] + row[i + 1]] for i in range(1, len(row) - 1)] + [0]
        out.append(row[T + 2])
    return out


def period(c):
    for p in range(1, 401):
        for s in range(0, len(c) - 4 * p):
            if all(c[t] == c[t + p] for t in range(s, len(c) - p)):
                return dict(period=p, onset=s)
    return None


def main():
    T = 4000
    recorded = json.loads((HERE / "control_family.json").read_text())
    assert recorded["steps"] == T
    checks = {}
    for rule in (30, 90, 150, 210):
        rec = next(r for r in recorded["rules"] if r["rule"] == rule)
        assert rec["quiescent"]
        c = centre_by_table(rule, T)
        assert "".join(map(str, c[:40])) == rec["prefix"], rule
        assert period(c) == rec["eventual"], rule
        checks[rule] = dict(eventual=period(c), ones=sum(c))
    assert checks[30]["eventual"] is None and checks[90]["eventual"] == {"period": 1, "onset": 1}
    assert checks[210]["eventual"] == {"period": 1, "onset": 1} and checks[150]["eventual"] == {"period": 1, "onset": 0}
    # Rule 210 and Rule 90 singleton orbits coincide (no 11 ever occurs)
    for rule_a, rule_b in ((210, 90),):
        assert centre_by_table(rule_a, 500) == centre_by_table(rule_b, 500)
    # the four g(0,0)=1 rules are flagged non-quiescent
    assert sorted(r["rule"] for r in recorded["rules"] if not r["quiescent"]) == [15, 75, 135, 195]
    # corrupted-input control
    bad = json.loads(json.dumps(recorded))
    next(r for r in bad["rules"] if r["rule"] == 30)["eventual"] = {"period": 7, "onset": 3}
    control_rejected = period(centre_by_table(30, T)) != next(r for r in bad["rules"] if r["rule"] == 30)["eventual"]
    assert control_rejected
    receipt = dict(status="pass", steps=T, checks=checks, corrupted_control_rejected=control_rejected,
                   artifacts={n: hashlib.sha256((HERE / n).read_bytes()).hexdigest() for n in REPORTS})
    (HERE / "verification.json").write_text(json.dumps(receipt, indent=1) + "\n")
    print(json.dumps(dict(status="pass", rules=list(checks)), indent=1))


if __name__ == "__main__":
    main()
