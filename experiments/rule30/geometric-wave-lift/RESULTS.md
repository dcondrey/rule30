# Four-coordinate geometry and exact forced waves

Date: 2026-09-24. **P1, P2, and P3 remain open.**

The geometric and wave descriptions can preserve Rule 30 exactly. The
results below separate that useful property from claims about curvature,
damping, or finite-dimensional closure. No previous simulation sweep is
repeated, and no new center-column samples are generated.

## 1. What the proof atlas already settles

The local proof atlas and the live research database have the same 2,056
record identifiers. The following source results govern this investigation:

| Prior construction | Established limitation or remaining obligation |
| --- | --- |
| [Geometric triage](../p_geometric_attack/GEOMETRIC-TRIAGE.md) | The tested hyperbolic, relaxed-curvature, and spectral-dimension statistics supplied no implication for the singleton center. |
| [Scope correction](../../../docs/rule30/AUDIT/AUDIT-entrypoint-overlooked-2026-09-15.md), section 2 | Column overwriting usually violates the evolution law. Its small effect on a bulk statistic is not a theorem excluding every geometric argument on valid orbits. |
| [Four-phase spatial operator](../../../docs/rule30/RESULTS-other/RESULTS-quarter-wave-skew-product.md) | The four phase sectors retain whole configuration observables. They do not constitute a closed four-dimensional Rule 30 state. Uniform phase marginals do not imply cell/phase decorrelation. |
| [Quarter-wave current](../../../docs/rule30/RESULTS-other/RESULTS-quarter-wave-current-target.md) | An exact identity connects the center bias to a spatial potential and a nonlinear current. The required cancellation bounds remain open. |
| [Bilateral frequency current](../../../docs/rule30/RESULTS-other/RESULTS-bilateral-frequency-current.md) | A fixed nonreal temporal frequency admits a bounded spatial potential. The nonlinear current remains, and the stated uniform bounds do not pass to zero frequency. |
| [Reversible lift](../../../docs/rule30/RESULTS-other/RESULTS-second-order-reversible-lift.md) | The Fredkin lift changes the singleton center to a constant. It cannot replace the target orbit. |
| [Knot and horseshoe audit](../p1-period2-invariant/r-structure/theory-s3/refute-knot-theory.md) | For its driven one-sided map, the wall-trace conjugacy gives a full shift. Generic horseshoe invariants omit the distinguished image of finite initial rows. This is a different map from full two-sided Rule 30. |

These results leave geometric arguments with a proved seed-preserving
map and center observable available. They rule out specific inferences,
not the use of geometry or waves as mathematical tools.

## 2. A local Rule 30 constraint in four real coordinates

The standard real multilinear extension of the gate is

```
f(a,b,c) = a+b+c-bc-2ab-2ac+2abc.
```

It agrees with Rule 30 at all eight Boolean inputs. Its graph

```
M_f = {(a,b,c,d) in R^4 : d=f(a,b,c)}
```

is a three-dimensional smooth manifold in four-dimensional ambient space.
It is not itself a four-dimensional state space. The map

```
Phi(a,b,c,d) = (a,b,c,d-f(a,b,c))
```

is an invertible polynomial shear, with inverse obtained by adding f and
Jacobian determinant one. It takes M_f to the hyperplane d=0. The same
argument applies to the graph of every smooth gate, including Rule 90's
multilinear gate. Thus the abstract topology of this single local graph
does not distinguish the rules.

This statement does not flatten an entire constrained spacetime at once,
preserve a chosen ambient metric, or identify the marked singleton orbit
between two rules. Shared variables, boundary conditions, and the center
observable can retain information that the individual graph's topology
does not.

## 3. Smooth damping can change while every Boolean trajectory stays fixed

For any smooth h:[0,1]->[0,1] with h(0)=0 and h(1)=1, define

```
f_h(a,b,c) = f(h(a),h(b),h(c)).
```

The original f maps the cube into [0,1]: put o=b+c-bc and write
`f=a(1-o)+(1-a)o`. Every f_h therefore also maps the cube into [0,1].
All f_h agree with Rule 30 on Boolean inputs, so induction proves that
they produce exactly the same trajectory from every Boolean initial row,
including the singleton. These are alternatives for interpolation between
bits, not alternative cellular automata on the bits.

First take

```
h_flat(u) = 6u^5-15u^4+10u^3.
h_flat'(u) = 30u^2(1-u)^2 >= 0.
```

Both its first and second derivatives vanish at 0 and 1. The chain rule
then makes the gradient and Hessian of f_hflat zero at every Boolean
input. The gate graph has zero second fundamental form at those points,
and the Jacobian of each full-row update is zero at every Boolean row.
This holds in every finite causal window without taking an infinite-matrix
limit.

For the opposite behavior, for any integer K>=1 take

```
h_K(u) = [1-(1-u)^(2K)+u^(2K)]/2,
h_K'(u) = K[(1-u)^(2K-1)+u^(2K-1)] >= 0.
```

It fixes 0 and 1, and its derivative at both endpoints is K. At every
Boolean row x, the full-row derivative of this extension is K times the
derivative of the standard multilinear extension. Since the successive
Boolean rows are identical for the two extensions, their T-step derivatives
satisfy, on each finite dependency cone,

```
D(F_K^T)(x) = K^T D(F^T)(x).
```

There is an explicit nonzero coefficient at every T. The output at site i
after T updates depends on the initial site i-T through exactly one extreme
causal path. At every Boolean gate on that path,

```
partial f / partial a = 1-2(b OR c) in {-1,1}.
```

Consequently

```
|partial (F_K^T(x))_i / partial x_(i-T)| = K^T.
```

The flat extension instead gives zero for that real derivative as soon
as T>=1. Thus the same Boolean orbit admits zero tangent propagation or
arbitrarily large exponential tangent amplification, according to the
chosen smooth extension. No inference about P1, P2, or P3 follows merely
from either ambient behavior.

The conclusion is about noncanonical extensions. It does not forbid using
the standard multilinear extension together with an independently proved
theorem on its Boolean invariant set, or another geometrically specified
embedding with an exact center readout. It also does not identify real
derivatives with Boolean finite differences.

## 4. The exact wave equation and cancellation of growing linear modes

Reuse the already established integer source

```
D_i(x) = x_i x_(i+1) + 2x_(i-1)x_i
         + 2x_(i-1)(1-x_i)x_(i+1),
(Fx)_i = x_(i-1)+x_i+x_(i+1)-D_i(x).
```

For a finite row define its spatial Fourier amplitudes

```
X_t(theta) = sum_i x_i^t exp(i theta i),
Q_t(theta) = sum_i D_i(x^t) exp(i theta i),
lambda(theta) = 1+2 cos(theta).
```

Index shifting gives the exact forced-wave equation

```
X_(t+1) = lambda X_t - Q_t.                         (1)
```

The nonlinearity is entirely in Q_t, which is computed on the actual
Boolean row. It has not been removed or averaged. For |theta|<pi/2,
lambda>1. Iterating (1) gives, for every T,

```
sum_(t<T) Q_t/lambda^(t+1) = X_0-X_T/lambda^T.       (2)
```

If the initial support lies in an interval of width w, finite propagation
and the binary values give `|X_T|<=w+2T`. The source is supported in an
interval of width at most w+2t+2 and satisfies 0<=D_i<=3. Hence the infinite
series in (2) converges absolutely and

```
sum_(t>=0) Q_t(theta)/lambda(theta)^(t+1) = X_0(theta),
|sum_(t>=T) Q_t(theta)/lambda(theta)^(t+1)|
    <= (w+2T)/lambda(theta)^T.                       (3)
```

For the singleton, w=1 and X_0(theta)=1. At theta=0 this is the exact
positive mass identity `sum_t 3^(-t-1) sum_i D_i(x^t)=1`.

This is a consequence of the known forced-wave equation and finite support,
not a new seed cancellation estimate for a prize problem. It says that the
apparently growing linear modes are cancelled by their nonlinear source.
Treating that source as a small perturbation would contradict (3).
The real pair (X_t,Q_t) at theta=0, or four real coordinates
`(Re X_t, Im X_t, Re Q_t, Im Q_t)` at a general angle, do not yet have a
closed update: (1) supplies X_(t+1), not Q_(t+1).

Spatial Fourier inversion does retain the center exactly:

```
c_t = (1/(2 pi)) integral_(-pi)^pi X_t(theta) dtheta.
```

But (3) bounds an exponentially discounted history on part of the frequency
range. It does not bound the undiscounted time sum of this center readout.
The previously proved quarter-wave identity remains the more direct P2
connection:

```
A(T)-T/2 = P_T + sum_(t<T)(K_t-1/2).
```

A new geometric or wave proof must control that expression, or another
proved sufficient center observable, using the singleton initial condition.

## 5. Exact verification and status

`verify_geometry.py` checks the Boolean gate against rule number 30, the
graph shear, the flat first and second derivatives, the symbolic K-family
endpoint identities, directly composed polynomial gradient controls, the
integer wave source, and the finite telescope. It rejects an altered gate.
The all-time and all-K conclusions follow from the chain rule, the unique
extreme causal path, and the displayed finite-support argument. No measured
Lyapunov exponent or fitted Fourier decay is used.

```
uv run --no-project python -B experiments/rule30/geometric-wave-lift/verify_geometry.py --output experiments/rule30/geometric-wave-lift/geometry-algebra.json
```

**Proved:** the scoped graph and interpolation statements above; the wave
sum rule as a corollary of existing identities.

**Refuted:** the inference that Boolean Rule 30 uniquely determines the
tangent contraction or amplification of an unspecified smooth relaxation.

**Open:** a seed-preserving geometric state with useful closed evolution and
a sufficient center estimate; the singleton nonlinear-current bound; P1,
P2, and P3. **No prize or reduction-ladder statement changes status.**
