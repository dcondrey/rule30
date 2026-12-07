import numpy as np
from path_determinant_audit import simulate_singleton, construct_Ln

def test_factorization(T, p, steps, width):
    history = simulate_singleton(T + p + steps + 1, width)
    x = history[T : T + steps + 1]
    y = history[T + p : T + p + steps + 1]
    
    for n in range(steps):
        possible_b = {0, 1}
        for i in range(width - 1):
            U = 1 ^ x[n, i+1]
            V = 1 ^ y[n, i]
            
            next_b = set()
            for b_i in possible_b:
                a_i = U ^ b_i
                if a_i == 0:
                    if V == 0:
                        next_b.add(0)
                        next_b.add(1)
                else:
                    next_b.add(V)
            possible_b = next_b
            if not possible_b:
                print(f"Step {n}: NO FACTORIZATION EXISTS!")
                return False
                
    print("ALL steps factorized successfully!")
    return True

test_factorization(T=5, p=2, steps=10, width=51)
