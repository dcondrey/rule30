"""Referee's independent sweep of (L-fresh), (L-nested), (L-order) over every hard-core W (no 11), both c,
for n in the list given on the command line.  Prints the same columns as the document's table 2.3
(words with run >= 1, sat, fresh fails, kill = fresh fails on saturating words, nested fails), the per-order
counts 'below the maximum matching' and 'fails on saturating words', the first witnesses in enumeration
order, and compares with the document's table where it has a row.  Exit 1 if a table row disagrees or if
size/oldest falls below the maximum matching anywhere."""
import sys
from ref_core import hardcore_words, analyse, ORDERS, s

DOC = {  # n: (c2 words, sat, fresh, kill, nested, c3 words, sat, fresh, kill, nested)
    3: (1, 1, 0, 0, 0, 4, 2, 2, 0, 2), 4: (5, 5, 2, 2, 2, 1, 1, 1, 1, 1), 5: (2, 2, 0, 0, 0, 6, 6, 2, 2, 2),
    6: (9, 9, 1, 1, 1, 10, 10, 0, 0, 0), 7: (14, 13, 5, 4, 5, 19, 17, 11, 9, 10), 8: (18, 18, 12, 12, 10, 21, 19, 5, 3, 1),
    9: (24, 24, 0, 0, 0, 41, 36, 11, 6, 11), 10: (47, 47, 8, 8, 8, 64, 62, 13, 11, 13), 11: (98, 98, 12, 12, 9, 98, 98, 29, 29, 19),
    12: (140, 140, 36, 36, 12, 137, 137, 25, 25, 22), 13: (209, 209, 36, 36, 24, 269, 269, 42, 42, 21),
    14: (371, 371, 77, 77, 47, 380, 380, 84, 84, 57), 18: (2819, 2819, 458, 458, 216, 2625, 2625, 327, 327, 168)}

ns = [int(x) for x in sys.argv[1:]]
bad = []
for n in ns:
    st = {c: dict(words=0, sat=0, fresh=0, kill=0, nested=0, below={o: 0 for o in ORDERS}, ofail={o: 0 for o in ORDERS},
                  minslack=99) for c in (2, 3)}
    first = {}
    for W in hardcore_words(n):
        for c in (2, 3):
            a = analyse(W, c)
            if a is None:
                continue
            t = st[c]
            t["words"] += 1
            sat = a["m"] >= a["r"]
            t["sat"] += sat
            t["minslack"] = min(t["minslack"], a["m"] - a["r"])
            if not sat:
                first.setdefault(("short", c), a)
            if a["fresh"] is not None:
                t["fresh"] += 1
                first.setdefault(("fresh", c), a)
                if sat:
                    t["kill"] += 1
                    first.setdefault(("kill", c), a)
            if a["nested"] is not None:
                t["nested"] += 1
                first.setdefault(("nested", c), a)
            for o, v in a["greedy"].items():
                if v < a["m"]:
                    t["below"][o] += 1
                    first.setdefault(("below-max", o, c), a)
                    if o == ("size", "oldest"):
                        bad.append(("size/oldest below max", n, s(W), c, a["r"], a["m"], v))
                if sat and v < a["r"]:
                    t["ofail"][o] += 1
                    first.setdefault(("order-fail", o, c), a)
    for c in (2, 3):
        t = st[c]
        print(f"n={n} c={c}: words {t['words']} sat {t['sat']} fresh {t['fresh']} kill {t['kill']} nested {t['nested']} min(m-r) {t['minslack']}; "
              + "below-max " + ", ".join(f"{so}/{pk} {v}" for (so, pk), v in t["below"].items())
              + "; fail-on-sat " + ", ".join(f"{so}/{pk} {v}" for (so, pk), v in t["ofail"].items()), flush=True)
    row = tuple(st[c][k] for c in (2, 3) for k in ("words", "sat", "fresh", "kill", "nested"))
    if n in DOC:
        ok = row == DOC[n]
        print(f"   table row n={n}: {'agrees' if ok else 'DISAGREES'} referee {row} document {DOC[n]}")
        if not ok:
            bad.append(("table", n, row, DOC[n]))
    for key in sorted(first, key=str):
        a = first[key]
        print(f"   first {key}: W={s(a['W'])} c={a['c']} run={a['r']} forced={s(a['Q'])} matching={a['m']} fresh@{a['fresh']} nested@{a['nested']} "
              + "greedy " + ", ".join(f"{so}/{pk} {v}" for (so, pk), v in a["greedy"].items()))
        if key[0] in ("kill", "short", "below-max"):
            for j, Dj in enumerate(a["D"]):
                print(f"      step {j}: D_j={Dj} 2pos={a['adj'][j]}")
print("RESULT:", "ALL PASS" if not bad else f"PROBLEMS {bad}")
sys.exit(1 if bad else 0)
