"""Leading 7-block automaton: for a block w (7 cells) and inner row u,
G(w + 128 u) = w' + 128 (G(u) XOR q), w' a function of (w, u mod 16), q < 16 a function of
(w, u mod 256). Explore blocks reachable from P = 50; record transparency (q == 0) and parity."""
import json
from dev_lib import G

def table(w):
    nxt, qs = {}, {}
    for u in range(256):
        r = G(w + 128 * u)
        wp, X = r & 127, r >> 7
        q = X ^ G(u)
        assert q < 16, (w, u, q)
        nxt.setdefault(u & 15, set()).add(wp)
        qs.setdefault(u & 15, set()).add(q)
        assert len(nxt[u & 15]) == 1
    return {a: next(iter(s)) for a, s in nxt.items()}, qs

seen, todo, info = set(), [50], {}
while todo:
    w = todo.pop()
    if w in seen:
        continue
    seen.add(w)
    nxt, qs = table(w)
    transparent = sorted(a for a in qs if qs[a] == {0})
    info[w] = dict(word=format(w, "07b")[::-1], odd=w & 1, succ=sorted(set(nxt.values())),
                   transparent_inputs=transparent)
    todo.extend(nxt.values())
odd = [w for w in seen if w & 1]
heal = [w for w in seen if 50 in info[w]["succ"]]
print(len(seen), "blocks reachable from P; odd:", len(odd), "; with P as a successor:", len(heal))
print("P:", info[50]); print("90:", info[90])
print("fully transparent-on-even blocks:", [w for w in seen if all(a in info[w]["transparent_inputs"] for a in range(0, 16, 2))])
json.dump({str(k): v for k, v in sorted(info.items())}, open("dev_block_graph.json", "w"), indent=1)
