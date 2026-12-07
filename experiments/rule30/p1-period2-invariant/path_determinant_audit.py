#!/usr/bin/env python3
import numpy as np

def step_rule30(row):
    l = np.roll(row, 1)
    c = row
    r = np.roll(row, -1)
    return l ^ (c | r)

def simulate_singleton(T_max, width):
    history = np.zeros((T_max, width), dtype=np.uint8)
    row = np.zeros(width, dtype=np.uint8)
    row[width // 2] = 1
    for t in range(T_max):
        history[t] = row
        row = step_rule30(row)
    return history

def construct_Ln(x_n, y_n, width):
    Ln = np.zeros((width, width), dtype=np.uint8)
    for i in range(1, width - 1):
        Ln[i, i-1] = 1
        Ln[i, i] = 1 ^ x_n[i+1]
        Ln[i, i+1] = 1 ^ y_n[i]
    return Ln

def gaussian_elimination(matrix):
    mat = matrix.copy()
    rows, cols = mat.shape
    r = 0
    pivot_cols = []
    for c in range(cols):
        if r >= rows:
            break
        pivot = np.argmax(mat[r:, c]) + r
        if mat[pivot, c] == 1:
            mat[[r, pivot]] = mat[[pivot, r]]
            for i in range(rows):
                if i != r and mat[i, c] == 1:
                    mat[i] = mat[i] ^ mat[r]
            pivot_cols.append(c)
            r += 1
    return mat[:r], pivot_cols

def search_span(T, p, max_steps, width):
    history = simulate_singleton(T + p + max_steps + 1, width)
    center = width // 2
    
    x = history[T : T + max_steps + 1]
    y = history[T + p : T + p + max_steps + 1]
    
    d_0 = x[0] ^ y[0]
    defect_indices = np.where(d_0 == 1)[0]
    if len(defect_indices) == 0:
        print("d_0 is zero")
        return
    
    j_star = defect_indices[0]
    print(f"T={T}, p={p}, defect at {j_star - center}")
    
    r_n = np.zeros(width, dtype=np.uint8)
    r_n[center] = 1
    r_list = [r_n.copy()]
    
    current_rn = r_n
    target = np.zeros(width, dtype=np.uint8)
    target[j_star] = 1

    for n in range(max_steps):
        Ln = construct_Ln(x[n], y[n], width)
        current_rn = Ln.T @ current_rn % 2
        r_list.append(current_rn.copy())
        
        # Check span every 10 steps
        if n % 5 == 0 or n == max_steps - 1:
            R_matrix = np.array(r_list)
            A = R_matrix.T
            augmented = np.column_stack((A, target))
            _, pivots = gaussian_elimination(augmented)
            cols = augmented.shape[1]
            if (cols - 1) not in pivots:
                print(f"SUCCESS: e_{j_star - center} is in span after {n+1} steps!")
                return
    print(f"FAIL: Not in span after {max_steps} steps.")

if __name__ == "__main__":
    search_span(T=5, p=2, max_steps=120, width=301)
    search_span(T=10, p=2, max_steps=150, width=401)
