# Proves X^(4) = {e : no 00, no 11111} as factorial languages: product BFS of the minimal DFA of A_4 against the
# 6-state DFA of the SFT (state = trailing run: 'z' last letter 0, r = trailing ones 0..4, start = 's').
import sys
from monitor import det, minimise
s0, mt = minimise(*det(4))
def sft(q, ch):
    if q == 's': return 'z' if ch == 0 else 1
    if q == 'z': return None if ch == 0 else 1
    if ch == 0: return 'z'
    return None if q == 4 else q + 1
seen = {(s0, 's')}; todo = [(s0, 's')]; bad = 0
while todo:
    a, b = todo.pop()
    for ch in (0, 1):
        na = mt[a][ch]; nb = sft(b, ch)
        if (na < 0) != (nb is None): bad += 1; print("mismatch at", a, b, ch); continue
        if na < 0: continue
        if (na, nb) not in seen: seen.add((na, nb)); todo.append((na, nb))
print(f"product states {len(seen)}, mismatches {bad}")
print("EQUAL" if bad == 0 else "DIFFERENT")
