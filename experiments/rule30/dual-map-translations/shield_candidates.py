"""Deep re-test of candidate zero-set shields: list every undetermined zero time up to a wide horizon.

Run:  uv run --no-project python shield_candidates.py [FREE]
"""
import sys
from shielding_zero_set import masks

FREE = int(sys.argv[1]) if len(sys.argv) > 1 else 24
CANDIDATES = {
    "01": ["0101010", "0001010", "1010101", "0110001", "1001101"],
    "001": ["10101", "101010", "001011", "110001"],
    "011": ["10101", "011101", "101000"],
    "0111": ["10101", "00111", "01010", "00001", "11101"],
}

if __name__ == "__main__":
    full, fm = masks(FREE)
    for d, us in CANDIDATES.items():
        drive = [int(ch) for ch in d]
        for u in us:
            cells = [full if ch == "1" else 0 for ch in u] + list(fm)
            horizon = len(cells) - 1
            undetermined = []
            for t in range(horizon + 1):
                if drive[t % len(drive)] == 0 and cells[0] not in (0, full):
                    undetermined.append(t)
                if t == horizon:
                    break
                b = full if drive[t % len(drive)] else 0
                cells = [(b if i == 0 else cells[i - 1]) ^ (cells[i] | cells[i + 1]) for i in range(len(cells) - 1)]
            print(f"drive {d:5s} u={u:8s} horizon={horizon:3d} undetermined zero times: {undetermined if undetermined else 'none'}", flush=True)
