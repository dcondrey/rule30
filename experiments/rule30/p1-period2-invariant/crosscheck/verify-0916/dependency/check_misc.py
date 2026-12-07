"""Loose ends: (a) n = 1, 2 word counts (the 1,992 total of section 2.5); (b) the two n = 18 forward/oldest
witnesses of section 2.5; (c) the n = 18 first kill witness of section 2.3; (d) the second non-saturating
word at n = 17, c = 2 (22212121212121212), which the document does not mention; (e) at every forced step
exactly one of s = 1, 2 gives H(T[u][n]) = 1, so the forced symbol is unique (corollary of P1.H), checked on
all hard-core W, n <= 12, along every forced step and one step past the run."""
import sys
from ref_core import hardcore_words, analyse, forced_run, triangle, next_column, cell, hall_deficiency, Hb, s

fails = []
tot = 0
for n in (1, 2):
    for W in hardcore_words(n):
        for c in (2, 3):
            a = analyse(W, c)
            if a is not None:
                tot += 1
                print(f"(a) n={n} W={s(W)} c={c} run={a['r']} forced={s(a['Q'])} matching={a['m']} D={a['D']}")
print(f"(a) (word, c) pairs with a run at n <= 2: {tot}  (document total 1,992 at n <= 14 minus 1,988 from the table rows n = 3..14 -> expects 4)")
if tot != 4:
    fails.append(("a", tot))

for Wtxt in ("122121212122121212", "222121212122121212"):
    W = tuple(map(int, Wtxt))
    a = analyse(W, 2)
    ok = a["r"] == 6 and s(a["Q"]) == "212222" and a["m"] == 6 and a["greedy"][("forward", "oldest")] < 6 and a["greedy"][("size", "oldest")] == 6
    print(f"(b) W={Wtxt} c=2 run={a['r']} forced={s(a['Q'])} matching={a['m']} forward/oldest={a['greedy'][('forward','oldest')]} size/oldest={a['greedy'][('size','oldest')]} {'ok' if ok else 'FAIL'}")
    if not ok:
        fails.append(("b", Wtxt))

W = tuple(map(int, "121212121212121221"))
a = analyse(W, 2)
ok = a["r"] == 8 and a["m"] == 8 and a["fresh"] == 2 and sum(1 for x in W if x == 2) == 9
print(f"(c) W=121212121212121221 c=2 run={a['r']} #2={sum(1 for x in W if x == 2)} matching={a['m']} fresh@{a['fresh']} {'ok' if ok else 'FAIL'}")
if not ok:
    fails.append(("c",))

W = tuple(map(int, "22212121212121212"))
a = analyse(W, 2)
print(f"(d) W=22212121212121212 c=2 run={a['r']} forced={s(a['Q'])} #2={sum(1 for x in W if x == 2)} matching={a['m']} "
      f"Hall deficiency={hall_deficiency(a['adj'], a['r'])} fresh@{a['fresh']} nested@{a['nested']} greedy-run "
      + ", ".join(f"{so}/{pk} {v - a['r']}" for (so, pk), v in a["greedy"].items()))
for j, Dj in enumerate(a["D"]):
    print(f"      step {j}: D_j={Dj} 2pos={a['adj'][j]}")
print(f"      union of 2-positions read: {sorted(set().union(*a['adj']))}")

both = 0
steps = 0
for n in range(1, 13):
    for W in hardcore_words(n):
        for c in (2, 3):
            r, Q, T = forced_run(W, c)
            for j in range(r + 1):
                u = n + j
                hs = [Hb(next_column(T[u - 1], u, x)[n + u + 1]) for x in (1, 2)]
                steps += 1
                if hs[0] == hs[1]:
                    both += 1
print(f"(e) forced-step candidates with equal H for s = 1 and s = 2: {both} of {steps} (P1.H predicts 0)")
if both:
    fails.append(("e", both))
print("RESULT:", "ALL PASS" if not fails else f"FAILURES {fails}")
sys.exit(1 if fails else 0)
