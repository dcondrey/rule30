"""Move the p1-cap18 filter verdict from the closed node cap18 to the open seam cap18_idx15,
whose Next prompt is where the route is read."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from research_catalog import ROOT, catalog_transaction
SYNTH = ROOT / "data/research-metadata/research_synthesis.json"
RID = "r30-filter-p1-cap18-or-entry"
apply = "--apply" in sys.argv
with catalog_transaction(write=apply):
    s = json.loads(SYNTH.read_bytes()); n = {x["id"]: x for x in s["nodes"]}
    assert RID in n["cap18"]["records"] and RID not in n["cap18_idx15"]["records"]
    n["cap18"]["records"].remove(RID); n["cap18_idx15"]["records"].append(RID)
    if apply: SYNTH.write_bytes(json.dumps(s, ensure_ascii=False, separators=(",", ":")).encode())
    print(dict(applied=apply, moved=RID, to="cap18_idx15"))
