"""Write D_<WORD>_L<L>.npz as raw int32 files for census.c: lab (2^L), cpat, cnext.

Usage: uv run --offline --no-project --with numpy python dump_tables.py WORD L
"""
import sys
import numpy as np
w, L = sys.argv[1], int(sys.argv[2])
d = np.load(f"D_{w}_L{L}.npz")
d["lab"].astype(np.int32).tofile(f"D_{w}_L{L}.lab.bin")
np.stack([d["cpat"], d["cnext"]], axis=1).astype(np.int32).tofile(f"D_{w}_L{L}.cls.bin")
print(w, L, int((d["lab"] >= 0).sum()), len(d["cpat"]))
