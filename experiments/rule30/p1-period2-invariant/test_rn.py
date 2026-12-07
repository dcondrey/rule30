import numpy as np
from path_determinant_audit import simulate_singleton, construct_Ln
T, p, steps, width = 5, 2, 120, 301
history = simulate_singleton(T + p + steps + 1, width)
center = width // 2
x = history[T : T + steps + 1]
y = history[T + p : T + p + steps + 1]
d_0 = x[0] ^ y[0]
j_star = np.where(d_0 == 1)[0][0]
print(f"j_star - center = {j_star - center}")
r_n = np.zeros(width, dtype=np.uint8)
r_n[center] = 1
for n in range(steps):
    Ln = construct_Ln(x[n], y[n], width)
    r_n = Ln.T @ r_n % 2
    if r_n[j_star] != 0:
        print(f"Non-zero at step {n+1}")
        break
else:
    print("Always zero!")
