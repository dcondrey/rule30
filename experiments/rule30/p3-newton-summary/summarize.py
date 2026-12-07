"""Collect m2 (exhaustive subspace) and m3 (kernel closure) outputs into results.json.

Run from 13-rule30 after m2_closure / m3_kernel_closure have written their logs:
  uv run python experiments/rule30/p3-newton-summary/summarize.py
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> None:
    out: dict = {"schema": "p3-newton-summary.results.v1", "m2": {}, "m3": {}}
    cur = None
    for line in (HERE / "m2_T4096.log").read_text().splitlines():
        m = re.match(r"file m2_data/(\S+)\.bin L (\d+) k (\d+) transitions (\d+) diagonal (\d+)", line)
        if m:
            cur = m.group(1)
            out["m2"][cur] = {"L": int(m.group(2)), "width": int(m.group(3)),
                              "transitions": int(m.group(4)), "diagonal": int(m.group(5)),
                              "by_r": {}}
            continue
        m = re.match(r"r (\d+) subspaces (\d+) decode_ok (\d+) closed (\d+)", line)
        if m and cur:
            out["m2"][cur]["by_r"][m.group(1)] = {
                "subspaces": int(m.group(2)), "decode_ok": int(m.group(3)), "closed": int(m.group(4))}
    for name, rec in out["m2"].items():
        closed = [int(r) for r, v in rec["by_r"].items() if v["closed"]]
        rec["r_star"] = min(closed) if closed else None
    for p in sorted(HERE.glob("m3_*.log")):
        lines = p.read_text().splitlines()
        tail = [x for x in lines if x.startswith("nonzero_kernel_vectors")]
        head = [x for x in lines if x.startswith("file ")]
        if not tail:
            continue
        vals = dict(zip(tail[0].split()[0::2], map(int, tail[0].split()[1::2])))
        hv = head[0].split()
        dims: dict[str, int] = {}
        for x in lines:
            if x.startswith("PROPER_DECODE"):
                d = x.split("dim=")[1]
                dims[d] = dims.get(d, 0) + 1
        out["m3"][p.stem[3:]] = {"transitions": int(hv[hv.index("transitions") + 1]),
                                 "diagonal": int(hv[hv.index("diagonal") + 1]),
                                 **vals, "proper_and_decode_by_dim": dims}
    out["sources_sha256"] = {f: hashlib.sha256((HERE / f).read_bytes()).hexdigest()
                             for f in ["fields.py", "m2_export.py", "m2_closure.c",
                                       "m3_kernel_closure.c", "m1_channel_span.py",
                                       "control_rule150_extension.py"]}
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")
    for k, v in out["m2"].items():
        print("m2", k, "r*", v["r_star"])
    for k, v in out["m3"].items():
        print("m3", k, {x: v[x] for x in ("transitions", "closure_full", "proper_and_decode")})


if __name__ == "__main__":
    main()
