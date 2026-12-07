import numpy as np
from path_determinant_audit import simulate_singleton, construct_Ln
T, p, steps, width = 5, 2, 120, 301
history = simulate_singleton(T + p + steps + 1, width)
center = width // 2
x = history[T : T + steps + 1]
y = history[T + p : T + p + steps + 1]
d_0 = x[0] ^ y[0]

# Check actual d_n(0)
for n in range(steps):
    if x[n, center] ^ y[n, center] == 1:
        print(f"Periodicity violated at actual step {n}: x={x[n, center]}, y={y[n, center]}")
        break
else:
    print("Periodicity held for all steps!")
