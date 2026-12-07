"""Skein-type involution on the disjoint path systems of the leading Hankel minors (Rule 30 lift).
Event: two one-cell strands at adjacent positions p, p+1 at time t that occupy {p, p+1} again at time t+1,
either crossed or both staying. Swapping crossing <-> double stay at the FIRST such event (ordered by time,
then position) is an involution with the same vertex set, so all systems with an event cancel mod 2.
Reports, for N = 2, 3: total systems, systems with an event, survivors, parity, determinant.
Writes skein_check.json."""
import json
from itertools import permutations, product
from lift_check import make_K, ROOT, det2, centre

K = make_K(30); c = centre(30, 8)
def paths(length):
    ps = [[ROOT]]
    for _ in range(length): ps = [p + [u] for p in ps for u in K(p[-1])]
    return [p for p in ps if p[-1] == ROOT]
def first_event(strands):
    """strands: list of dict time -> monomial. Return (t, p) of first event or None."""
    times = sorted({t for s in strands for t in s})
    for t in times:
        pos = {}
        for i, s in enumerate(strands):
            if t in s and t + 1 in s and len(s[t]) == 1 and len(s[t + 1]) == 1:
                pos.setdefault(next(iter(s[t])), []).append(i)
        for p in sorted(pos):
            if p + 1 in pos:
                i, j = pos[p][0], pos[p + 1][0]
                a0, a1 = next(iter(strands[i][t])), next(iter(strands[i][t + 1]))
                b0, b1 = next(iter(strands[j][t])), next(iter(strands[j][t + 1]))
                if {a1, b1} == {p, p + 1}: return (t, p)
    return None
out = {}
for N in (2, 3):
    total = events = 0; survivors = []
    for perm in permutations(range(N)):
        fams = [paths(j + perm[j]) for j in range(N)]
        for combo in product(*fams):
            strands = [dict(zip(range(-j, perm[j] + 1), combo[j])) for j in range(N)]
            seen = set(); ok = True
            for s in strands:
                vs = set(s.items())
                if seen & vs: ok = False; break
                seen |= vs
            if not ok: continue
            total += 1
            if first_event(strands) is not None: events += 1
            else: survivors.append([[sorted(m) for m in combo[j]] for j in range(N)])
    det = det2([[c[i + j] for j in range(N)] for i in range(N)])
    out[N] = dict(total=total, with_event=events, survivors=len(survivors), parity_survivors=len(survivors) & 1, det=det,
                  survivor_examples=survivors[:6])
    print(N, {k: v for k, v in out[N].items() if k != "survivor_examples"})
json.dump(out, open("skein_check.json", "w"), indent=1)
