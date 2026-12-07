"""Item 6: is (1000010)^22 (length 154) in R?  One CaDiCaL query on the complete right light cone
by the archive decider constant_tail_right_filter.right_trace_realizable (joint_mortality /
mortality_sat encoding), cross-checked by the independent Tseitin cone of r_exact_sat.Cone.
Positive control: (1000010)^21, in R from the vacuum orbit.  Then the longest realizable prefix
of (1000010)^22 between lengths 147 and 154."""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
P1 = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, P1)
sys.path.insert(0, os.path.join(P1, "uc", "r1-hardcore"))
from constant_tail_right_filter import right_trace_realizable  # noqa: E402
from r_exact_sat import Cone  # noqa: E402

BLOCK = "1000010"
for n in (21, 22):
    w = BLOCK * n
    t = time.time()
    a = right_trace_realizable(w)
    ta = time.time() - t
    t = time.time()
    cone = Cone(len(w))
    b = cone.realizable(w)
    tb = time.time() - t
    cone.close()
    print(f"(1000010)^{n} length {len(w)}: archive decider {'SAT' if a else 'UNSAT'} ({ta:.2f}s); r_exact_sat.Cone {'SAT' if b else 'UNSAT'} ({tb:.2f}s)")
    assert a == b, "deciders disagree"
w22 = BLOCK * 22
best = None
for L in range(147, 155):
    cone = Cone(L)
    ok = cone.realizable(w22[:L])
    cone.close()
    print(f"  prefix length {L}: {'SAT' if ok else 'UNSAT'}")
    if ok:
        best = L
    else:
        break
print(f"longest realizable prefix of (1000010)^22 among lengths 147..154: {best}")
last = 22
for n in range(23, 61):
    w = BLOCK * n
    t = time.time()
    cone = Cone(len(w))
    ok = cone.realizable(w)
    cone.close()
    print(f"(1000010)^{n} length {len(w)}: {'SAT' if ok else 'UNSAT'} ({time.time() - t:.2f}s)", flush=True)
    if not ok:
        break
    last = n
print(f"(1000010)^n in R for all n <= {last}" + ("" if last == 60 else f"; (1000010)^{last + 1} is not in R"))
