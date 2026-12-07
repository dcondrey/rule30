"""Push the free residues of the seven words of two-sided-pin-sieve section 1 that deep_cones.py never reached
(the eleven candidate words minus the four already shown two-valued to depth about 400) to depths 240, 320, 400.
Same method and functions as ../two-sided-pin-sieve/deep_cones.py; writes push.jsonl (one line per residue).
Usage: uv run --offline --no-project --with python-sat --with numpy python -B push.py WORKERS LIMIT"""
import json, sys
from multiprocessing import Pool
from pathlib import Path
SIEVE = Path(__file__).resolve().parent.parent / "two-sided-pin-sieve"
sys.path.insert(0, str(SIEVE))
from deep_cones import analyse

DONE = {"0000000001", "00000011101", "00111111", "00001111111"}


def jobs(limit):
    cones = json.loads((SIEVE / "cones.json").read_text())
    probe = json.loads((SIEVE / "seed-probe.json").read_text())["summary"]["residues_with_no_late_disagreement"]
    out = []
    for w, rs in probe.items():
        r = cones["words"][w]
        free = [k for k, v in r["residues"][str(r["p"])].items() if v is None]
        if set(free) == set(rs) and w not in DONE:
            out += [(w, int(k), [240, 320, 400], limit) for k in free]
    return out


if __name__ == "__main__":
    workers, limit = int(sys.argv[1]), float(sys.argv[2])
    J = jobs(limit)
    print(json.dumps({"words": sorted({j[0] for j in J}), "residues": len(J)}), flush=True)
    with Pool(workers) as pool, open(Path(__file__).resolve().parent / "push.jsonl", "a") as f:
        for o in pool.imap_unordered(analyse, J):
            f.write(json.dumps(o) + "\n"); f.flush()
            print(json.dumps(o), flush=True)
