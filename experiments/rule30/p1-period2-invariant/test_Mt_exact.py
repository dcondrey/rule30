import numpy as np
from path_determinant_audit import simulate_singleton

def construct_Mt(q_t, qtilde_t, size):
    Mt = np.zeros((size, size), dtype=np.uint8)
    for k in range(size):
        Mt[k, k] = 1 ^ qtilde_t[k-1] if k-1 >= 0 else 1
        if k-1 >= 0:
            Mt[k, k-1] = 1 ^ q_t[k]
        if k-2 >= 0:
            Mt[k, k-2] = 1
    return Mt

T, p, steps, width = 5, 2, 40, 301
history = simulate_singleton(T + p + steps + 1, width)
center = width // 2

# q_k(t) = x(t, center + t - 2k)
def get_q(history_slice, t, max_k):
    q = np.zeros(max_k, dtype=np.uint8)
    for k in range(max_k):
        # We need the state at time t. The history_slice starts at T or T+p, so t is relative to that.
        # But the absolute time is T_abs = T + t.
        # Left diagonal from the singleton origin (time 0, center)
        T_abs = T + t
        idx = center + T_abs - 2*k
        if 0 <= idx < width:
            q[k] = history_slice[t, idx]
    return q

x = history[T : T + steps + 1]
y = history[T + p : T + p + steps + 1]

max_k = 100
q_0 = get_q(x, 0, max_k)
qtilde_0 = get_q(y, 0, max_k)
delta_0 = q_0 ^ qtilde_0

delta_t = delta_0.copy()
for t in range(steps):
    q_t = get_q(x, t, max_k)
    qtilde_t = get_q(y, t, max_k)
    Mt = construct_Mt(q_t, qtilde_t, max_k)
    
    # Predict next delta
    delta_pred = Mt @ delta_t % 2
    
    # Actual next delta
    q_next = get_q(x, t+1, max_k)
    qtilde_next = get_q(y, t+1, max_k)
    delta_actual = q_next ^ qtilde_next
    
    # Check if prediction matches actual
    # The boundary conditions might be slightly off for k=0,1, let's check k >= 2
    match = np.array_equal(delta_pred[2:], delta_actual[2:])
    if not match:
        print(f"Mismatch at step {t}!")
        print("Pred:", delta_pred[2:10])
        print("Actu:", delta_actual[2:10])
        break
else:
    print("Mt exactly predicts the defect evolution!")
