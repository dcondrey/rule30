"""Independent re-check of the clocked-horizon claims from saved artifacts.

Re-derives from ../p2-orbit-window-horizon/orbit.bin, with a counting method
different from clocked.py's adjacent-in-lexsort scan (group counts by
np.unique over row tuples), and checks extended.json and clocked.json against it:

  V1  orbit.bin hash equals the registered records_sha256.
  V2  extended.json rows for every period in clocked.json equal clocked.json's.
  V3  predictions recomputed in integer arithmetic (T^2 >= p * 2^(2r+w)).
  V4  horizons recomputed from the rows; per period, no radius has phase-matched
      repeats without a kill (outcome C absent).
  V5  for every period and both sequences: at r_pair the stored first killing
      pair is a phase-matched kill in the raw data; at r_pair + 1 there is no
      phase-matched repeated pair; at r_half + 1 no phase-matched return; the
      repeated-pair and equal-K counts at r = 9 and r_pair match the stored rows.
  V6  outcome-A tolerances: every horizon within 2 of prediction and of null.
  V7  corrupted-input controls: each must make the checks fail.

Writes verification.json with status and sha256 of RESULTS.md and each artifact.
"""

from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ORBIT = HERE.parent / "p2-orbit-window-horizon" / "orbit.bin"
RECORD = np.dtype([("P", "<i8"), ("K", "<i8"), ("W", "<u8"), ("c", "u1")])
RECORDS_SHA256 = "550184d89b8174bf7c750cf21e01357df2f1b93923e82a6a84ecf09d2dd6a53d"
RMAX = 31
DISCLOSED_G5_FAILURES = [22]
ARTIFACTS = ("RESULTS.md", "SCOPE.md", "PREREGISTRATION.md", "clocked.py",
             "clocked.json", "extend.py", "extended.json", "extend.log",
             "reproduction.json")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def win(W: np.ndarray, r: int) -> np.ndarray:
    # centre cell at bit RMAX; window r = bits RMAX-r .. RMAX+r
    out = np.zeros(len(W), dtype=np.uint64)
    for j, b in enumerate(range(RMAX - r, RMAX + r + 1)):
        out |= ((W >> np.uint64(b)) & np.uint64(1)) << np.uint64(j)
    return out


def n_groups(*cols: np.ndarray) -> int:
    return int(len(np.unique(np.stack([c.astype(np.int64) if c.dtype != np.uint64
                                       else c.view(np.int64) for c in cols], axis=1),
                             axis=0)))


def pair_counts(p, w, wn, K):
    ph = np.arange(len(w)) % p
    g = n_groups(ph, w, wn)
    gk = n_groups(ph, w, wn, K)
    return len(w) - g, len(w) - gk  # repeated pairs, equal-K repeated pairs


def returns_count(p, w):
    ph = np.arange(len(w)) % p
    return len(w) - n_groups(ph, w)


def predicted(T: int, p: int, off: int) -> int:
    return max(r for r in range(RMAX + 1) if T * T >= p * (1 << (2 * r + off)))


def check(ext: dict, clk: dict, W: np.ndarray, K: np.ndarray, nullseq,
          fail: list[str], deep: bool = True) -> dict:
    T = ext["T"]
    periods = [int(p) for p in ext["periods"]]
    summary = {}
    # V2
    for p in clk["periods"]:
        for seq in ("orbit", "null"):
            if ext[seq][str(p)] != clk[seq][str(p)]:
                fail.append(f"V2 {seq} p={p} differs from clocked.json")
    for p in periods:
        pr = {"r_pair": predicted(T, p, 4), "r_half": predicted(T, p, 2)}
        if ext["predicted_birthday"][str(p)] != pr:
            fail.append(f"V3 p={p} prediction")
        hs = {}
        for seq in ("orbit", "null"):
            rows = ext[seq][str(p)]
            h = {k: max([x["r"] for x in rows if x[f]], default=-1)
                 for k, f in (("r_pair", "killing_pairs"), ("r_one", "all_rho"),
                              ("r_half", "half"))}
            if ext[f"{seq}_horizons"][str(p)] != h:
                fail.append(f"V4 {seq} p={p} horizons")
            for x in rows:
                if x["repeated_pairs"] > 0 and x["killing_pairs"] == 0:
                    fail.append(f"V4 {seq} p={p} r={x['r']} repeats without kill")
                if x["returns"] > 0 and not (x["half"] or x["all_rho"]):
                    fail.append(f"V4 {seq} p={p} r={x['r']} returns without kill")
            if max([x["r"] for x in rows if x["repeated_pairs"]], default=-1) != h["r_pair"]:
                fail.append(f"V4 {seq} p={p} kill below last repeat")
            if deep:
                Ws, Wn, Ks = (W[:-1], W[1:], K[:-1]) if seq == "orbit" else nullseq
                rp = h["r_pair"]
                s, t = rows[rp]["first_killing_pair"]
                w = win(Ws, rp); wn = win(Wn, rp)
                if not (s % p == t % p and w[s] == w[t] and wn[s] == wn[t] and Ks[s] != Ks[t]):
                    fail.append(f"V5 {seq} p={p} stored killing pair is not a kill")
                for r in sorted({9, rp}):
                    rep, eq = pair_counts(p, win(Ws, r), win(Wn, r), Ks)
                    x = rows[r]
                    if (rep, rep - eq) != (x["repeated_pairs"], x["killing_pairs"]):
                        fail.append(f"V5 {seq} p={p} r={r} counts {rep},{rep-eq}")
                if rp + 1 <= RMAX and pair_counts(p, win(Ws, rp + 1), win(Wn, rp + 1), Ks)[0]:
                    fail.append(f"V5 {seq} p={p} repeat above r_pair")
                rh = h["r_half"]
                if rh + 1 <= RMAX and returns_count(p, win(Ws, rh + 1)):
                    fail.append(f"V5 {seq} p={p} return above r_half")
            hs[seq] = h
        o, n = hs["orbit"], hs["null"]
        pred = {"r_pair": pr["r_pair"], "r_one": pr["r_half"] - 1, "r_half": pr["r_half"]}
        for k in pred:
            if abs(o[k] - pred[k]) > 2 or abs(o[k] - n[k]) > 2:
                fail.append(f"V6 p={p} {k} orbit {o[k]} pred {pred[k]} null {n[k]}")
        x9o, x9n = ext["orbit"][str(p)][9], ext["null"][str(p)][9]
        eo = x9o["repeated_pairs"] - x9o["killing_pairs"]
        en = x9n["repeated_pairs"] - x9n["killing_pairs"]
        z = (eo - en) / (eo + en) ** 0.5 if eo + en else 0.0
        summary[p] = {"orbit": o, "null": n, "pred": pred, "eqK_r9": [eo, en],
                      "z_r9": round(z, 2)}
        if z > 3:
            fail.append(f"V6 p={p} equal-K excess z={z:.2f}")
    return summary


def main() -> None:
    import clocked  # only for null_model, the registered null construction
    raw = ORBIT.read_bytes()
    fail: list[str] = []
    if hashlib.sha256(raw).hexdigest() != RECORDS_SHA256:
        fail.append("V1 records hash")
    rec = np.frombuffer(raw, dtype=RECORD)
    W, K = rec["W"].copy(), rec["K"].copy()
    nullseq = clocked.null_model(K[:-1], clocked.NULL_SEED)
    ext = json.loads((HERE / "extended.json").read_text())
    clk = json.loads((HERE / "clocked.json").read_text())
    repro = json.loads((HERE / "reproduction.json").read_text())
    if not (repro["identical"] and repro["committed_sha256"] == sha(HERE / "clocked.json")):
        fail.append("reproduction record")
    # G1..G4 must hold. G5 (null within 2 of prediction) must hold at every
    # period through 16; above 16 its one failure (p = 22, null +3) is
    # disclosed in RESULTS.md and must be exactly that set, no more.
    for g in ("G1_records_sha256", "G2_p1_matches_committed_fixture",
              "G3_identity", "G4_period_four_witness"):
        if not ext["gates"][g]:
            fail.append(f"extended.json {g} false")
    g5_bad = sorted(int(p) for p, v in ext["G5_per_period"].items() if not v)
    if [p for p in g5_bad if p <= 16] or g5_bad != DISCLOSED_G5_FAILURES:
        fail.append(f"G5 failures {g5_bad} != disclosed {DISCLOSED_G5_FAILURES}")
    summary = check(ext, clk, W, K, nullseq, fail)

    # V7 controls: each corruption must be caught.
    controls = {}
    p0 = 4
    rp = ext["orbit_horizons"][str(p0)]["r_pair"]
    s, t = ext["orbit"][str(p0)][rp]["first_killing_pair"]
    Kc = K.copy(); Kc[t] = Kc[s]  # erase the stored kill in the raw data
    ext1 = copy.deepcopy(ext)
    ext1["orbit"] = {str(p0): ext["orbit"][str(p0)]}; ext1["null"] = {str(p0): ext["null"][str(p0)]}
    ext1["periods"] = [p0]
    f1: list[str] = []
    check(ext1, {"periods": []}, W, Kc, nullseq, f1)
    controls["K_erased_at_stored_kill"] = bool(f1)
    ext2 = copy.deepcopy(ext1)
    ext2["orbit_horizons"][str(p0)]["r_pair"] += 3  # inflated horizon
    f2: list[str] = []
    check(ext2, {"periods": []}, W, K, nullseq, f2, deep=False)
    controls["horizon_inflated_by_3"] = bool(f2)
    clk3 = copy.deepcopy(clk)
    clk3["orbit"]["8"][12]["repeated_pairs"] += 1
    f3: list[str] = []
    check(ext, clk3, W, K, nullseq, f3, deep=False)
    controls["clocked_json_row_altered"] = bool(f3)
    if not all(controls.values()):
        fail.append("V7 a corrupted-input control passed")

    out = {
        "status": "pass" if not fail else "fail",
        "date": "2026-09-29",
        "failures": fail,
        "periods_checked": ext["periods"],
        "highest_period": max(ext["periods"]),
        "G5_failures": g5_bad,
        "controls_detected": controls,
        "summary": {str(p): v for p, v in summary.items()},
        "verifier_sha256": sha(Path(__file__)),
        "records_sha256": hashlib.sha256(raw).hexdigest(),
        "artifact_sha256": {a: sha(HERE / a) for a in ARTIFACTS},
    }
    (HERE / "verification.json").write_text(json.dumps(out, indent=1) + "\n")
    print(out["status"], fail[:10], controls)


if __name__ == "__main__":
    main()
