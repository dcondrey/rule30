"""Per-seed pure forward closures (windows 28..36) for the W18 seeds the W16-built certificate misses."""
import sys, json
sys.argv = [sys.argv[0], "0011", "18"]
import cycle_closure as cc
from common import WORDS, ZERO, eventual_pattern, trajectory_x1
out = {}
for word, Rs in (("0011", [69454, 125284, 190820, 200526]), ("0001", [132104, 157282, 232344, 241192])):
    cc.drive, cc.zero = WORDS[word], ZERO[word]
    cc.LAB24 = __import__("numpy").load(f"labels_{word}_L24.npy")
    for R in Rs:
        x1, _ = trajectory_x1(R, WORDS[word], 4000)
        v = eventual_pattern(x1, ZERO[word], 3000, 4000)
        _, (R_, v_, res) = None, cc.one((R, v))
        first = next((r["L"] for r in res["pure"] if r["status"] == "SAFE"), None)
        out[f"{word}:{R}"] = dict(v=v, smallest_window=first, pure=res["pure"])
        print(word, R, v, first, [(r["L"], r["cycle_states"], r["status"], r["size"]) for r in res["pure"]], flush=True)
json.dump(out, open("escapees_W18.json", "w"), indent=1)
