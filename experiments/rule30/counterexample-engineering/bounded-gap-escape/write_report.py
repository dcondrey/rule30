from __future__ import annotations

import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
DESTINATION = HERE.parent / "RESULTS-BOUNDED-GAP-ESCAPE.md"


def main():
    cycles = json.loads((HERE / "cycles.json").read_text())
    lift = json.loads((HERE / "lift.json").read_text())
    verification = json.loads((HERE / "verification.json").read_text())
    table = (HERE / "digits.txt").read_text().rstrip()
    cycle_rows = []
    for group in cycles["live_components"]:
        for label, witness in zip(group["labels"], group["cycle_witnesses"]):
            text = str(witness[0][0])
            for source, target, gap, death in witness:
                text += f" --({gap},{death})--> {target}"
            cycle_rows.append(f"| {tuple(label)} | `{text}` |")
    snapshots = []
    for row in lift["incoming_and_four_full_updates"]:
        snapshots.append(f"t={row['time']}, cells {row['low_cell']}..{row['high_cell']}:\n{row['bits_left_to_right']}")
    equations = []
    for step in lift["bit_equations"]:
        cells = {row["cell"]: row for row in step["equations"]}
        values = ["".join(map(str, cells[j]["inputs"])) + " -> " + str(cells[j]["output"]) for j in range(-2, 3)]
        equations.append(f"| {step['time']} -> {step['time'] + 1} | " + " | ".join(f"`{value}`" for value in values) + " |")

    text = r"""# Bounded-gap escape: one replayed greedy collapse

2026-10-12. **Outcome B for the specified construction:** after granting its
entire common first-cycle prefix as finite left data, the first digit the
two cycle choices can affect is b_7. Its two possible values are 9 and 14;
neither is zero. The zero-extension attempt at C_7 fails in one four-step
block, with an explicit complete incoming row and all four updates below.
This is a failure of that greedy zero-extension, not an exclusion of every
later finite cutoff. The replay is at physical times 28..32.

## 1. First working bound and fixed head word

Only B=9 was tested. Its birth-image return graph has 105 vertices and
1,318 labelled edges. A label (g,d) means a gap of g blocks with d initial
one-heads followed by g-d zero-heads. There is exactly one SCC containing
cycles:

    {247,455,503,759,823,967,1095,1463,1479,1607,1623,1783,1927,1975,1991}.

Its distinct gap labels are {6,7,8,9}; its full labels and a cycle through
each label are listed here. The full graph was reconstructed independently
from scalar Rule 30 updates, then its recurrent SCCs were checked by
mutual reachability, without importing the producer's SCC algorithm.

| Label (gap, one-run length) | Explicit return cycle |
| --- | --- |
__CYCLES__

Choose two self-return cycles at prefix 455:

    P: 455 --(7,2)--> 455, emitting 1100000,
    Q: 455 --(9,2)--> 455, emitting 110000000.

Their projected block-state paths are:

    P: 455,433,866,1738,322,114,94,455
    Q: 455,433,866,202,1250,970,66,114,94,455

The fixed infinite schedule, chosen before lifting, is

    P Q P Q Q P Q Q Q P Q Q Q Q ... = concatenation of P Q^n, n=1,2,... .

Equivalently, stage n begins at a_n=7(n-1)+9(n-1)n/2. Births are at
a_n and a_n+7+9j for 0<=j<n; e is one at each such birth and the following
block, zero elsewhere. All gaps are seven or nine, with infinitely many
nines. The gap word is not eventually periodic: sevens recur infinitely
but are separated by unbounded numbers of nines. An eventually periodic
head word would have an eventually periodic birth-gap word. This fixes e
for the whole task; its 2,001 computed heads are saved in `digits.json`.

The paths above are projected paths, not asserted lifts. Their four-bit
extension witnesses are in [cycles.json](bounded-gap-escape/cycles.json).
The one-row lift attempted below uses precisely this fixed e.

## 2. Exact inverse digits and the complete table

Let c=(0011)^infinity and h have blocks (e_k,1,0,0). Inverse columns are

    z_0(t)=c(t),
    z_1(t)=c(t+1) XOR c(t) XOR h(t),
    z_j(t)=z_(j-1)(t+1) XOR (z_(j-1)(t) OR z_(j-2)(t)), j>=2.

Thus z_1 has blocks (e_k,0,0,1). The digit convention is exactly

    C_N = sum_{j=1}^{4N} z_j(0)*2^(j-1),
    b_N = sum_{j=1}^4 z_(4N+j)(0)*2^(j-1),
    C_(N+1)=C_N+2^(4N)*b_N.

The inverse cone shows that b_N depends only on e_0,...,e_N; no later
cycle or tail can change it. This was checked by separately computing
the complete scalar inverse cone to depth 8,004 and comparing every
digit with the packed implementation. The table includes N=0..2000,
inclusive: one hexadecimal character per digit, with the first N at the
left of each line. There are 1,869 nonzero digits in this finite table;
that count is not an inference about all later digits.

```text
__DIGITS__
```

## 3. Greedy choices, with e unchanged

Fixing e and changing its cycle schedule mid-lift would be incompatible
instructions. No such change was made. Instead, at the first effective
choice the greedy attempt is given both P and Q as alternatives, even
though the fixed schedule selects P. Neither kills the digit, so the
collapse does not depend on denying the alternative Q.

Both cycles share their first seven heads, 1100000. Their first different
head is e_7: P has ended, so the next cycle starts with one; Q is still
running, so its head is zero. Grant the entire common forced finite
prefix as initial left data, rather than demanding zero initial digits:

    (b_0,...,b_6)=(15,11,4,11,11,2,13),
    C_7=220968127=0xD2BB4BF.

The next digit has only these two possibilities:

| Choice at the first cycle | Common earlier heads | e_7 | b_7 | Zero-suffix extension |
| --- | --- | --- | --- | --- |
| P, then either next cycle | 1100000 | 1 | 9 = binary 1001 | rejected |
| Q, continuing its first cycle | 1100000 | 0 | 14 = binary 1110 | rejected |

The actual greedy log therefore stops at its first effective comparison:
`P -> 9; Q -> 14; zero options = NONE`. It does not switch e or claim
to continue a successful greedy construction. The full fixed schedule
has 227 cycle-start choices through block 2000, all recorded in
[choices.csv](bounded-gap-escape/choices.csv), including their immediate
digit and first distinguishing digit under each alternative. Entries
after this collapse are counterfactual diagnostics of the already fixed
word, not executed greedy choices or spliced trajectories.

The two branch values force these time-zero cells:

| Cell | P branch, e_7=1 | Q branch, e_7=0 | Zero exterior of C_7 |
| --- | --- | --- | --- |
| -29 | 1 | 0 | 0 |
| -30 | 0 | 1 | 0 |
| -31 | 0 | 1 | 0 |
| -32 | 1 | 1 | 0 |

In particular cell -32 is one under **both** alternatives. Every initial
cell -1 through -28 is already fixed by the common previous blocks.
Changing later heads cannot affect this digit. A repair must add nonzero
left data beyond C_7; it cannot be obtained by a cycle choice that kills
b_7. This identifies exactly the failed zero-extension step and its
scope; it does not assert that a later cutoff has also failed.

## 4. One initial right row, then only G

One finite right row was chosen and committed before its replay:

    R_0=315916366466254260679,
    R_0 mod 2048=455,
    R_(k+1)=B_1 B_1 B_0 B_0(R_k),
    B_c(R)=((R<<1) OR c) XOR (R OR (R>>1)).

Its exterior is zero. A single Boolean initial row and complete shrinking
forward cone produced this seed, constrained to the fixed e through block
17. Direct replay of the complete growing row verified those heads;
the row was not reselected or extended after commitment. The immutable
seed record is [committed_seed.json](bounded-gap-escape/committed_seed.json).

Combine it with the finite left row C_7 and center zero. Physical positions
increase left to right in this initial row; zeros are understood outside:

    cells -28..-1: 1101001010111011010010111111
    cell 0:       0
    cells 1..69:  111000111001001001101100100001001000000110100110000111000000010010001

All prior center values, through t=28 inclusive, equal 0011 repeated,
and the heads at block boundaries through block 7 equal the fixed e.
This is checked by original-rule evolution of that one complete initial
row, not by assembling left and right histories from different rows.
The next section replays its first failure.

## 5. The single collapse block, bit by bit

Here is the complete incoming row at t=28 followed by its four **actual**
Rule 30 updates. These are not clamped-center rows. Each line gives the
complete stored interval, with zero exterior; bits run from the lowest
to the highest cell.

```text
__ROWS__
```

The local bit equations around the failure are shown next. Each entry is
`left,center,right -> output`, applying l XOR (c OR r).

| Update | Cell -2 | Cell -1 | Cell 0 | Cell 1 | Cell 2 |
| --- | --- | --- | --- | --- | --- |
__EQUATIONS__

In particular the incoming triple at cell 0 is 001, so

    X_29(0)=0 XOR (0 OR 1)=1,

where the fixed center drive requires zero. This is the first center
failure. The complete four-step calculation contains 636 bit equations,
all listed in [four_updates.tsv](bounded-gap-escape/four_updates.tsv) and
independently checked against the packed full-row update. The actual
center values at t=28..32 are 0,1,0,1,0; required values are 0,0,1,1,0.

The alternative Q cannot repair the same zero-extension, even if its
different head is allowed. Evolving the unchanged finite left row under
the required center gives column -1 at t=28..31 equal to 0,1,1,1.
Allow e_7=0 instead of one. Then center t=29 can be zero, but A0 forces
right cell 1 at t=29 to be one, while left cell -1 is already one:

    X_30(0)=1 XOR (0 OR 1)=0,

where the required value is one. Farther right cells cannot affect either
of these two local equations. Thus e_7=1 fails at t=29, and e_7=0 fails
at t=30: every binary next-head alternative is excluded for this same
zero-exterior C_7. This is the replayed block behind digits 9 and 14.

## 6. Reproduction and exact result

All proof checks and replays use only the Python standard library:

```sh
uv run --offline --no-project python experiments/rule30/counterexample-engineering/bounded-gap-escape/construction.py
uv run --offline --no-project python experiments/rule30/counterexample-engineering/bounded-gap-escape/lift.py --verify
uv run --offline --no-project python experiments/rule30/counterexample-engineering/bounded-gap-escape/verify.py
```

`lift.py` reuses the committed initial seed when it exists. Its initial
seed-generation branch uses z3-solver 5.1.0; rerunning the construction
does not generate a replacement seed. The independent verification checks
all cyclic labels, all 2,001 digits, the recorded choices, and every bit
of the collapse block. Its saved result is
[verification.json](bounded-gap-escape/verification.json).

Only B=9 was used, e was never changed, and the one finite full row was
not spliced. The reported outcome is **B: the greedy zero-extension at
C_7 collapses at block 7**, witnessed above by the full t=28..32 replay.
"""
    text = text.replace("__CYCLES__", "\n".join(cycle_rows))
    text = text.replace("__DIGITS__", table)
    text = text.replace("__ROWS__", "\n".join(snapshots))
    text = text.replace("__EQUATIONS__", "\n".join(equations))
    assert verification["digits_checked"] == 2001 and verification["full_update_bit_equations"] == 636
    DESTINATION.write_text(text.lstrip())
    print(DESTINATION)


if __name__ == "__main__":
    main()
