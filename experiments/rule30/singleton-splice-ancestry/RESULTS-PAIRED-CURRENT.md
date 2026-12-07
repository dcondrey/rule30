# Opposite lag currents do not cancel actual singleton splice costs

## 1. Claim card and domain

The actual singleton lag-two pair has a complete two-period block on
which every center guard holds, the signed neighbor current sums to
zero separately on both temporal phases, and both age-corrected splice
ancestry residuals increase by five. This refutes a specific proposed
repair of the retained single-event rank: pairing opposite signed
lag-current sources does not make those residuals nonincreasing.

The full catalog was searched for opposite-source pairing, signed lag
currents, telescoping splice forcing, paired residuals, and current-based
ancestry budgets. The closest retained result is the
[single-event splice obstruction](RESULTS.md#4-both-splice-resources-increase-on-an-actual-cancellation),
which does not require a balanced current pair or a return to the same
temporal phase. The
[secant controls](../singleton-secant-observability/RESULTS.md#3-actual-ancestry-does-not-restore-a-signed-sturm-argument)
exclude signed variation and positive gauges, rather than this
phase-paired current argument. No equivalent paired-cycle control was
located.

Every row below is from the actual singleton orbit. The witness is a
finite interval of center agreement, not an infinite periodic center
tail. It excludes a universal monotonicity assertion on such guarded
balanced blocks; an argument using additional consequences of infinite
survival is not refuted. No infinite family of refills, bound on their
frequency, or P1 conclusion is asserted.

## 2. The telescoping current is not the integer splice forcing

Let `x^t=F^t(delta_0)` for Rule 30, fix `p>=1`, and write
`c_t=x^t_0`, `b_t=x^t_1`. Form the two splices

\[
 H_t(i)=\begin{cases}x_i^t&i\le0,\\x_i^{t+p}&i\ge1,\end{cases}
 \qquad
 K_t(i)=\begin{cases}x_i^{t+p}&i\le0,\\x_i^t&i\ge1.\end{cases}
\tag{1}
\]

Whenever the current centers agree, `c_t=c_(t+p)`, put

\[
 e_t=(1-c_t)(b_{t+p}\oplus b_t),\qquad
 \eta_t=(1-c_t)(b_{t+p}-b_t)\in\{-1,0,1\}.
\tag{2}
\]

Here e_t is binary and eta_t is an ordinary integer. In particular
`e_t=|eta_t|`. The retained point-source identity is

\[
 H_{t+1}=F(H_t)\oplus e_t\delta_0,\qquad
 K_{t+1}=F(K_t)\oplus e_t\delta_0.
\tag{3}
\]

If the next centers also agree, the actual integer forcing at zero is

\[
 \begin{aligned}
 I_H(t)&=H_{t+1}(0)-F(H_t)(0),\\
 I_K(t)&=K_{t+1}(0)-F(K_t)(0),\\
 I_H(t)&=I_K(t)=(2c_{t+1}-1)|\eta_t|.
 \end{aligned}
\tag{4}
\]

Indeed, the desired value at zero is `c_(t+1)`, and (3) says that the
uncorrected value is `c_(t+1) XOR e_t`. Subtraction gives (4).
Without the next-center agreement, the same formula holds for H and
uses `c_(t+p+1)` instead for K.

Under a hypothetical p-periodic center tail, the signed current does
have a strong constraint. On each phase r and for every L with the
whole block in that tail,

\[
 \sum_{j=0}^{L-1}\eta_{r+jp}
   =(1-c_r)(b_{r+Lp}-b_r),
 \qquad
 \left|\sum_{j=0}^{L-1}\eta_{r+jp}\right|\le1.
\tag{5}
\]

This is exact telescoping, and nonzero eta values alternate signs
within a fixed phase. But the coefficient `2c_(r+1)-1` in (4) is
constant on that phase: opposite nonzero currents create same-sign
splice forcing. Thus (5) controls the signed boundary increment,
not the total number of impulses or an ancestry cost. The finite
actual example below also defeats cancellation after grouping one
positive and one negative current into a complete phase-return block.

## 3. An actual balanced block raises both splice residuals

Take `p=2`. Exact singleton evolution gives

\[
 (c_{35},\ldots,c_{41})=1010101,
 \qquad (b_{36},b_{38},b_{40})=(0,1,0).
\tag{6}
\]

The lagged centers agree for every `t=35,...,39`. Therefore all four
updates in the block `35->39` satisfy both the current- and
next-center guards. Its currents and integer forcings are

| Update time t | 35 | 36 | 37 | 38 |
| --- | ---: | ---: | ---: | ---: |
| eta_t | 0 | +1 | 0 | -1 |
| e_t | 0 | 1 | 0 | 1 |
| I_H(t)=I_K(t) | 0 | +1 | 0 | +1 |

Thus each of the two lag phases has zero net signed current. The
block starts and ends on the same phase and with center value one,
yet each splice receives two positive integer impulses.

For a nonzero finite row z, let `d_fin(z)` be its maximum number of
successive finite predecessors and put

\[
 J(z)=\max\operatorname{supp}(z)-\min\operatorname{supp}(z)
       -2d_{\rm fin}(z).
\tag{7}
\]

Let `l_t=min{j>=1:x^t_(-j)!=x^(t+p)_(-j)}` and retain the
[age-corrected residuals](RESULTS.md#3-the-candidate-resource-after-removing-age-growth)

\[
 Q_H(t)=J(H_t)-t-l_t,\qquad Q_K(t)=J(K_t)-t-l_t.
\tag{8}
\]

Their exact values at the endpoints of this balanced block are:

| Quantity | Time 35 | Time 39 |
| --- | ---: | ---: |
| l_t | 2 | 1 |
| d_fin(H_t) | 4 | 4 |
| d_fin(K_t) | 3 | 3 |
| J(H_t) | 64 | 72 |
| J(K_t) | 66 | 74 |
| Q_H(t) | 27 | 32 |
| Q_K(t) | 29 | 34 |

Both original rows at every time retain their full singleton ancestry.
The splices' maximal ancestry depths, including their terminal inverse
states, are independently verified in the receipt. The paired block
therefore refutes nonincrease of either residual, of their sum, or a
strict decrease of any coordinatewise nondecreasing function of the
pair on every phase-balanced guarded block. A phase-only offset cannot
repair strict decrease, since the temporal phase is the same at both
endpoints. Other state variables and genuinely longer-history resources
remain available. This is a temporal-phase return, not a cycle of the
full state: l changes from two to one, and intermediate ancestry depths
also change. Resources retaining those data are not excluded.

The agreement is finite: `c_40=0` and `c_42=1`. Thus the first failed
lag guard after this block is at time 40. The example does not satisfy
the hypothesis of an infinite periodic tail and is not presented as
one. No global minimality is claimed for its lag, age, or length.

## 4. Verification

```sh
uv run --offline --no-project python experiments/rule30/singleton-splice-ancestry/verify_paired_current.py --write-receipt
uv run --offline --no-project python experiments/rule30/singleton-splice-ancestry/verify_paired_current.py
```

The standard-library checker fixes this one witness; it performs no
trajectory search. A packed moving-frame recurrence is compared to
literal numbered Rule 30 set evolution through time 42. It checks
all 32 local splice gates, including the integer identity on every
accepted next-center gate. The whole-row source identities and the
two phase-current sums are checked on the four witness updates.

For each splice, two inverse implementations reconstruct every finite
ancestor: a packed Boolean recurrence and a separate scalar search
over the numbered local truth table. Both report the same terminal
inverse state. The complete zero-output inverse transition table
`0->0, 1->2, 2->3, 3->3` proves that a nonzero terminal state can
never close farther left; the recorded depths are maximal. The receipt
contains the rows, finite predecessor chains, controls, and source and
checker hashes. The written identities supply their stated general
domains; the paired residual obstruction is the exact finite witness.
