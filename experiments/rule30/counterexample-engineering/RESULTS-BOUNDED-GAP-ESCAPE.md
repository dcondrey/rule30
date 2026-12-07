# Bounded-gap escape: one replayed greedy collapse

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
| (6, 2) | `1095 --(6,2)--> 247 --(9,8)--> 503 --(8,7)--> 455 --(9,2)--> 1095` |
| (7, 2) | `455 --(7,2)--> 455` |
| (8, 7) | `503 --(8,7)--> 455 --(9,2)--> 247 --(9,8)--> 503` |
| (9, 2) | `455 --(9,2)--> 247 --(9,8)--> 503 --(8,7)--> 455` |
| (9, 4) | `1927 --(9,4)--> 455 --(7,2)--> 1927` |
| (9, 8) | `247 --(9,8)--> 247` |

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
   0  fb4bb2d941e4cf2d7ad99a11a15772689825aefafa45bb4ddf76ebf10f7145b09261d5c34c504d5b
  80  739e7eb04b5ffeef81982ffd2da41ee79a094e9badd0a900a7545625e37981d93191af60343bd48a
 160  d42e8c5989a99696ee31efb15e0868f108423987facc14e5485b25fd5851a2a5ddd8188414f7f5b5
 240  964370a602d58da5c7671d5751359a4bb1b9e36562e407305e04ee1acfc2d5e72b1004cc7033bc24
 320  47bdd6d49faa6e25187628995a6dbc4e713b9bf02f974908a069c31d3459c909fce1236e6b4e1dde
 400  640983047a219762e0aa7b63d5d4b6d676389308c35deb50af14769c4f0ed49d0dc5d1de3aeb8a60
 480  6426bf6da88436e15f175421dc94233bc3c93ff6ca4f601408a1c3b789bc9867b83123a92df244a9
 560  2ca1e9579f1d84ea509e7bc7c757207285d52e68f77dcdbd554f6a086fb7f38b55651a76026c1bcf
 640  80b66f8c6ad0a7a6c58fe861afdbbaf97c02380d3a640be327a9c900cc9cf418f0134a0ae6869a70
 720  c64738019f67826cc5903502ad850939cd03120c01b26cb9984a14823303791bf6d5b4b29bf785a4
 800  0f1a6815e1e85d44ba66a55e35e11f8896ad189f4790917e885ee8d6733fdbe36750e29e2c51b983
 880  e2e18743e8331d957ff7ddd5bd848a4be42cc4fdc49e5c60bfab25fcbe1aa709144db768975e99c2
 960  a56a17ca25e25903dfa04a8f8e366eb524b1b4d8a8353c4f84529706996b8a9c8e95ef230e58142d
1040  10130881870804505cdb4a8787d1bfa7cf1ad7a7e7dbdc377b6a4af8a2ded3e19b67a846be889f74
1120  22d08103492383b16416dabb3258fc0774b17d08011cd7b87e283360c92d61d131ba507a6d762bcd
1200  288f0a629ee567586da7b2e96c7529b0f110d669f6fbbabe0100efd04019d9f6f6a80da3146e3a2d
1280  64a9f3704c695145242803be73e61af7cee82df734253187f995cb25a39691e896e91854e7698a0a
1360  6217cf5eb28ee5bc356fdb3994efc718e0e0b024db04965615eb81308d28f9581277da84485e96b6
1440  5b2b052c14f4093d066361437ca20f9a71c39e0a4540baa266b0b941e6e1e184df750ce307f6a5f8
1520  4aacd15a428a3d63986c3cdc53c8b0dbd861118a9263549d94fe4d73b4cae50b535787610d2ce320
1600  6c4c8d9f0c0f68b33d88f9f6c19b4f7952e13a0ab6811d4c06e12e646e773016f3d6b003c5e5a4d1
1680  1c02df66f4788b3fb81ae568cdeb31f2481e7f0e1f75a33b158dc1eb1d6009decfedfddde2bf13d1
1760  4b3e06ba07ad62e1d3d50ea40b2bba32b88cfd9deac8932c4b6f7cc1db7e95113c0addf23dd3c9b5
1840  15dd5dcf50ddb8ae07dbcbb2018fa3cd72fe4dbdc9331d91c0ff8b2c430ca6a417153ff306e4a415
1920  ac2e461211b90834ab33949afc553b9b9f138f0328d0c382d7e8afb979e8dd33e992852234e01956
2000  7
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
t=28, cells -56..97:
1101111011001110001011000111000100010110001011010111011001110001110101001100110000000011000111011111110010001101100011001000011101000000001101001100000001
t=29, cells -57..98:
110010000101110010110101011001011101101010110100101000101110010110001011110111010000001101011000100000011110110010101101111001100011000000110011110100000111
t=30, cells -58..99:
11011110011010011101001010101110100010010101001111011011010011101010110100001000110000110010101011100001100001011101010010001110101101000011011100001100011001
t=31, cells -59..100:
1100100011100111100011110101010001101111101011110000100100111100010101001100111011010011011101010100100110100110100010111110110001010011001100100100110101101111
t=32, cells -60..101:
110111101100111000101100001010110110010000010100010011111111000101101011110111000100111100100010101111111001111001101101000001010110111101110111111111001010010001
```

The local bit equations around the failure are shown next. Each entry is
`left,center,right -> output`, applying l XOR (c OR r).

| Update | Cell -2 | Cell -1 | Cell 0 | Cell 1 | Cell 2 |
| --- | --- | --- | --- | --- | --- |
| 28 -> 29 | `110 -> 0` | `100 -> 1` | `001 -> 1` | `011 -> 1` | `111 -> 0` |
| 29 -> 30 | `101 -> 0` | `011 -> 1` | `111 -> 0` | `110 -> 0` | `100 -> 1` |
| 30 -> 31 | `101 -> 0` | `010 -> 1` | `100 -> 1` | `001 -> 1` | `011 -> 1` |
| 31 -> 32 | `001 -> 1` | `011 -> 1` | `111 -> 0` | `111 -> 0` | `110 -> 0` |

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
