import numpy as np
from path_determinant_audit import simulate_singleton, construct_Ln

def test_factorization(T, p, steps, width):
    history = simulate_singleton(T + p + steps + 1, width)
    center = width // 2
    
    x = history[T : T + steps + 1]
    y = history[T + p : T + p + steps + 1]
    
    for n in range(steps):
        Ln = construct_Ln(x[n], y[n], width)
        
        # Try to find diagonal matrices A, B such that Ln = (S + A)(I + S^{-1} B)
        # S is the lower shift matrix: S[i, i-1] = 1
        # S^{-1} is the upper shift matrix: S^{-1}[i, i+1] = 1
        # Ln = S + B + A + A * S^{-1} * B
        # A * S^{-1} * B has entries (A S^{-1} B)[i, i+1] = A[i] B[i+1]
        # We need:
        # A[i] ^ B[i] = 1 ^ x_n[i+1]
        # A[i] & B[i+1] = 1 ^ y_n[i]
        
        A = np.zeros(width, dtype=np.uint8)
        B = np.zeros(width, dtype=np.uint8)
        
        # Can we solve this system?
        # A[i] ^ B[i] = U[i], A[i] & B[i+1] = V[i]
        # Since we just want to know if a factorization exists, we can use SAT or simple propagation.
        # Let's try to propagate from left to right.
        possible = True
        
        # B[0] can be 0 or 1. Let's see if either works.
        def solve_from(b0):
            a = np.zeros(width, dtype=np.uint8)
            b = np.zeros(width, dtype=np.uint8)
            b[0] = b0
            for i in range(width - 1):
                U = 1 ^ x[n, i+1]
                V = 1 ^ y[n, i]
                a[i] = U ^ b[i]
                
                # We need a[i] & b[i+1] = V
                if a[i] == 0:
                    if V == 1:
                        return False # contradiction
                    b[i+1] = 0 # could be 1 as well, let's just pick 0
                else:
                    b[i+1] = V
            return True

        if not (solve_from(0) or solve_from(1)):
            print(f"Step {n}: NO FACTORIZATION EXISTS!")
            return False
            
    print("ALL steps factorized successfully!")
    return True

test_factorization(T=5, p=2, steps=10, width=51)
