#!/usr/bin/env python3
"""Hankel Matrix Minor Certificate for Rule 30 Center Column Nonperiodicity.

According to Christol's theorem and shift-register synthesis (Massey), the center
column sequence c_n is eventually periodic if and only if its generating function
C(z) is rational over F_2(z). This is equivalent to the infinite Hankel matrix
H_{i,j} = c_{i+j} having finite rank.

To prove nonperiodicity, we must prove that the sequence of principal minors
det(H_N) is non-zero infinitely often. By the Lindström-Gessel-Viennot lemma,
this determinant counts the parity of non-intersecting path families.

This script computes the exact Hankel determinants up to a large cutoff to
empirically confirm the unbounded linear complexity and to provide the raw
sequence of non-vanishing minors for structural parity proofs.
"""

import numpy as np
import sys

def step_rule30(row):
    l = np.roll(row, 1)
    c = row
    r = np.roll(row, -1)
    return l ^ (c | r)

def get_center_column(T_max):
    width = 2 * T_max + 1
    history = np.zeros((T_max, width), dtype=np.uint8)
    row = np.zeros(width, dtype=np.uint8)
    row[width // 2] = 1
    for t in range(T_max):
        history[t] = row
        row = step_rule30(row)
    return history[:, width // 2]

def hankel_determinant_sequence(max_N):
    c = get_center_column(2 * max_N)
    dets = []
    ranks = []
    
    for N in range(1, max_N + 1):
        H = np.zeros((N, N), dtype=np.uint8)
        for i in range(N):
            for j in range(N):
                H[i, j] = c[i+j]
        
        # Row reduction to find determinant and rank over GF(2)
        mat = H.copy()
        rows, cols = mat.shape
        r = 0
        det = 1
        for col in range(cols):
            pivot = np.argmax(mat[col:, col]) + col
            if mat[pivot, col] == 0:
                det = 0
                # Continue row reduction to find rank even if det is 0
            else:
                if pivot != col:
                    mat[[col, pivot]] = mat[[pivot, col]]
                for i in range(col + 1, rows):
                    if mat[i, col] == 1:
                        mat[i] = mat[i] ^ mat[col]
                r += 1
                
        # If det=0, rank is the number of pivots. 
        # Wait, the pivot loop above doesn't correctly compute rank if det=0 because it skips columns.
        # Let's recompute rank properly
        mat_rank = H.copy()
        r_exact = 0
        for col in range(cols):
            if r_exact >= rows:
                break
            pivot = np.argmax(mat_rank[r_exact:, col]) + r_exact
            if mat_rank[pivot, col] == 1:
                mat_rank[[r_exact, pivot]] = mat_rank[[pivot, r_exact]]
                for i in range(rows):
                    if i != r_exact and mat_rank[i, col] == 1:
                        mat_rank[i] = mat_rank[i] ^ mat_rank[r_exact]
                r_exact += 1
                
        dets.append(det)
        ranks.append(r_exact)
        
    return c, dets, ranks

def main():
    max_N = 200
    print(f"Computing Hankel matrix minors up to N={max_N}...")
    c, dets, ranks = hankel_determinant_sequence(max_N)
    
    print("\nSequence of Hankel determinants det(H_N):")
    print("".join(map(str, dets)))
    
    # Calculate how often it is non-zero
    non_zeros = sum(dets)
    print(f"\nNon-zero determinants: {non_zeros} out of {max_N} ({non_zeros/max_N*100:.1f}%)")
    
    # Check linear complexity profile (rank of H_N)
    print("\nLinear complexity profile L(2N) = rank(H_N):")
    for N in [10, 20, 50, 100, 150, 200]:
        if N <= max_N:
            print(f"N={N:3d}: rank={ranks[N-1]:3d} (Defect from full rank: {N - ranks[N-1]})")

if __name__ == "__main__":
    main()
