import hashlib, json, subprocess, sys
from pathlib import Path
H = Path(__file__).parent
r = json.loads((H / "census_w10.json").read_text())
assert r["wmax"] == 10
speed = [n for n, v in r["rules"].items() if v["speed_one_edge"]]
assert sorted(map(int, speed)) == [30, 90, 150, 210]
assert all(r["rules"][n]["hits"] == {} for n in speed)
assert r["rules"]["60"]["hits"], "Rule 60 control must show hits"
r13 = json.loads((H / "census_w13.json").read_text())
assert r13["wmax"] == 13 and all(r13["rules"][n]["hits"] == {} for n in map(str, (30, 90, 150, 210)))
# independent replay of width <= 7 with a fresh implementation
def run(rule, seed, T):
    tb = [(rule >> i) & 1 for i in range(8)]
    W = len(seed); cells = {i - W // 2 for i, b in enumerate(seed) if b}; out = [int(0 in cells)]
    for _ in range(T):
        lo, hi = min(cells) - 1, max(cells) + 1
        cells = {x for x in range(lo, hi + 1) if tb[4 * ((x - 1) in cells) + 2 * (x in cells) + ((x + 1) in cells)]}
        out.append(int(0 in cells))
    return out
import itertools
for rule in (30, 90, 150, 210, 60):
    hits = 0
    for W in range(1, 8):
        for bits in itertools.product((0, 1), repeat=W):
            if not bits[0] or not bits[-1]: continue
            c = run(rule, bits, 400)
            per = next((p for p in range(1, 13) if all(c[t] == c[t + p] for t in range(150, 400 - p))), None)
            if per is not None and per > 1: hits += 1
    assert (hits > 0) == (rule == 60), (rule, hits)
# corrupted-input control: a fake hit for Rule 90 must be rejected
bad = json.loads(json.dumps(r)); bad["rules"]["90"]["hits"] = {"2": 1}
assert not all(bad["rules"][n]["hits"] == {} for n in speed)
files = ["RESULTS.md", "SCOPE.md", "census.py", "census_w10.json", "census_w13.json"]
json.dump(dict(status="pass", corrupted_control_rejected=True,
               artifacts={f: hashlib.sha256((H / f).read_bytes()).hexdigest() for f in files}),
          open(H / "verification.json", "w"), indent=1)
print("pass")
