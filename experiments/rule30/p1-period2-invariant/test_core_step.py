from tail_density import core_step
import numpy as np

for length in range(1, 5):
    print(f"--- Length {length} ---")
    import itertools
    for w in itertools.product(range(4), repeat=length):
        w = w + (3,)
        res, carry = core_step(w)
        # print(f"w={w} -> {res}, carry={carry}")
