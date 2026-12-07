"""Second pass of the all-words sustain measurement (PREREGISTRATION.txt, amendment): continue each word's
top phases from W0+1 to Wmax, appending one JSON line per result (no witness rows).
Usage: sustain_ext.py LOG W0 WMAX HOURS WORKERS OUT [--dry]"""
import sys, re, json, time, os, multiprocessing
from concurrent.futures import ProcessPoolExecutor, as_completed
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "finite-row-sustain"))
from sustain_sat import solve_T

log, W0, WMAX, HOURS, WORKERS, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
MARGIN = 4
last = {}
for l in open(log):
    m = re.search(r"rule 30 (\d+) f(\d+) W=(\d+) T=(-?\d+) (\w+)", l)
    if m and m[5] == "exact" and int(m[3]) == W0:
        last[(m[1], int(m[2]))] = int(m[4])
words = {}
for (w, f), T in last.items(): words.setdefault(w, {})[f] = T
keep = {}
for w, d in words.items():
    if len(d) != len(w): continue          # not every phase reached W0: no basis to prune
    best = max(d.values())
    for f, T in d.items():
        if T >= best - MARGIN: keep[(w, f)] = T
print(f"words with every phase at W={W0}: {len(words)}; chains kept {len(keep)} of {sum(len(w) for w in words)}", flush=True)
if "--dry" in sys.argv: raise SystemExit
deadline = time.time() + HOURS * 3600
def job(k, W, T_lo):
    return solve_T(30, k[0], k[1], W, T_lo, 4000, min(deadline, time.time() + 5400))
frontier = {k: (W0 + 1, T) for k, T in keep.items()}
with ProcessPoolExecutor(WORKERS, mp_context=multiprocessing.get_context("fork")) as ex, open(out, "a") as fh:
    futs = {}
    def submit(k):
        W, T_lo = frontier[k]
        if W <= WMAX and time.time() < deadline: futs[ex.submit(job, k, W, T_lo)] = k
    for k in sorted(frontier, key=lambda k: -len(k[0])): submit(k)
    while futs:
        for fut in as_completed(list(futs)):
            k = futs.pop(fut)
            try: r = fut.result()
            except Exception as e: fh.write(json.dumps(dict(word=k[0], phase=k[1], error=repr(e))) + "\n"); fh.flush(); break
            fh.write(json.dumps(dict(word=r["word"], phase=r["phase"], W=r["W"], T=r["T"], status=r["status"], seconds=r["seconds"])) + "\n"); fh.flush()
            if r["status"] == "exact": frontier[k] = (r["W"] + 1, r["T"]); submit(k)
            break
print("finished", flush=True)
