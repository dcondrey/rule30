# Claim card: TP3-011 run geometry

The target is termination of the period-three `011` zero-tail dual on the
residual language avoiding `01`, `11`, and `220`. The experiment tests a
nonadditive ranking based on squared maximal zero-run lengths over two
accepted transitions. Both mandatory prefixes `200` and `202`, the zero-digit
terminal checks, and the existence of a third transition are retained.

The closest results are the all-length eleven-factor lexicographic theorem,
the four-state phase-aware additive-rank obstruction, and the running
three-bit-action additive-rank obstruction. Whole-catalog searches for
run energy, run mass, ordered runs, zero tails, and TP3 located those results,
but no quadratic run theorem. The new question retains unbounded run lengths
and is not another additive rank on a fixed finite automaton.

The smallest test enumerates residual words through length twelve. A
counterexample stops scalar energy descent. Exact suffix derivation is then
used to remove inert trailing-zero padding before judging the mechanism.
The same bounded control tests the revised maximum internal zero-run claim.
If it survives, the next test is an all-length regular reachability question:
can input zero-runs of length at most two produce an internal output zero-run
of length at least three after two transitions while a third transition
exists? This uses a finite product of three exact three-bit actions, the
input residual-language automaton, and capped run monitors. It does not
increase the word-length census.

A positive result must be proved from the finite product or an all-length
run identity. A negative result must retain an exact accepting word and
identify its refill mechanism. No larger census or fitted potential is
authorized merely by favorable finite measurements. Controls compare the
existing recursive action with an independent explicit transition table,
check both branch choices, distinguish internal runs from inert trailing
padding, and verify boundary exceptions separately.

The exact family follow-up asks whether the refill family returns to itself
or instead admits a uniform mortality proof. A word family `A B^r C` is
transformed symbolically by closing the finite permutation orbit of `B` on
each three-bit branch input. Every residue class of `r` is either rejected
or mapped to a new exact word family. Complete closure of all surviving
families proves an all-parameter bound; a finite exponent sweep does not.
The certificate must retain both boundaries and both branch inputs, and its
section substitutions must be verified independently of the table used to
derive them. No claim about arbitrary residual words follows from closing
this explicit family.
