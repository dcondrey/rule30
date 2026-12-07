import numpy as np
from path_determinant_audit import simulate_singleton

def get_center_column(N):
    history = simulate_singleton(2*N, 2*N + 1)
    center = (2*N + 1) // 2
    return history[:, center]

def hankel_det(N):
    c = get_center_column(N)
    H = np.zeros((N, N), dtype=np.uint8)
    for i in range(N):
        for j in range(N):
            H[i, j] = c[i+j]
    
    mat = H.copy()
    rows, cols = mat.shape
    det = 1
    for col in range(cols):
        pivot = np.argmax(mat[col:, col]) + col
        if mat[pivot, col] == 0:
            return 0
        if pivot != col:
            mat[[col, pivot]] = mat[[pivot, col]]
            # det = -det, but over F2 it's same
        for i in range(col + 1, rows):
            if mat[i, col] == 1:
                mat[i] = mat[i] ^ mat[col]
    return 1

for N in range(1, 40):
    d = hankel_det(N)
    print(f"N={N}, det={d}")
