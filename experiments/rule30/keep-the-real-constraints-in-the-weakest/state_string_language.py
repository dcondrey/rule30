"""Is the language of state strings s(W) = section string of block_section(W) finite-type/regular?

Prepending symbol q to W' gives s(qW') = e_q . s(W') with e_q = end state of start(q) along J(W').
Test: is the pair (e_1,e_2) a function of the leftmost k states of s(W')? Smallest k that
is consistent over all binary W' of length <= LMAX (a necessary condition for a
k-window (sliding block) generator of the state-string language).
"""
import sys, json
from itertools import product
from pathlib import Path
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'p1-period2-invariant'))
from endpoint_section_machine import block_section

LMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 14
rows = []
for n in range(1, LMAX+1):
    for w in product((1, 2), repeat=n):
        sec = block_section(w)[1]
        e = tuple(block_section((q,)+w)[1][0] for q in (1, 2))
        rows.append((sec, e))
out = {}
for k in range(1, 11):
    tab, bad = {}, 0
    for sec, e in rows:
        key = sec[:k]
        if tab.setdefault(key, e) != e: bad += 1
    out[k] = {'windows': len(tab), 'conflicts': bad}
print(json.dumps(out))
