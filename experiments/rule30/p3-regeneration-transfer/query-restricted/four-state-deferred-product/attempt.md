KILL — perspective 1: four-state deferred outer-product class

First rule tested: G_m((E,Q),a mod 2m)=U XOR V, with E=D(a,m,0), U=D(a,m,-m), V=D(a,m,m), Q=U*V. This is the early-outer child contribution in D(a,2m,0)=U+E+V+D(a+m,m,0). State 3 stores the compressed product and cancels both outer corrections when Q=1; it does not initialize their leaves.

Actual singleton witness, same DYADIC ROOT n=1024, same width m=16, same site j=0, same phase a mod 32=0:
  a=512: (E,U,V)=(1,0,1), state=1, Q=0, required outer XOR=1.
  a=672: (E,U,V)=(1,0,0), state=1, Q=0, required outer XOR=0.
The proposed first transport is not a function of its stated inputs. Backtrack immediately; no remaining consumer is implemented.

Selected physical parent centers are independently checked at clocks 544 and 704: 0 and 1. Choosing G=0 predicts 1/1; choosing G=1 predicts 0/0. Either choice makes a selected singleton center wrong when the other terms are exact.

ANY four-state recoding in this precisely stated class also fails: the receipt retains five actual contexts with distinct (E,Q,U XOR V) at this identical root, level, site and phase. Preserving E/Q and answering outer XOR requires five distinguishable states. Arbitrary nonlinear recoding cannot evade this pigeonhole witness.

All contexts lie in the central temporal subdivisions of the actual bottleneck D(n/2,n/2,0); their starts are aligned multiples of m within [n/2,n-m]. Complete source rows and independent original-truth-table Rule 150 checks certify their defects. Reference rows are verifier data, never inputs to a purported fast constructor.

State size was two payload bits plus O(log n) metadata. Parent-side Q=1 cancellation occurs before outer leaf initialization, but the first child rule fails. Thus no all-n correctness, fewer-than-n/2 descriptor bound or total o(n) result is claimed.

Scope: this kills the defined compressed-product four-state architecture, not every four-state algorithm. Exact absolute-clock transport, other summaries, and richer/nonlocal consumers are outside this witness.

Durable witness: /Volumes/A/researchpapers/13-rule30/experiments/rule30/p3-regeneration-transfer/query-restricted/four-state-deferred-product/blocking_witnesses.json
