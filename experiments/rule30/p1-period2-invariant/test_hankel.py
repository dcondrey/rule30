import numpy as np
from path_determinant_audit import simulate_singleton

def get_center_column(N):
    history = simulate_singleton(2*N, 2*N + 1)
    center = (2*N + 1) // 2
    return history[:, center]

def hankel_rank(N):
    c = get_center_column(N)
    H = np.zeros((N, N), dtype=np.uint8)
    for i in range(N):
        for j in range(N):
            H[i, j] = c[i+j]
    
    # rank over GF(2)
    mat = H.copy()
    rows, cols = mat.shape
    r = 0
    for col in range(cols):
        if r >= rows:
            break
        pivot = np.argmax(mat[r:, col]) + r
        if mat[pivot, col] == 1:
            mat[[r, pivot]] = mat[[pivot, r]]
            for i in range(rows):
                if i != r and mat[i, col] == 1:
                    mat[i] = mat[i] ^ mat[r]
            r += 1
    return r

for N in [10, 20, 50, 100, 200, 400, 800]:
    r = hankel_rank(N)
    print(f"N={N}, rank={r}")
