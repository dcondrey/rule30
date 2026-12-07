# Scope: temporal observability from three adjacent run-end sources

Date: 2026-09-24.

The catalog search and source review in
[QUIET-0001-LEFT-SCOPE.md](QUIET-0001-LEFT-SCOPE.md) included periodic
source bands and source observability. The existing decoder uses source
sites `i-3,...,i+1` in three consecutive time layers. Its exhaustive
cone, spatial entropy checks, and one/two-layer counterexamples are
not to be rerun. The temporal-memory minimum proved there leaves the
spatial observation width open.

The question here is whether three adjacent source traces determine
an adjacent pair of ordinary columns after a bounded delay, or at
least prevent that pair from having a nonperiodic tail when the
source traces are periodic.

Use the exact controlled four-cell system `(c,r,s,u)`. The three
interior updates are Rule 30; the next `c` and the exterior right
input are free bits. Observe `(c(1-r),r(1-s),s(1-u))`. Form its
equal-observation product graph on at most 256 state pairs. A
recurrent pair with different central columns blocks the proposed
uniform observability inference in this relaxation. If no such
pair exists, extract an exact finite delay or a recurrent-component
certificate and prove its all-time consequence. The full graph is
the fixed domain, with no increasing spatial window or seed horizon.

The existing period-12 three-cycle is available as a full Rule 30
control for a narrower observation band. Its prior update check is
to be reused by citation, not repeated.

The controlled product graph does contain a non-diagonal cycle. Its
three-step ambiguity chain forces the omitted fifth-cell equation
`v_next=u XOR (v OR w)` to fail. The follow-up is therefore the
exact local obstruction to that chain, with all 512 assignments of
its two orientations and exterior bits. This is not an extension
of the spatial-window search: the 60-state product graph is kept,
and the particular omitted compatibility equation is proved and
used explicitly. The resulting finite recovery claim is also
formalized in Lean.
