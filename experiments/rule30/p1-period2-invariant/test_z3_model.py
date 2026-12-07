from fastdk_core import distinct_final_states
from fastdk_fastedge import append_edge_fast

# Discovered parameters
C = 49
phi = [
    [-50, 0, 0, -50],
    [0, -50, -50, 0],
    [-50, -50, 0, -50],
    [-50, -50, -50, 0]
]
psi = [
    [0, 50, 50, 0],
    [0, 50, 50, 0],
    [0, 50, 50, 0],
    [0, 50, 50, 0]
]

def P(edge, endpoint):
    if len(edge) == 0:
        return C
    val = len(edge) * C
    for i in range(len(edge) - 1):
        val += phi[edge[i]][edge[i+1]]
    val += psi[edge[-1]][endpoint]
    return val

def test_model(n):
    states = distinct_final_states(n)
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
                    return False, f"Failed strict decrease: {P(edge, endpoint)} <= {P(next_edge, next_endpoint)}"
    return True, ""

for n in range(4, 13):
    ok, msg = test_model(n)
    print(f"n={n}: {'PASS' if ok else 'FAIL - ' + msg}")
