# Period-four actual-origin, return and twist certificates

2026-10-09. The requested three workarounds are implemented. The results below
have passed `verify.py`, whose local-rule, CNF and Kosaraju implementations
are independent of the producers. No arbitrary-onset period-four exclusion
is claimed. The conjectured response theorem and the uniform-height SCC
separation remain open.

## 1. Actual-orbit restriction and finite-origin obstruction

Write X_t=F^t(delta_0), with its full finite row and zero exterior, and
Y_T=(X_T(1),X_T(2),...). Define the origin certificate

    H_T=(X_0,...,X_T), X_0=delta_0, X_(t+1)=F(X_t).

Every row of H_T is retained; neither an edge shape nor a truncated recent
history substitutes for it. The restricted response obligation is

    O_w: for every T and phase a, if X_(T+s)(0)=w[(s+a) mod 4]
         for every s>=0, then (1+w[(s+a) mod 4]) X_(T+s)(1)
         is eventually periodic.

Only Y_T with this exact certificate and future compatibility is quantified
over. Under the antecedent, the driven evolution of Y_T is the actual right
half-line, by determinism. O_w therefore supplies the existing leftward
exclusion bridge. It is sufficient to prove O_w for the three representatives;
no theorem about every finite right seed is required.

**Proof attempt.** Under a compatible tail, Y_(T+4)=G_w(Y_T), and H_(T+4)
is the extension of H_T by four actual rows. Thus origin compatibility is
preserved along that hypothetical tail. The remaining induction would have
to control the masked response while extending the full prehistory; the
invariance of origin alone supplies no periodicity conclusion. The direct
finite-origin test below keeps that prehistory in every SAT instance.

**Bounded result.** `origins.py` encodes every occupied-cone cell from time
zero, the singleton initial condition, and the zero exterior. Selectors range
over all T=0,...,64 and all four phases. The longest matching prefixes are:

| representative | maximum length | one attaining onset | phase |
|---|---:|---:|---:|
| 0001 | 6 | 9 | 3 |
| 0011 | 8 | 4 | 2 |
| 0111 | 7 | 0 | 2 |

For each word, the test is SAT at that maximum, UNSAT at maximum+1 and
maximum+2. The six saved RUP refutations are replayed from independently
rebuilt CNF. Removing the required onset disjunction or the empty proof
clause is rejected. These certificates exclude those bounded onsets only;
their finite ranges are not an induction in T. Complete sampled H_T are
saved in `origins.json`. Replacing the center drive without checking its
left side is deliberately not called a compatible actual tail.

## 2. Exact 0011 change-return transducer

Let G=F_1 F_1 F_0 F_0 on the driven right half-line, and let
A={x_1 OR x_2=1} at block boundaries. Entry into A is dispensable:
a trajectory that never enters A has identically zero masked response.
For trajectories in A, the two masked samples are (e_k,1), e_k=x_1(4k).
The target is eventual periodicity of e_k, allowing seed-dependent regimes.

**Exact change law.** For e=x_1, a=x_2, b=x_3, c=x_4, d=x_5 in A,

    e_next XOR e = (c OR d) AND
                   (((1-e) AND b) OR (e AND (1-a) AND (1-b))).

In particular, a rise occurs exactly when x_3=1 and x_4 OR x_5=1;
a fall occurs exactly when x_2=x_3=0 and x_4 OR x_5=1. Every rise
lands at prefix 111. Every fall lands at prefix 010 or 011.

Define a_k as the first five cells and u_k as cells 6,...,9 at block k.
The transducer has 24 states a in A, input alphabet {0,...,15}, and

    a_(k+1)=G(a_k + 32 u_k) mod 32.

All 384 state/input transitions are in `returns.json`, checked against
four independent local-rule updates. Radius four proves that no cell beyond
9 can affect this output, so the truth-table certificate covers every
exterior, not merely short seeds. A first change after n blocks is exactly
a path of n-1 zero-change edges followed by a change edge. This is an exact
return description with incoming data; it is not an autonomous five-cell
map and the incoming stream must still obey the right-half-line dynamics.

**Minimal-width counterexample to autonomous five-cell first returns.**
Seeds 27 and 59, with x_1 first, share prefix 11011. Their first changes
occur at blocks 2 and 4, respectively. Complete rows through those returns
are saved. Exhaustive widths 1,...,5 produce no such collision; width 6 is
the first failed width for this summary. Seed 94 reproduces e=0,1,1,0.
These are failures of the proposed summary and latching, not of Aux_0011.

**The same obstruction inside actual right-row seeds.** Exact singleton
right halves at T=5 and T=13 are seeds 29 and 7581. They share prefix 10111
and, when driven by 0011, first change at blocks 6 and 4. Both complete
singleton prehistories are saved. This is a counterexample to replacing
the full origin by a five-cell summary even within {Y_T}; the imposed
future drive is not asserted to be the actual future center at those T.

For 0001 the separate entry target remains K union {0001}, not K alone.
No entry assumption or diagonal-period conjecture is used in this return
description. The written proof of run position two is already in
`../gpt/PERIOD4_BRIDGE_AND_AUDIT.md`, section 3; it is not a new computation.

## 3. Twist-equivariant SCC abstraction and its first failed height

Let Gamma_R have states s=(mu_1,nu_1,mu_2,nu_2,L), L=2 rho+flag,
with pointwise freeze equality at the top of each lap. The flag enforces
T'0 -> T'1, including L1 through the lower recurrence. A lower letter
determines both lap updates. Let J(s)=(mu_2,nu_2,mu_1,nu_1,L XOR 2).
The full graph definitions are in `core.py`; no parity is silently added.

For R<=4, pi_R is the exact SCC quotient. J is a graph automorphism,
so Jbar(C)=J(C) is well-defined and pi_R(Js)=Jbar(pi_R(s)). Every
concrete path, including every actual reachable history, projects to a
quotient path. Reachability is carried as an origin certificate when an
actual history is asserted; quotient membership alone never licenses that
assertion. Label each paired component by the lesser of its two minimum
concrete states and orient it by which minimum belongs to C. This global
component charge is constant within C and reversed by J; it is not the
previously refuted linear state functional.

At R=4 the independent replay obtains 112 recurrent states in 24 SCCs,
forming 12 J-pairs: paired sizes 26,8,4 and nine pairs of size 2. Four
components contain the 42 intra-component toggle edges. Their explicit
representatives and twisted partners are saved in `abstraction.json`.
No SCC at R=1,2,3,4 contains a state and its twisted image. These are
finite-height certificates, not an induction to arbitrary height.

**Candidate extension.** For R>=5, project onto the bottom four upper
levels. If that prefix belongs to Gamma_4, use its Gamma_4 component;
otherwise use Escape(L). Jbar sends Escape(L) to Escape(L XOR 2).
Give the quotient an edge exactly when some concrete Gamma_R edge projects
to it. This preserves transitions and the twist at every height.

Triangularity proves the raw prefix projection commutes with every step:
the next value at level i reads only levels i,i-1,i-2. It also commutes
with J, which swaps complete laps. Hence it preserves every genuine
cascade transition without discarding its separately checked origin.
Sound projection does not imply that a sequence of existential quotient
edges has one consistent concrete lift.

**First failure: R=5.** In integer columns, with bit zero the first upper
level, the certificate is

    s    = (0, 0, 8, 16, 0)
    J(s) = (8, 16, 0, 0, 2)
    T'1: s -> t = (3, 0, 19, 25, 2).

All three states are height-five failure-ok states. Their bottom-four
prefixes escape Gamma_4, and pi(t)=Escape(2)=pi(J(s)), although t!=J(s).
The projected one-edge twisted path is therefore spurious. This is the
minimal failed height for the defined family, since heights 1,...,4 were
checked completely. It is not a counterexample to R0 or to an actual
closed history.

**Refinement.** Replace Escape(L) by Escape(the complete four-level
prefix,L). The two target keys above become

    pi_refined(t)    = Escape(3,0,3,9,2)
    pi_refined(J(s)) = Escape(8,0,0,0,2).

The refinement removes this false identification and remains twist
equivariant. No claim is made that it removes all longer spurious paths.
The next induction must preserve a consistent lift through the newly
added level, not just an existential edge or an SCC orientation below it.

**Actual-origin validation.** `actual_cascade.py` retains complete
singleton prehistories for onsets 1,...,64 and only constructs diagonals
inside the actual right strip. It finds 43 length-five runs, all at
period 256, and checks 2,752 paired transitions including each twisted
seam. The independent replay verifies all initial seed bits, all cyclic
diagonal recurrences and all state coordinates. There are 817 pointwise
failure-ok cuts; none realizes the one-edge escaped identification above.
This bounded absence is not a proof of unreachability at other onsets.

## 4. Reproduction, scope and dependencies

From the repository root, with the existing Python environment:

```sh
uv run --offline --no-project python experiments/rule30/proof-sprint-20261009/workarounds/origins.py
uv run --offline --no-project python experiments/rule30/proof-sprint-20261009/workarounds/returns.py
uv run --offline --no-project python experiments/rule30/proof-sprint-20261009/workarounds/abstraction.py
uv run --offline --no-project python experiments/rule30/proof-sprint-20261009/workarounds/actual_cascade.py
uv run --offline --no-project python experiments/rule30/proof-sprint-20261009/workarounds/verify.py
```

PySAT is used only to obtain the finite SAT verdicts. The saved UNSAT
certificates replay without a solver. The producer's Tarjan and checker's
Kosaraju algorithms independently establish the SCC results.

The prior strip theorem and exponent-seven result remain as stated in
`../../strip-driven-cone/RESULTS.md`: Lemma S is from time zero and
E(7)=391 covers 143,209,984 strips in that exponent class. The bound 16w
has only its stated finite-width scope, and the slope and hazards are
measurements. None is promoted to the arbitrary-onset or arbitrary-height
theorem here. The earlier block-60/100 witnesses and L1 repair are retained.

Final gate receipts and the catalog landing are recorded separately;
snapshot integrity is distinct from replay of these mathematical certificates.
