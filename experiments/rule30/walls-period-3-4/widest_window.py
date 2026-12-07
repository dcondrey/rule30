"""Which seeds need a window wider than 24: family membership of the seeds that never enter D_24.

Usage: uv run --offline --no-project python widest_window.py WORD CENSUS.csv OUT.json
Reads the per-seed CSV of a census run with L = 24, takes the seeds with status O (no D_24 entry within the
horizon), and finds for each the first block time at which its row lies in a member of the cap families of
../safe-invariant-multi/ (A^m X, 000 A^m X, B^m Y at 0011; D^m Z, 0 D^m Z at 0001), using that directory's
matcher read-only. Family membership certifies the seed (closure checked there by family_check.py); the window of
the member is len(prefix) + 7 m + cap window. Reports the (family, m) counts, the windows, and example seeds.
"""
import sys, csv, json
sys.dont_write_bytecode = True  # import the matcher read-only, without writing a cache next to it
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "safe-invariant-multi"))
import family_census as fc  # noqa: E402

word, fn, out = sys.argv[1], sys.argv[2], sys.argv[3]
drive, fams = fc.DRIVES[word], fc.FAMS[word]
caps = {name: (len(pre), L) for pre, rep, (cap, L), name in fams}
seeds = [int(r["seed"]) for r in csv.DictReader(open(fn)) if r["status"] == "O"]
counts, examples, never = {}, {}, []
for seed in seeds:
    row, hit = seed, None
    for t in range(4 * 4096):
        if t % 4 == 0:
            hit = fc.member(row, fams)
            if hit:
                break
        row = ((row << 1) | drive[t % 4]) ^ (row | (row >> 1))
    if hit is None:
        never.append(seed); continue
    name, m = hit
    plen, L = caps[name]
    key = f"{name} m={m} window={plen + 7 * m + L}"
    counts[key] = counts.get(key, 0) + 1
    examples.setdefault(key, [])
    if len(examples[key]) < 5:
        examples[key].append(dict(seed=seed, entry_time=t))
res = dict(word=word, source=fn, seeds_without_D24_entry=len(seeds), family_counts=counts, examples=examples,
           no_family_entry_within_16384_steps=never)
json.dump(res, open(out, "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != "examples"}, indent=1))
for k, v in examples.items():
    print(k, v[:3])
