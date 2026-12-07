import numpy as np
from path_determinant_audit import simulate_singleton, construct_Ln, gaussian_elimination

def search_span_d0(T, p, max_steps, width):
    history = simulate_singleton(T + p + max_steps + 1, width)
    center = width // 2
    
    x = history[T : T + max_steps + 1]
    y = history[T + p : T + p + max_steps + 1]
    
    d_0 = x[0] ^ y[0]
    
    if np.sum(d_0) % 2 == 0:
        print(f"T={T}, p={p}: Weight of d_0 is EVEN ({np.sum(d_0)}). d_0^T d_0 = 0. This certificate won't yield 1.")
        # But maybe there's a modified d_0
        
    r_n = np.zeros(width, dtype=np.uint8)
    r_n[center] = 1
    r_list = [r_n.copy()]
    current_rn = r_n
    
    target = d_0

    for n in range(max_steps):
        Ln = construct_Ln(x[n], y[n], width)
        current_rn = Ln.T @ current_rn % 2
        r_list.append(current_rn.copy())
        
        if n == max_steps - 1:
            R_matrix = np.array(r_list)
            A = R_matrix.T
            augmented = np.column_stack((A, target))
            _, pivots = gaussian_elimination(augmented)
            cols = augmented.shape[1]
            if (cols - 1) not in pivots:
                print(f"SUCCESS: d_0 is in span after {n+1} steps!")
            else:
                print(f"FAIL: d_0 not in span after {max_steps} steps.")

if __name__ == "__main__":
    search_span_d0(T=1, p=2, max_steps=40, width=101)
    search_span_d0(T=2, p=2, max_steps=40, width=101)
    search_span_d0(T=3, p=2, max_steps=40, width=101)
