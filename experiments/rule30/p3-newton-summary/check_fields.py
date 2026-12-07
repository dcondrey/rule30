"""Independent checks of fields.py (run from 13-rule30 with uv run python)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fields import (literal_newton2_cell, literal_rule30, rows_newton2,  # noqa: E402
                    rows_rule30)

T = 96
r, lit = rows_rule30(T), literal_rule30(T)
assert all(((r[t] >> j) & 1) == lit[t][T + 1 - (j - t)] for t in range(T + 1) for j in range(2 * t + 1))
v, lv = rows_newton2(T), literal_newton2_cell(T)
assert all(((v[t] >> j) & 1) == (lv[t][j] if j < len(lv[t]) else 0) for t in range(T + 1) for j in range(2 * t + 3))


def split(x):
    return (sum(((x >> (2 * j)) & 1) << j for j in range(64)), sum(((x >> (2 * j + 1)) & 1) << j for j in range(64)))


assert split(v[2]) == (5, 2) and split(v[4]) == (17, 8)
print("fields ok through T =", T)
