#!/usr/bin/env python3
"""Audit of mutually constrained histories of overlapping diagonals.

Extracts the joint language of adjacent diagonal histories (q_{k-1}(t), q_k(t))
from the singleton orbit and identifies forbidden joint words that cannot be
explained by the single-diagonal actual-right language alone.
"""

import numpy as np

def step(row):
    l = row[:-2]
    c = row[1:-1]
    r = row[2:]
    return l ^ (c | r)

def run():
    T = 2000
    row = np.zeros(2 * T + 3, dtype=np.uint8)
    row[T + 1] = 1  # Singleton seed
    
    # Store q_k(t) = S_{k-t}(t)
    # At time t, cell x is at index T + 1 + x
    # q_k(t) = S_{k-t}(t) -> index T + 1 + k - t
    # Since we want a window of t, let's keep the full triangle.
    q = np.zeros((T, 2 * T + 3), dtype=np.uint8)
    
    for t in range(T):
        # The relevant k values at time t are such that k-t is in the active range.
        # Active range of x is roughly -t to t.
        # So k ranges from 0 to 2t.
        q[t, :] = row
        row = np.pad(step(row), (1, 1), mode='constant')

    print("Computed singleton orbit.")

    # We extract joint histories of length L for (q_{k-1}(t), q_k(t))
    L = 6
    joint_words = set()
    single_words = set()
    
    for k in range(T // 2, T - L):
        # Extract the sequence for a fixed diagonal k and k-1
        # q_k(t) = S_{k-t}(t). This means we look at q[t, T + 1 + k - t]
        
        for start_t in range(k // 2, k - L):
            hist_k = tuple(q[start_t + dt, T + 1 + k - (start_t + dt)] for dt in range(L))
            hist_k_minus_1 = tuple(q[start_t + dt, T + 1 + k - 1 - (start_t + dt)] for dt in range(L))
            
            single_words.add(hist_k)
            single_words.add(hist_k_minus_1)
            joint_words.add((hist_k_minus_1, hist_k))

    print(f"At length {L}:")
    print(f"  Distinct single diagonal histories: {len(single_words)}")
    print(f"  Distinct joint diagonal histories: {len(joint_words)}")
    print(f"  Independent combination would allow: {len(single_words)**2} joint histories")

    # Find if there are single histories a, b such that (a, b) is NEVER realized,
    # but the update rule wouldn't strictly forbid it without the larger spatial context.
    # Actually, q_k(t+1) = q_{k-2}(t) ^ q_{k-1}(t) ^ (1 - q_{k-1}(t)) q_k(t)
    # The joint history (q_{k-1}, q_k) completely determines q_{k+1} if we shift perspective,
    # but more importantly, the coupling restricts valid pairs.
    
    # We just want to output the ratio to show how heavily constrained the joint language is.
    print(f"  Constraint ratio (realized / independent): {len(joint_words) / (len(single_words)**2):.4f}")

if __name__ == "__main__":
    run()
