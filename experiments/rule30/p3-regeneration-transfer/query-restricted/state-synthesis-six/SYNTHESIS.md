Search specification: unknown labels and unknown decoders, not a hand-coded state.

For every distinct certified singleton case c, choose one label L(c) in
{0,...,k-1}. Unknown Boolean tables e(s), q(s) recover E,Q from the label.
An unknown table g(z,s) returns U XOR V, with
z=(n,m,j,a mod (2m)). Each observed case constrains e(L(c))=E(c),
q(L(c))=Q(c), and g(z(c),L(c))=R(c). There is no fixed label, encoding,
old transport formula, or old consumer execution. Duplicate physical
cases are merged and their certified values must agree. Unobserved
cases are unconstrained. SAT searches the entire compatible finite
labeling space, not only one proposed recoding.

Primary search: k=6. A k=5 capacity check supplies the corresponding
minimal-state certificate in this model; it does not rerun the killed
scale-dependent five-state formula. Every actual profile is independently
checked on the original singleton. The complete CNFs, SAT assignments,
and the five-state UNSAT proof are saved. The UNSAT proof is independently
checked by reverse unit propagation, and the semantic lower bound has
an independent six-witness incompatibility-clique proof.

This is the record-only metadata interpretation pending the optional
clarification. Extra scaled-start bits, arbitrary absolute-clock
computation, directory values, or nonlinear stack information are not
decoder inputs in this model. If they are allowed, this SAT encoding
does not search those consumers and its state lower bound does not
automatically extend to them. In particular the earlier three kills
are not an exhaustive classification of query-restricted algorithms.

A second SAT problem synthesizes a uniform semantic encoding
f(E,U,V) and decoder e,q,r on all eight binary input triples, preserving
E, U*V, and U XOR V. Labels remain SAT variables. This is an exact
six-state summary of three supplied defect bits. It can be used in a
recursive consumer only after its source initialization and child
dependencies have been implemented and charged; a finite SAT model
does not supply these dependencies or an asymptotic cost theorem.

No claimed lower bound depends on a synthetic orbit. The eight semantic
triples define the domain of the separate summary table; the primary
six-witness lower bound uses only certified actual singleton contexts.
