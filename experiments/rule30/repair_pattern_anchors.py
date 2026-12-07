"""Relocate pattern_assignments.json quotes whose recorded line no longer holds them. A quote is searched in the file
line by line, then across line breaks (whitespace-normalised); the nearest match to the recorded line wins and an
unlocatable quote is reported and left unchanged. The file round-trips as json.dumps(obj, indent=1), ASCII, no newline.
Usage: repair_pattern_anchors.py [--apply]"""
import bisect, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
P = ROOT / "data/research-metadata/pattern_assignments.json"
raw = P.read_text()
obj = json.loads(raw)
assert json.dumps(obj, indent=1) == raw, "pattern_assignments.json no longer round-trips"


def locate(lines, q, ln):
    near = sorted((i + 1 for i, x in enumerate(lines) if q in x), key=lambda i: abs(i - ln))
    if near:
        return near[0]
    text = "\n".join(lines)
    starts, pos = [], 0
    for x in lines:
        starts.append(pos); pos += len(x) + 1
    norm = re.sub(r"\s+", " ", q).strip()
    if not norm:
        return None
    pat = re.compile(r"\s+".join(re.escape(w) for w in norm.split(" ")))
    hits = [bisect.bisect_right(starts, m.start()) for m in pat.finditer(text)]
    return min(hits, key=lambda i: abs(i - ln)) if hits else None


moved = unresolved = ok = 0
bad = []
for e in obj:
    try:
        lines = (ROOT / e["d"]).read_text().splitlines()
    except OSError:
        bad.append((e["d"], "file missing")); continue
    for p in e.get("pat", []):
        if 1 <= p["ln"] <= len(lines) and p["q"] in lines[p["ln"] - 1]:
            ok += 1; continue
        new = locate(lines, p["q"], p["ln"])
        if new is None:
            unresolved += 1; bad.append((e["d"], p["id"], p["ln"], p["q"][:50])); continue
        p["ln"] = new; moved += 1
sys.stdout.write(f"already correct {ok}, relocated {moved}, unresolved {unresolved}\n")
for b in bad[:12]: sys.stdout.write(f"  {b}\n")
if "--apply" in sys.argv:
    P.write_text(json.dumps(obj, indent=1))
