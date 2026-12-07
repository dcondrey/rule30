#!/usr/bin/env python3
"""Exact algebra for Boolean-preserving smooth lifts; no trajectory census."""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path

import sympy as sp


def verify() -> dict:
    a, b, c, d, u = sp.symbols("a b c d u", real=True)
    K = sp.symbols("K", integer=True, positive=True)
    gate = a + b + c - b*c - 2*a*b - 2*a*c + 2*a*b*c
    vertices = list(itertools.product((0, 1), repeat=3))

    # The rule-number table is independent of the real interpolation.
    def matches_table(candidate):
        return all(candidate.subs(dict(zip((a, b, c), v)))
                   == ((30 >> (4*v[0] + 2*v[1] + v[2])) & 1)
                   for v in vertices)

    assert matches_table(gate)
    assert not matches_table(gate + 1)

    shear = sp.Matrix((a, b, c, d - gate))
    assert shear.jacobian((a, b, c, d)).det() == 1
    assert sp.expand((d - gate) + gate - d) == 0

    flat = 6*u**5 - 15*u**4 + 10*u**3
    assert sp.expand(sp.diff(flat, u) - 30*u**2*(1-u)**2) == 0
    for v in (0, 1):
        assert flat.subs(u, v) == v
        assert sp.diff(flat, u).subs(u, v) == 0
        assert sp.diff(flat, u, 2).subs(u, v) == 0

    flat_gate = gate.subs({a: flat.subs(u, a),
                          b: flat.subs(u, b),
                          c: flat.subs(u, c)}, simultaneous=True)
    assert matches_table(flat_gate)
    flat_derivatives = [sp.diff(flat_gate, x) for x in (a, b, c)]
    flat_hessian = sp.hessian(flat_gate, (a, b, c))
    for v in vertices:
        values = dict(zip((a, b, c), v))
        assert all(p.subs(values) == 0 for p in flat_derivatives)
        assert flat_hessian.subs(values) == sp.zeros(3)

    scaled = (1 - (1-u)**(2*K) + u**(2*K)) / 2
    slope = K*((1-u)**(2*K-1) + u**(2*K-1))
    # Normalize integer powers first; generic simplify leaves x^(2K)/x.
    assert sp.expand(sp.powsimp(sp.expand_power_base(sp.diff(scaled, u) - slope))) == 0
    for v in (0, 1):
        assert sp.simplify(scaled.subs(u, v) - v) == 0
        assert sp.simplify(slope.subs(u, v) - K) == 0

    # Universal chain rule at a Boolean vertex, retaining symbolic K.
    # These symbols denote an arbitrary gate gradient and Hessian.
    p, q, r = sp.symbols("p q r")
    assert sp.diag(K, K, K).T * sp.Matrix((p, q, r)) == K*sp.Matrix((p, q, r))
    extreme_signs = []
    for v in vertices:
        derivative = sp.diff(gate, a).subs(dict(zip((a, b, c), v)))
        assert derivative in (-1, 1)
        extreme_signs.append(int(derivative))

    # Direct composed-polynomial controls for the symbolic endpoint argument.
    direct_checks = 0
    for value in (1, 2, 4):
        h = sp.expand(scaled.subs(K, value))
        lifted = gate.subs({a: h.subs(u, a), b: h.subs(u, b),
                           c: h.subs(u, c)}, simultaneous=True)
        assert matches_table(lifted)
        for v in vertices:
            subs = dict(zip((a, b, c), v))
            for x in (a, b, c):
                assert sp.diff(lifted, x).subs(subs) == value*sp.diff(gate, x).subs(subs)
                direct_checks += 1

    # Integer wave source, checked as a polynomial identity, not by evolution.
    source = b*c + 2*a*b + 2*a*(1-b)*c
    assert sp.expand(gate - (a+b+c-source)) == 0
    assert all(0 <= source.subs(dict(zip((a, b, c), v))) <= 3 for v in vertices)

    # Finite telescope of X_(t+1)=lambda X_t-D_t, at arbitrary values of X.
    lam = sp.symbols("lambda", nonzero=True)
    telescope_checks = 0
    for T in (1, 2, 5):
        X = sp.symbols(f"X0:{T+1}")
        total = sum((lam*X[t]-X[t+1])/lam**(t+1) for t in range(T))
        assert sp.simplify(total - X[0] + X[T]/lam**T) == 0
        telescope_checks += 1

    return {
        "schema": "rule30-geometric-wave-lift-algebra-v1",
        "local_rule_vertices": len(vertices),
        "flat_gradient_and_hessian_vertices": len(vertices),
        "symbolic_positive_integer_scale": str(K),
        "direct_scaled_gradient_checks": direct_checks,
        "extreme_left_input_derivatives": extreme_signs,
        "arbitrary_state_telescope_checks": telescope_checks,
        "altered_gate_rejected": True,
        "new_trajectory_samples": 0,
        "scope": "Representation identities only; P1, P2, P3 remain open",
        "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = verify()
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
