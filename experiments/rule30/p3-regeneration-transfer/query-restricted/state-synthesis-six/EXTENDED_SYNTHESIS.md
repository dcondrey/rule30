Authorized decoder inputs after clarification:
state + n,m,j,phase + nu,chi,kappa + full completed directory and suspended stack.

The phase-only search is a completed certificate for its narrower model;
its six-state lower bound must not be applied to this expanded model.

The expanded SAT problem has arbitrary case labels, state-only E,Q
decoders, and an arbitrary XOR decoder at each complete observed input.
No old four-state, five-state, or directory/stack transport is run.
Their certified data are inputs to the new search. The existing structural
cold_stack helper supplies pending-first directory/stack observations;
this helper does not compute an outer XOR, initialize products, or run
the killed linear-closure transport. Its snapshots are compared exactly
with both existing nonlocal witnesses.

First solve the unrestricted six-label problem. Then solve that same
six-label problem with at most four used labels, with label selection
still performed by SAT. This tests whether the claimed six-state
necessity survives the expanded inputs; it does not hand-code labels
or retry the killed four-state decoder, which did not have these inputs.

Because the full stack includes absolute descriptor keys, different
starts can produce different observable inputs. The distinctness of
those inputs does not itself compute their required values. A finite
table can be SAT without providing an all-n cold initializer.

Unresolved linear closure proves only that the read equations do not
determine a bit. It does not prove that every nonlinear computation on
these inputs must initialize each outer child. A claim of at least n/2
descriptors for all algorithms needs that universal dependency theorem.
The independently implemented eager six-state recursion has such a
dependency proof for its own constructor, which is a narrower result.
