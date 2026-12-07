# Literature review 2026-10-06: proof mechanisms for the right-half-line target

Three external reviews of 2026-10-06, recorded as reported (the reviewers read the theorem statements; nothing is
re-derived or applied to Rule 30 here, and no source proves a Rule 30 statement).

| File | Content |
|---|---|
| `proof-mechanisms-review.md` | Relative termination (Iborra et al. 2017; Kassing-Vartanyan-Giesl 2024), sparse tiling and match bounds (Geser-Hofbauer-Waldmann), size change in substructures and cyclic proofs (Hyvernat; Afshari-Wehr), hysteresis and return-point memory (Mungan-Terzi), dissipativity (Willems), driven response classes (Hart), integral cryptanalysis (Beyne-Verbauwhede; Hu-Yap; Peyrin et al.) |
| `DEEP_LITERATURE_REVIEW.md` | 32 sources with access ledger: whole-run amalgamation and unary event-time regularity (Anand-Schmitz-Schutze-Zetzsche, LICS 2024, from Higman 1952, Haines 1967, Parikh 1966), regular cost functions (Hashiguchi 1982, Simon 1990, Colcombet 2013), equivariant Groebner bases (Hillar-Sullivant 2012, from Dickson 1913), the Garsia-Milne involution principle, Cartier-Foata heaps, Mealy-machine properties (Niu-Beyne-Hu-Wang, CRYPTO 2026), the Kummer-Chevalley-Ax-Katz divisibility chain, HD0L ultimate periodicity (Durand 2013), termination-witness validation |
| `source_review_ledger.json` | Machine-readable ledger: per source, the access level (manuscript sections, abstract, bibliographic record) and the proposed use |

Ranked by fit to the open target:

1. **Event-time regularity.** The zero-phase event set `E = {k : r_y^w(pk + r) = 1}` is eventually periodic iff its unary language is regular, which an amalgamation system with a source-preserving well-quasi-order on complete runs would give. It allows infinitely many events and seed-dependent patterns.
2. **Cost domination.** The all-seed finite-return statement at `0111` is equivalent to: for every `r` there is `B(r)` bounding the H-visits of every seed of width at most `r` (there are finitely many such seeds). That boundedness question is what regular cost functions are built to preserve.
3. **Event producers.** Relative termination shows that charging each event to a consumed object fails when a persistent producer emits fresh events, so a settling proof must control the producer.

Each needs a Rule 30 theorem not yet proved.
