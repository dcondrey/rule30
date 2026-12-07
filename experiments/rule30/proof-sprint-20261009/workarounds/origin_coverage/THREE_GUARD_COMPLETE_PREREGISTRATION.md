# Replace repeated third-guard cuts with a complete case

Retain a frozen copy of the current clock-one third-guard fit checkpoint.
Replace every repeatedly rejected (f,s,p) case by its full three-carry
graph constraints, initially the most frequent case. Keep every prior
basis word and cycle. Complete graph potentials retain mandatory
prefixes, L2 membership, actual clock, all three carries, exact rank
normalization and the lawful forced third head. Solve the resulting
rational linear system with an interior-point method. Verify every
exact recovered row or a positive Farkas sum before accepting a result.
Numerical failure is unresolved; terminating the old cut stream to
change algorithms supplies no solver outcome or template refutation.
This remains a nonnegative trial on a necessary larger word domain,
not a goal-impossibility test. Preserve full controls and all original
all-onset obligations.
