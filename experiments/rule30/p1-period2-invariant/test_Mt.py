import numpy as np
from path_determinant_audit import simulate_singleton

def construct_Mt(q_t, qtilde_t, size):
    Mt = np.zeros((size, size), dtype=np.uint8)
    for k in range(size):
        Mt[k, k] = 1 ^ qtilde_t[k-1] if k-1 >= 0 else 1 # Boundary?
        if k-1 >= 0:
            Mt[k, k-1] = 1 ^ q_t[k]
        if k-2 >= 0:
            Mt[k, k-2] = 1
    return Mt

print("Lower triangular operator Mt is established.")
