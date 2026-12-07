# Terminal-period proof attempt

Date: 2026-09-09.

Target: prove uniformly that a right-realizable eventually periodic sampled
right column `rho` has primitive necklace in `01, 001, 00001, 0000101`, or
produce a fully verified counterexample, or document the precise obstruction.
The existing rung-4 census is input evidence, not an invitation to extend it.

## Registered finite-factor candidate

Let F consist of the seven frozen minimal forbidden factors through length 10
and the 24 prefixes with saved CNF/DRUP certificates. Candidate C_F: every
primitive periodic binary word avoiding F cyclically is one of the four
realized necklaces. Test the complete finite prefix-suffix avoidance graph,
and regress against all 4,720 primitive necklaces already classified through
h=15. This is an all-length automaton calculation, not a longer census.

Kill C_F by an explicit exceptional periodic label on a closed walk in that
graph. A branching recurrent component is a lead; the concrete cyclic word
and its avoidance must be checked. Such a word is only a counterexample to
the candidate criterion. Finite cone SAT does not establish realization.

## Registered core candidate

For all 24 existing certificates, trace the saved DRUP proof back to its
input clauses. Separately minimize the prescribed rho samples by deletion
against the fixed, full cone dynamics. Check the resulting UNSAT cores and
each retained sample's necessity. Compare translated sample patterns, their
spans, truth-table supports, and the role of OR saturation.

Kill the literal common-core-template candidate if the extracted normalized
cores differ. Cores need not be unique: this does not kill a general common
mechanism or prove that no other extraction can find one. Deletion-minimal
means inclusion-minimal for the selected assumptions, not minimum cardinality
and not a clause-minimal core of the entire CNF.

## Uniformity obligations and controls

Any pumping or induction argument must preserve existence of a right
extension in the needed direction, or propagate a certified contradiction.
Equal bounded suffixes alone supply no such preservation theorem. The
finite-factor graph is an outer approximation to the actual trace language.

Reuse `ladder-rung2/controls.py` unchanged. The Rule 90 leftward map is
bijective; the Rule 30 argument must depend on OR saturation or its pin.
Read all old engines and artifacts without modifying them. Verify their
hashes, including ladder.py's required
`589ab8443e8e61a604561823335d1066eeac5d6b093800a70e8d4a1f943ff96e`.

No finite observation is reported as an infinite periodic witness. A proof of
the terminal-period theorem would close only the periodic branch for q=420;
the aperiodic branch would remain open.
