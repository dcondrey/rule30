A) NONLOCAL CONSUMER — completed-directory / suspended-stack linear closure

First read, fixed before testing: for n=1024,a=704,m=32,j=0,
probe the completed outer-XOR directory entry R(704,32,0), then the
completed parent entry D(704,64,0). These are reads before initializing
D(704,32,-32) or D(704,32,32), and before any product leaf. A missing
entry is UNKNOWN, never zero. Also probe the two outer entries and scan
the complete directory and suspended ancestor equations. No four-state
or five-state payload, clock-residue rule, or scaled-start rule is used.

Uniform transport: put U=D(a,m,j-m), E=D(a,m,j), V=D(a,m,j+m),
T=D(a+m,m,j), P=D(a,2m,j). The stack carries the exact relation
P XOR U XOR E XOR V XOR T=0. Every ancestor carries its own instance
of equation (46); the root cell carries equation (45). Completed
directory entries supply scalar equations K=value. Source-boundary
zeros and the three time-zero source cells are completed without
product initialization. Read all these equations, cancel identical
keys over GF(2), and reduce the target U XOR V against their row span.
Return the determined scalar if reduction has zero residual. In
particular, a completed P,E,T gives R=P XOR E XOR T. A completed R
entry gives it directly. Otherwise return UNRESOLVED and backtrack;
there is no guessed outer XOR and no recursive fallback.

The intended saving is to delete the two outer requests after deriving
their combined correction, before creating their descendants. This is
nonlocal: it can use any completed directory entry and every suspended
ancestor relation, rather than only a current payload or stack depth.
Duplicate pending keys are canceled before evaluation. Directory keys
include exact absolute starts, widths, and sites; they are equality and
scheduling data, not an oracle mapping a clock to its singleton value.

The first gate is whether this exact directory/stack closure determines
R in a cold query. The scheduler follows the requested center interval
from D(0,n,0), deferring sibling evaluation and retaining their exact
symbolic keys. At the requested parent it reads the directory and all
stack equations. This is a legitimate pending-first cold schedule, not
a snapshot of the existing evaluate-every-child scheduler. Nothing is
prepopulated from a reference orbit. Stack children are growing D keys,
not initialized product leaves. The first isolated test is 704->768;
the separately requested 512->544 test is diagnostic only if the first
gate fails. No recursive consumer is implemented before a gate PASS.

Charge: binary input and initial keys cost O(b), b=bitlength(n).
If S keys/frames/entries are touched, creation of every child and frame,
key copying, arithmetic on O(b)-bit metadata, directory traversal,
stack scans, and readout must all be paid. Sparse elimination has the
conservative bound O(S^3 b) bit operations and O(S^2 b) stored bits;
paid ordered directories add O(S log(S+1)) word operations per scan.
Even an exact-key-only implementation must charge each scan, not just
the depth. For this first gate S=O(log n), so the isolated gate is
polylogarithmic, but it must actually determine R. A complete consumer
would need a bound on ALL such operations and successful cold
initialization, yielding o(n), or at least fewer than n/2 initialized
correction records on every dyadic query. Neither is assumed. If this
gate is UNRESOLVED, the outcome is B) KILL of this reuse route, not A)
a successful sublinear consumer. Supplying P or a precomputed R table
without charging its construction would invalidate the test.

Verification uses original singleton Rule 30 truth-table evolution and
separate Rule 150 shadow evolution. These reference rows never enter
the transport. An ambiguity certificate is a null vector of the read
equations which changes R and fixes all completed entries, E and Q.
Its second algebraic completion is not claimed to be a second Rule 30
orbit. Thus a KILL excludes this preregistered directory/stack linear
closure on this cold schedule, not every possible nonlocal algorithm.
