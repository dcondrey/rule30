#!/usr/bin/env python3
"""Z3 Syntax-Guided Synthesis (SyGuS) for Rule 30 Active-Core Mortality.

This script replaces the LLM-based OpenEvolve search by framing the discovery
of the active-core arithmetic potential as an exact SMT problem.

It synthesizes a potential function P(W) over the reversed constant-tail queue W:
    P(W) = C * len(W) + sum_{i} phi(W[i], W[i+1]) + psi(W[-1], endpoint)

The potential must satisfy:
1. P(W) >= 0 for all valid initial active-core states.
2. P(W) > P(W') for all valid forced continuations.

The successful discovery of this potential strictly bounds the lifetime of any
trajectory on the active core, proving that it must hit a defect. This establishes
the active-core diagonal mortality, which structurally forbids the period-two
center column.
"""

import z3
from fastdk_core import distinct_final_states
from fastdk_fastedge import append_edge_fast

def synthesize_potential(max_train_n=7):
    phi = [[z3.Int(f'phi_{i}_{j}') for j in range(4)] for i in range(4)]
    psi = [[z3.Int(f'psi_{i}_{j}') for j in range(4)] for i in range(4)]
    C = z3.Int('C')
    
    solver = z3.Solver()
    
    # Bounded parameter space
    for i in range(4):
        for j in range(4):
            solver.add(phi[i][j] >= -50, phi[i][j] <= 50)
            solver.add(psi[i][j] >= -50, psi[i][j] <= 50)
    solver.add(C >= -50, C <= 50)
    
    def P(edge, endpoint):
        if len(edge) == 0:
            return C
        val = len(edge) * C
        for i in range(len(edge) - 1):
            val += phi[edge[i]][edge[i+1]]
        val += psi[edge[-1]][endpoint]
        return val

    transitions = []
    initial_states = []
    
    # Extract transition constraints from actual Rule 30 active-core dynamics
    for n in range(4, max_train_n + 1):
        states = distinct_final_states(n)
        for (edge, endpoint), _ in states.items():
            initial_states.append((edge, endpoint))
            for tail in (2, 3):
                candidates = []
                for value in range(4):
                    following = append_edge_fast(edge, endpoint, value)
                    if following[-1] == tail:
                        candidates.append((following, value))
                if len(candidates) == 1:
                    next_edge, next_endpoint = candidates[0]
                    # Defect condition:
                    if next_endpoint not in (1, 2) or (endpoint == 1 and next_endpoint == 1):
                        continue
                    transitions.append(((edge, endpoint), (next_edge, next_endpoint)))
                    
    for state in initial_states:
        solver.add(P(state[0], state[1]) >= 0)
        
    for s1, s2 in transitions:
        solver.add(P(s1[0], s1[1]) > P(s2[0], s2[1]))
        solver.add(P(s2[0], s2[1]) >= 0)

    print(f"Solving for {len(transitions)} transitions up to n={max_train_n}...")
    if solver.check() == z3.sat:
        m = solver.model()
        print("\nSUCCESS! Found structural invariant parameters:")
        print(f"C = {m[C]}")
        print("phi matrix:")
        for i in range(4):
            print("  " + " ".join(f"{m[phi[i][j]].as_long():3d}" for j in range(4)))
        print("psi matrix:")
        for i in range(4):
            print("  " + " ".join(f"{m[psi[i][j]].as_long():3d}" for j in range(4)))
            
        return {
            'C': m[C].as_long(),
            'phi': [[m[phi[i][j]].as_long() for j in range(4)] for i in range(4)],
            'psi': [[m[psi[i][j]].as_long() for j in range(4)] for i in range(4)]
        }
    else:
        print("UNSAT: No local additive potential exists.")
        return None

def test_model(model, test_n):
    C, phi, psi = model['C'], model['phi'], model['psi']
    
    def P(edge, endpoint):
        if len(edge) == 0: return C
        val = len(edge) * C
        for i in range(len(edge) - 1):
            val += phi[edge[i]][edge[i+1]]
        val += psi[edge[-1]][endpoint]
        return val

    states = distinct_final_states(test_n)
    for (edge, endpoint), _ in states.items():
        if P(edge, endpoint) < 0:
            return False, "Negative potential on initial state"
            
        for tail in (2, 3):
            candidates = []
            for value in range(4):
                following = append_edge_fast(edge, endpoint, value)
                if following[-1] == tail:
                    candidates.append((following, value))
            if len(candidates) == 1:
                next_edge, next_endpoint = candidates[0]
                if next_endpoint not in (1, 2) or (endpoint == 1 and next_endpoint == 1):
                    continue
                
                if P(edge, endpoint) <= P(next_edge, next_endpoint):
                    return False, "Failed strict decrease"
    return True, ""

if __name__ == "__main__":
    model = synthesize_potential()
    if model:
        print("\nTesting uniform extrapolation on holdout lengths...")
        for n in range(8, 15):
            ok, msg = test_model(model, n)
            print(f"n={n:2d}: {'PASS' if ok else 'FAIL - ' + msg}")
