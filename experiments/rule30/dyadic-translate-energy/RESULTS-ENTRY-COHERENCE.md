# Dyadic ages have coherent initial histories at the singleton's left edge

This report proves an actual-singleton obstruction to an entry-history
scrambling argument for the
[dyadic translate-energy target](../../../docs/rule30/RESULTS-p2/RESULTS-p2-sparse-difference-correlations.md#7-subquadratic-translate-energy-a-strictly-weaker-sufficient-target).
After individually aligning the age copies at their first entry into the
occupied region, almost all copies have the same short history. This holds
even when the history depth grows sublinearly in the number of copies.
The alignment is different from the common-time center observations needed
for P2. No bound on their energy or solution of a prize problem follows.

## 1. Claim card and retained inputs

**Candidate mechanism.** The nested initial supports of the snapshots at
ages \(a_j=2^j-1\) might cause sufficient scrambling during their ordered
entries into the occupied cone. A bound on that entrance account could
then precede a separate estimate on the interior continuation.

**Exact test and domain.** Retain the singleton, the prescribed ages, the
full ordered state and OR-gate words, and each copy's exact entry time.
For \(m\) copies and \(L\) post-entry updates, determine whether these
words already have subquadratic signed coherence as \(m\) grows. The
theorem below instead proves maximal limiting coherence for \(L=o(m)\).

**Closest results and duplicate audit.** The catalog was searched across
all prize routes for dyadic/characteristic/age terms combined with nested
support, ancestry, entry, gate history, alignment, synchronization and
coherence. The retained input is the
[finite left-edge prefix period theorem](../one-way-rise-wave/RESULTS.md#3-why-the-actual-ray-histories-have-powers-of-two-periods).
Its period bound and the unary-map proof are reused explicitly below.
The [boundary-pole report](../one-way-rise-wave/RESULTS-POLAR-TRANSFER.md)
already prevents inferring center behavior from growing strip periods.
The new comparison concerns individually aligned dyadic entry histories,
not a pole limit, XOR-index correlations, consecutive block energies, or
unconstrained independently driven copies.

**Decisive step and controls.** Exact characteristic coordinates expose
time shifts \(2^{j-1}\), which disappear modulo the retained prefix period.
No trajectory census is required. Small scalar/packed singleton checks
only verify the entry and gate indices, the exceptional copy \(j=0\),
and both endpoint-time parities. The four unary maps check the finite
state step in the all-width period proof.

**Scope and stopping condition.** The result rejects short entry-history
scrambling as the source of cancellation. It does not establish that the
histories remain coherent to the center, or rule out an estimate using
their unequal and growing interior continuations.

## 2. A uniform finite-prefix period and transient

Let \(x_i(s)\) be the Rule 30 singleton orbit and write

\[
v_d(s)=x_{-s+d}(s),\qquad v_{-2}=v_{-1}=0.
\]

The exact moving-frame update is

\[
v_d(s+1)=v_{d-2}(s)\mathbin{\mathrm{XOR}}
              \bigl(v_{d-1}(s)\mathbin{\mathrm{OR}}v_d(s)\bigr).
\tag{1}
\]

**Finite-prefix bound.** For every \(D\ge0\), the whole prefix
\((v_0,\ldots,v_D)\) has \(2^D\) as a period from time
\(\tau_D=2^D-1\). This asserts a period, not the least period or the
earliest settling time.

For \(D=0\), \(v_0=1\) at every time. Inductively the preceding prefix
has period \(P=2^{D-1}\) after \(\tau_{D-1}\). During a single update the
last bit \(z=v_D\) is sent to either a constant or \(z\mathbin{\mathrm{XOR}}a\).
The composition of one full driver period is consequently one of the four
unary Boolean maps: the identity, complement, or either constant.
Every such map \(M\) satisfies \(M^3=M\), so its iterates are two-periodic
after the first application. The sampled last bit therefore repeats after
\(2P\) from time \(\tau_{D-1}+P\). Deterministic propagation through each
driver block gives the same period at every intermediate time. The
preceding prefix also has period \(2P\). Since
\(\tau_{D-1}+P=2^D-1\), induction proves the bound.

## 3. Exact entry coordinates, including the zeroth copy

Fix \(m\ge1\), write \(a_j=2^j-1\) for \(0\le j<m\), and let
\(H_m=a_{m-1}\). For an integer endpoint time \(t\ge H_m\), the \(j\)-th
characteristic is the sequence of space-time sites

\[
\bigl(-t+r,\ r+a_j\bigr),\qquad 0\le r\le t.
\tag{2}
\]

Its endpoint is the center sample \(x_0(t+a_j)\). The left depth of
its site at parameter \(r\) is \(2r+a_j-t\). Thus its first entry into
the occupied region is

\[
r_j=\left\lceil\frac{t-a_j}{2}\right\rceil,\qquad 0\le r_j\le t.
\tag{3}
\]

Before \(r_j\) the site is strictly left of the support. At entry its
depth is zero or one; the entry bit is indeed one, since \(v_0(s)=1\)
always and \(v_1(s)=1\) for \(s\ge1\). The only entry at time zero is
the singleton itself. The identity \(v_1(s+1)=1\) follows directly
from (1). Hence (3) describes first nonzero entry, not only a geometric
crossing.

Put \(\kappa=\lfloor t/2\rfloor\) and \(\eta=t\bmod2\). Copy \(j=0\)
has

\[
r_0=\lceil t/2\rceil=\kappa+\eta,\quad
\text{entry age }s_0=\kappa+\eta,\quad
\text{entry depth }d_0=\eta.
\tag{4}
\]

Every \(j\ge1\) instead has

\[
r_j=\kappa+1-2^{j-1},\quad
s_j=r_j+a_j=\kappa+2^{j-1},\quad d=1-\eta.
\tag{5}
\]

For \(0\le\ell\le L\), its post-entry state is therefore exactly

\[
b_{j,\ell}(t)
 =x_{-t+r_j+\ell}(s_j+\ell)
 =v_{d+2\ell}\bigl(\kappa+2^{j-1}+\ell\bigr)
\qquad(j\ge1).
\tag{6}
\]

The OR gate used in the next characteristic update is, for \(\ell<L\),

\[
g_{j,\ell}(t)
 =\bigl(v_{d+2\ell+1}\mathbin{\mathrm{OR}}v_{d+2\ell+2}\bigr)
       \bigl(\kappa+2^{j-1}+\ell\bigr).
\tag{7}
\]

Indeed the source site in (6) advances one site right, so the gate
uses the two sites one and two places to its right at the old time.
In particular \(b_{j,\ell+1}=b_{j,\ell}\mathbin{\mathrm{XOR}}g_{j,\ell}\).
For \(j=0\) use (4) with depth \(d_0+2\ell\) and time \(s_0+\ell\);
replacing it by (5) would be incorrect.

If \(t\ge2L\), then \(r_j+L\le t\) for every copy, since
\(r_j\le r_0=\lceil t/2\rceil\). All the histories above then lie on
the original characteristics before their center endpoints.

## 4. Coherence theorem and the sublinear-depth consequence

**Actual-singleton entry coherence.** Let \(L\ge0\), \(D=2L+1\), and
\[
t\ge T_{m,L}:=\max\{H_m,\ 2L,\ 2^{D+1}-2\}.
\tag{8}
\]
Every copy with \(D+1\le j<m\) has the same complete state word
\((b_{j,0},\ldots,b_{j,L})\) and the same OR-gate word
\((g_{j,0},\ldots,g_{j,L-1})\).

All the depths appearing in (6) and (7) are at most \(D\). Also
\(\kappa\ge2^D-1=\tau_D\), and \(2^{j-1}\) is a multiple of \(2^D\)
when \(j\ge D+1\). The period theorem therefore removes this time shift
in every coordinate in (6) and (7). The remaining expressions depend
on \(t,\ell\), but not on \(j\), proving the assertion.

Define the individually aligned spin sum and energy by

\[
W_{m,\ell}(t)=\sum_{j=0}^{m-1}(1-2b_{j,\ell}(t)),\qquad
A_{m,\ell}(t)=\frac{W_{m,\ell}(t)^2}{m^2}.
\tag{9}
\]

At most \(D+1\) copies are outside the coherent set. They can cancel
at most \(D+1\) of its unit spins. Consequently, uniformly over all
\(0\le\ell\le L\) and all \(t\ge T_{m,L}\),

\[
\boxed{\left(1-\frac{4L+4}{m}\right)_+^2
        \ \le A_{m,\ell}(t)\le1.}
\tag{10}
\]

When \(m\ge2L+3\), \(H_m\) already exceeds both other terms in (8),
so \(t\ge H_m\) suffices. In this range (10) is uniform from the first
admissible endpoint time, without taking a time limit.

In particular let \(L_m\) be any nonnegative integer sequence with
\(L_m=o(m)\), and choose any \(\ell_m\in\{0,\ldots,L_m\}\). Uniformly
over \(t\ge H_m\), the energies \(A_{m,\ell_m}(t)\) tend to one as
\(m\to\infty\). It follows in particular that

\[
\lim_{m\to\infty}\liminf_{t\to\infty} A_{m,\ell_m}(t)
 =\lim_{m\to\infty}\limsup_{t\to\infty} A_{m,\ell_m}(t)=1.
\tag{11}
\]

The same statement holds with either inner limit replaced by the
limit inferior or superior of temporal averages: start the average at
any fixed admissible time for that \(m\), or extend the finitely many
undefined early terms by arbitrary values in \([0,1]\). The uniform
eventual bound (10) and \(L_m/m\to0\) prove all these statements. No
exchange of the time and translation-count limits is required.

## 5. Why this does not bound the center energy

The \(j\)-th entry alignment uses its own parameter \(r_j\), not a
common parameter on (2). For \(j\ge1\) the number of updates from entry
to the center is

\[
t-r_j=t-\kappa-1+2^{j-1}.
\tag{12}
\]

At fixed \(m\) these continuation lengths grow without bound as
\(t\to\infty\); across the copies they differ by powers of two. The
proof only controls the first \(L\) updates of those histories.
It neither identifies their endpoints nor supplies a sign for their
remaining cumulative reactions. In particular (10) is not a lower bound
on the common-time center energy in the sparse-difference criterion.

The exact conclusion is that finite origin plus the first \(o(m)\)
individually aligned updates does not create a small initial energy:
the dyadic times resonate with the finite-strip periods and instead
retain maximal limiting coherence. A successful version of this route
must control cancellation generated farther inside the cone, or retain
a different joint history. Actual singleton P1 and P2 remain open.

## 6. Verification

The [checker](verify_entry_coherence.py) and
[receipt](entry-coherence-verification.json) use a numbered Rule 30 table
and independent packed moving-frame evolution. They check the first-entry,
left-depth, state and gate formulas on small chosen characteristics,
including \(j=0\), both endpoint parities, the case \(t=H_m\), and
two distinct copies in the coherent range. They also check the four unary
maps and small instances of the prefix-period bound. The all-\(D\),
all-\(m\), and \(L_m=o(m)\) assertions rest on the written induction and
divisibility argument, not extrapolation from these controls.

    uv run --no-project python experiments/rule30/dyadic-translate-energy/verify_entry_coherence.py

The default invocation does not modify files. The --write-receipt option
writes the deterministic receipt after source review and freeze.
