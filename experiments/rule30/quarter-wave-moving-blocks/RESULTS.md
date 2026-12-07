# Coupled quarter-wave currents in moving singleton strips

The outermost four right-front depths of the singleton orbit supply the
centering term `T/2` up to an explicitly bounded coupled correction. The
next four depths have a different behavior: their current sums to -16 on
every 32-step period while their potential returns. Thus even on the
actual singleton orbit, a fixed moving block need not have bounded
potential-plus-current contribution. This obstructs independent bounded
compensation of the blocks, but leaves cancellation between blocks open.

## 1. Coordinates and retained identity

All sums in this report are ordinary integer or rational sums. Set

\[
s_n=\sin(\pi n/2),\qquad c_n=\cos(\pi n/2),\qquad
E_j(t)=x_{t-j}(t),\quad E_{-1}=E_{-2}=0.
\]

The autonomous right-front prefix rule is

\[
E_j(t+1)=E_j(t)\mathbin\oplus(E_{j-1}(t)\lor E_{j-2}(t)).
\]

Its ordinary integer form is

\[
E_j(t+1)=E_j(t)+E_{j-1}(t)+E_{j-2}(t)-Q_j(t),
\quad Q_j=2E_j(E_{j-1}\lor E_{j-2})+E_{j-1}E_{j-2}.
\]

Here `Q_j(t)=q_(t-j)(x(t))` for the retained current
`q_i=2x_i(x_(i+1) OR x_(i+2))+x_(i+1)x_(i+2)`. The
[retained full identity](../../../docs/rule30/RESULTS-other/RESULTS-quarter-wave-current-target.md)
is `A(T)-T/2=P_T+sum_(t<T)(K_t-1/2)`.

For a fixed depth interval `[a,b]`, define its algebraic moving-strip terms

\[
P_{a,b}(t)=\sum_{j=a}^b s_{t-j}E_j(t),\qquad
K_{a,b}(t)=\sum_{j=a}^b c_{t-j}Q_j(t).
\]

These are contributions to the physical half-row quantities whenever
`t>b`. Earlier physical contributions require the separate restrictions
`t-j>=1` for potential and `t-j>=0` for current.

## 2. Exact moving-boundary divergence

**For every right-front row and every `0<=a<=b`,**

\[
\boxed{P_{a,b}(t+1)-P_{a,b}(t)+K_{a,b}(t)
       =J_a(t)-J_{b+1}(t),}
\]

where

\[
J_h(t)=c_{t-h}E_{h-2}(t)+(c_{t-h}+s_{t-h})E_{h-1}(t).
\]

In particular `J_0=0`. This is an identity for all finite intervals,
with no periodicity assumption. Substitute the integer update above and
use `s_(n+1)=c_n`. The coefficient of each interior bit is
`c_n-s_n+c_(n-1)+c_(n-2)=0`. The four boundary coefficients are exactly
those displayed in `J_a-J_(b+1)`. Summing in time retains the sums of
these boundary fluxes; they are not bounded endpoint charges.

This is the retained integer conservation law expressed with a moving
cutoff. It supplies exact block-to-block accounting, rather than a new
sublinear estimate. In particular, adjacent blocks cancel their common
flux algebraically, but estimating the last moving boundary over the
growing cone is a separate unresolved problem.

## 3. The outer block absorbs the centering term

**For the singleton, the physically restricted outer four-depth terms**
`P_edge(t), K_edge(t)` satisfy, for every `T>=0`,

\[
\eta(T):=P_{\rm edge}(T)+\sum_{0\le t<T}(K_{\rm edge}(t)-1/2)
\quad\text{satisfies}\quad 0\le\eta(T)\le1.
\]

More precisely, `eta(0)=0`, `eta(1)=1/2`, `eta(2)=1`, and for `T>=3`,

\[
\eta(T)=1-\frac{T\bmod2}{2}-\mathbf1_{\{T=2\pmod4\}}.
\]

To prove this, the first four depths are exactly

\[
(E_0,E_1,E_2,E_3)=(1,t\bmod2,t\bmod2,\lfloor t/2\rfloor\bmod2).
\]

This follows directly from the triangular update and the initial prefix
`1000`. The algebraic outer current is `t mod 2`, and its potential on
the four time phases is `(0,0,-1,0)`. Imposing the physical half-row
restriction changes the current only at `t=1`, from 1 to 2; the physical
potential at `t=0,1,2` is `(0,1,0)`. Summing the alternating current and
these initial corrections proves the formula.

If `P_inner=P-P_edge` and `K_inner=K-K_edge`, the full discrepancy is
exactly `eta(T)+P_inner(T)+sum_(t<T)K_inner(t)`. This removes the explicit
centering term, but proving that remaining combined expression is
sublinear would still be P2 itself. No estimate for it is claimed.

## 4. The immediately adjacent block has linear compensated drift

**For every `t0>=8` and every integer `N>=0`, the actual singleton obeys**

\[
\boxed{P_{4,7}(t_0+32N)-P_{4,7}(t_0)
       +\sum_{t=t_0}^{t_0+32N-1}K_{4,7}(t)=-16N.}
\]

Every term is a contribution from positive physical sites. To prove the
claim, the following table is a complete autonomous prefix cycle. Words
are written in increasing depth order. After the last row, the prefix
returns to `10000000`; the phase also returns because 32 is divisible by
four. Thus the table and its current sums repeat for all ordinary time.

```text
t  E_0...E_7  P_4,7  K_4,7
0  10000000    0   0
1  11100000    0   0
2  10011000    0  -2
3  11110110    1  -1
4  10001001    1   0
5  11101111    0  -1
6  10010000    0   0
7  11111100   -1  -3
8  10000011    1   0
9  11100010   -1   0
10 10011011   -1   0
11 11110100    0  -2
12 10001011    1  -2
13 11101100    1   2
14 10010011   -1   0
15 11111110    0  -2
16 10000001    1   0
17 11100001    0   0
18 10011001   -1  -2
19 11110111    1   1
20 10001000    0   0
21 11101110    0   1
22 10010001   -1   0
23 11111101   -1  -1
24 10000010    0   0
25 11100011   -1  -2
26 10011010    0   0
27 11110101    0   0
28 10001010    0  -2
29 11101101    1   0
30 10010010    0   0
31 11111111    0   0
```

The current sum is -16. The potential at the two endpoints is equal.
Equivalently, the divergence identity gives period sums
`sum J_4=-16` and `sum J_8=0`. The nonzero drift is therefore an exact
boundary flux of the moving block. No bounded additional endpoint
potential can cancel a term growing as `-16N`.

This is a counterexample on the actual singleton orbit, hence on the
`J=0` ancestry class, to bounded independent compensation of every
four-depth moving block. It does not refute cancellation between blocks,
an estimate with explicit drift accounting, or P2.

## 5. Compatibility with the biased completed-time control

The [singleton completed-time theorem](../quarter-wave-global-energy/RESULTS.md)
gives times `T_m=2^(12m+2)-15`, `m>=1`, at which the right-front strip of
depths `0..12m+2` has physical potential exactly `-m`. These times are
`1 mod 4`, so the outer block potential is zero. Removing the first four
depths leaves that strip's potential exactly `-m`.

Thus no width-independent instantaneous bound for the remaining moving
strip follows from the outer-layer correction. The control is still
only logarithmic in ordinary time: `m=(log_2(T_m+15)-2)/12`. It does not
contradict a sublinear estimate for the full discrepancy. The present
second-block obstruction is different: width is fixed at four, while
its integrated compensated contribution is linear in elapsed time.

## 6. Verification and remaining obligation

`verify.py` independently compares literal eight-entry Rule 30 evolution
in physical coordinates with packed right-front evolution through time
96, including the full potential/current identity and all early cutoff
corrections. It checks the printed 32-step cycle, its exact return and
period sums. It exhausts the one-step divergence identity on all 256
eight-bit prefixes, all four phases, and all 36 intervals: 36,864 cases.
The all-interval statement rests on the written coefficient cancellation;
the all-time block statement rests on autonomous prefix return.

Reproduce with:

```bash
uv run --no-project python experiments/rule30/quarter-wave-moving-blocks/verify.py
```

The unresolved positive target is cancellation across blocks in a region
whose depth grows with ordinary time. The divergence law exposes the
boundary term but does not bound it. A fixed-width zero-mean premise is
false already for the second block; no further block census is needed
to establish that failure.
