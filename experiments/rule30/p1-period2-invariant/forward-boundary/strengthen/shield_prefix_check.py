"""Structure of the 30 robust shields of shield_classify.json (j* <= 17, L in {2,4,8}, buffer 16):
which are 4-periodic in time, and which of the two minimal period-4 blocks (width 3 and width 6)
each carries as a column prefix at some phase.
Run from P1: uv run --no-project python forward-boundary/strengthen/shield_prefix_check.py"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
MIN3 = ["000", "000", "100", "111"]
MIN6 = ["100110", "111101", "000001", "000011"]


def prefix_phase(block, minimal):
    L, w = len(block), len(minimal[0])
    for phase in range(L):
        if all(block[(phase + i) % L][:w] == minimal[i % 4] for i in range(L)):
            return phase
    return None


def main():
    d = json.load(open(os.path.join(HERE, "..", "shield_classify.json")))
    rows = []
    for s in d["shields"]:
        b, L = s["block"], s["L"]
        rows.append((L, s["jstar"], all(b[i] == b[(i + 4) % L] for i in range(L)),
                     prefix_phase(b, MIN3), prefix_phase(b, MIN6), s["trap_states"]))
    print("L j* 4-periodic prefix3-phase prefix6-phase trap-states")
    for r in rows:
        print(*r)
    l8 = [r for r in rows if r[0] == 8]
    print(f"shields: {len(rows)}; period 4: {sum(r[0] == 4 for r in rows)}; period 8: {len(l8)}")
    print(f"period-8 shields that are 4-periodic (a period-4 shield written with period 8): "
          f"{sum(r[2] for r in l8)}; genuinely period 8: {sum(not r[2] for r in l8)}")
    print(f"every shield carries the width-3 or the width-6 minimal block as a column prefix: "
          f"{all(r[3] is not None or r[4] is not None for r in rows)}")
    print(f"minimal by the script's criterion: {len(d['minimal'])}; "
          f"of which 4-periodic with L = 8: {sum(m['L'] == 8 for m in d['minimal'])}")


if __name__ == "__main__":
    main()
