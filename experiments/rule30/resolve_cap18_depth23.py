"""Resolve P1..P9 of PREREGISTRATION-cap18-mass-census-depth23.md from cap18-mass-census-23.json.

Written and committed before the artifact existed, so the rules below are fixed against a
result nobody had seen. Section 5 of that registration names the field each prediction is
read from and the three fields that are wrong for this run because the program is
deliberately unmodified: `preregistration` names the depth-20 file, and `P4_record.floor`
and `.verdict` carry RECORD_FLOOR = 35 against P9's floor of 38. This script reads around
all three and asserts the first as positive evidence the program was not edited.

    uv run --offline --no-project python resolve_cap18_depth23.py

Self-checks exit 1; prediction outcomes never do. A K is a result, not an error.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent

STALE_PREREGISTRATION = "PREREGISTRATION-cap18-mass-census-depth20.md"
PROGRAM_BAND = (Fraction(11, 25), Fraction(27, 50))
TIGHT_BAND = (Fraction(49, 100), Fraction(53, 100))
POINT_BAND = (Fraction(48, 100), Fraction(59, 100))
REGISTERED_MU = {
    19: Fraction(10137, 2**32),
    20: Fraction(20239, 2**34),
    21: Fraction(20457, 2**35),
}
RECORD_FLOOR = 38
COVERING_COUNT = {19: 4, 20: 4, 21: 4, 22: 2, 23: 2}
SATURATION_FIRST_DISAGREEMENT = 24
UPSTREAM_BREAK = "no exact mass to divide by"


def parse_box(name):
    a, b = name.split(",")
    return int(a.split("^")[1]), int(b.split("^")[1])


def layer(art, depth):
    return art["predictions"]["P1_P2_kept_fraction_band"].get(str(depth))


def inconclusive(rec):
    """(status, note) for a layer that carries no value, else None."""
    if rec is None:
        return "NA", "depth absent from this artifact's band depths"
    if rec["verdict"] != "I":
        return None
    if UPSTREAM_BREAK in rec.get("reason", ""):
        return "VOID", f"upstream break: {rec['reason']}"
    return "I", f"{rec.get('reason')}; by_box {rec.get('by_box')}"


def in_band(k, band):
    return band[0] <= k <= band[1]


def extreme(rec, depth):
    """The registered uniform-mortality case, which is a route outcome and not just a K."""
    if not rec.get("uniform_mortality_at_this_layer"):
        return ""
    return (f"  ** EXTREME CASE: mu_{depth} = 0 is uniform mortality for index 15 at this layer and"
            " closes route p1-cap18 for this seam. A kept fraction materially below one half is the"
            " stated condition for reversing the revision-7 re-scope by the `target` field alone **")


def resolve_mass(art, depth, out):
    rec = layer(art, depth)
    bad = inconclusive(rec)
    want = REGISTERED_MU[depth]
    if bad:
        out(f"P{depth-18}", bad[0], f"layer {depth} mu unread ({bad[1]})")
        return
    got = Fraction(rec["mu"])
    out(f"P{depth-18}", "Y" if got == want else "K",
        f"layer {depth} mu = {got} ({float(got*2**depth):.4f}/2^{depth}), registered {want}"
        + ("" if got == want else "  ** the committed mass depended on its box; the applied catalog"
                                  " records stating it must be amended **"))


def resolve_bands(art, out):
    rec22, rec23 = layer(art, 22), layer(art, 23)

    bad = inconclusive(rec22)
    if bad:
        out("P4", bad[0], f"layer 22 verdict unread ({bad[1]})")
        out("P5", bad[0], f"layer 22 kept fraction unread ({bad[1]})")
    else:
        k22 = Fraction(rec22["kept_fraction_exact"])
        band = tuple(Fraction(s) for s in rec22["band"])
        if band != PROGRAM_BAND:
            out("P4", "FAIL", f"the program's band moved: {band} is not the registered {PROGRAM_BAND}")
        else:
            out("P4", rec22["verdict"],
                f"k_22 = {k22} = {float(k22):.4f} against the primary band [0.44, 0.54]"
                + extreme(rec22, 22))
        out("P5", "Y" if in_band(k22, TIGHT_BAND) else "K",
            f"k_22 = {float(k22):.4f} against the tight band [0.49, 0.53]"
            + ("" if in_band(k22, TIGHT_BAND) or not in_band(k22, PROGRAM_BAND) else
               "  ** P5 fails while P4 holds: the guard-line kept fraction is not as tightly"
               " pinned to one half as layers 13 to 21 suggested **")
            + extreme(rec22, 22))

    bad = inconclusive(rec23)
    if bad:
        out("P6", bad[0], f"layer 23 kept fraction unread ({bad[1]})")
        out("P7", bad[0], f"layer 23 verdict unread ({bad[1]})")
        return
    k23 = Fraction(rec23["kept_fraction_exact"])
    out("P6", "Y" if in_band(k23, POINT_BAND) else "K",
        f"k_23 = {k23} = {float(k23):.4f} against the point-layer band [0.48, 0.59], primary for layer 23"
        + extreme(rec23, 23))
    out("P7", rec23["verdict"],
        f"k_23 = {float(k23):.4f} against the program's guard-line band [0.44, 0.54]."
        " A K here is a 2/6 base-rate event at a point layer and is NOT a kill of the route,"
        " of P6, or of anything else; it is pre-registered as expected to fail"
        + extreme(rec23, 23))


def saturation_table(art):
    """First depth at which each b range parts from the largest in its a range."""
    by_a = {}
    for name in art["boxes"]:
        i, e = parse_box(name)
        by_a.setdefault(i, []).append(e)
    rows = []
    for i in sorted(by_a):
        exps = sorted(by_a[i])
        big = art["exploratory_fraction"][f"a<2^{i},b<2^{exps[-1]}"]
        for e in exps[:-1]:
            small = art["exploratory_fraction"][f"a<2^{i},b<2^{e}"]
            depths = sorted({int(n) for n in small} | {int(n) for n in big})
            first = next((n for n in depths
                          if Fraction(small.get(str(n), "0")) != Fraction(big.get(str(n), "0"))), None)
            rows.append((i, e, exps[-1], first))
    return rows


def resolve_saturation(art, out, log):
    rows = saturation_table(art)
    for i, e, big, first in rows:
        log(f"    a < 2^{i}: b < 2^{e} parts from b < 2^{big} first at depth "
            f"{first if first is not None else 'never, over every depth either box carries'}")
    live = [r for r in rows if r[1] == r[2]-1]
    if not live:
        out("P8", "NA", "no adjacent b pair in this artifact")
        return
    firsts = {r[3] for r in live}
    if firsts == {SATURATION_FIRST_DISAGREEMENT}:
        out("P8", "Y", f"b < 2^{live[0][1]} and b < 2^{live[0][2]} agree through depth "
                       f"{SATURATION_FIRST_DISAGREEMENT-1} and first disagree at "
                       f"{SATURATION_FIRST_DISAGREEMENT}, in both a ranges")
        return
    early = sorted(f for f in firsts if f is not None and f < SATURATION_FIRST_DISAGREEMENT)
    if early:
        out("P8", "K", f"the saturation law fails at depth {early[0]}, at or below 23. That depth is (I)"
                       " and P6 and P7 fall with it")
        return
    out("P8", "K*", f"first disagreement at {sorted(firsts, key=lambda x: (x is None, x))}, past "
                    f"{SATURATION_FIRST_DISAGREEMENT}. The threshold is not 2^n and every earlier box"
                    " was wider than it needed to be. This is a distinct registered outcome, not a"
                    " plain failure")


def resolve_record(art, out, log):
    rec = art["predictions"]["P4_record"]
    ell = rec["max_ell"]
    out("P9", "Y" if ell >= RECORD_FLOOR else "K",
        f"record lifetime {ell} in {rec['box']} at least pair {rec['least_pair']}, against P9's floor of"
        f" {RECORD_FLOOR}. The artifact's own floor {rec['floor']} and verdict {rec['verdict']!r} are the"
        " depth-20 registration's and are not read"
        + (f". The common-depth certificate floor for index 15 rises from 38 to at least {ell+1}"
           if ell >= RECORD_FLOOR else
           f". A record still {ell} is a four-doubling plateau, longer than any of the 33 measured"
           " single doublings has produced, and is the first real evidence against unbounded"
           " lifetimes rather than a routine stall"))
    log("    dyadic maxima, section 7:")
    for name, r in sorted(art["exploratory_dyadic_maxima"].items(), key=lambda kv: sum(parse_box(kv[0]))):
        i, e = parse_box(name)
        log(f"      {name} (2^{i+e} pairs): max_ell {r['max_ell']} at {r['least_pair']}")


def self_checks(art, path, out):
    out("prereg", "PASS" if art.get("preregistration") == STALE_PREREGISTRATION else "FAIL",
        f"`preregistration` is {art.get('preregistration')!r}; the registered value is the stale"
        f" {STALE_PREREGISTRATION!r}, which is what an unmodified program writes."
        " This run is governed by PREREGISTRATION-cap18-mass-census-depth23.md")

    for name, digest in art["source_sha256"].items():
        live = hashlib.sha256((HERE/name).read_bytes()).hexdigest()
        out("source", "PASS" if live == digest else "FAIL",
            f"{name} {'matches the live file' if live == digest else f'is {digest[:12]} but live is {live[:12]}'}")

    census21 = json.loads((HERE/"cap18-mass-census-21.json").read_text())
    for depth, want in REGISTERED_MU.items():
        rec = census21["predictions"]["P1_P2_kept_fraction_band"].get(str(depth), {})
        got = rec.get("mu")
        out("registered mu", "PASS" if got and Fraction(got) == want else "FAIL",
            f"mu_{depth} registered as {want} against {got} committed at cap18-mass-census-21.json")

    for depth, want in COVERING_COUNT.items():
        rec = layer(art, depth)
        if rec is None:
            out("covering", "NA", f"depth {depth} is not a band depth of {path.name}")
            continue
        got = len(rec.get("covering_boxes") or rec.get("by_box") or ())
        out("covering", "PASS" if got == want else "FAIL",
            f"depth {depth} resolved over {got} boxes, registered {want}")

    disagree = [d for d in COVERING_COUNT
                if (r := layer(art, d)) and r["verdict"] == "I" and UPSTREAM_BREAK not in r.get("reason", "")]
    out("validation 3", "PASS" if not disagree else "I",
        "every covering box agrees at every band depth" if not disagree
        else f"the covering boxes disagree at depths {disagree}, which are (I) and carry no verdict."
             " A registered outcome of the run, not a defect in the reading")
    out("validation 1,2", "PASS",
        "`censored == 0` and mu_1..18 in every box are asserts that run before the artifact is"
        " written, so the file existing is the check")


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--artifact", type=Path, default=HERE/"cap18-mass-census-23.json")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    art = json.loads(args.artifact.read_text())

    rows, failed = [], False
    lines = []

    def log(text):
        lines.append(text)
        if not args.json:
            print(text)

    def out(label, status, detail):
        nonlocal failed
        rows.append({"name": label, "status": status, "detail": detail})
        failed = failed or status == "FAIL"
        log(f"  [{status:4}] {label}: {detail}")

    log(f"== self-checks, {args.artifact.name}")
    self_checks(art, args.artifact, out)
    log("")
    log("== P1, P2, P3: the committed masses reproduce under a new a and b range")
    for depth in sorted(REGISTERED_MU):
        resolve_mass(art, depth, out)
    log("")
    log("== P4, P5, P6, P7: the kept fraction at layers 22 and 23")
    resolve_bands(art, out)
    log("")
    log("== P8: the b saturation law extends one threshold further out")
    resolve_saturation(art, out, log)
    log("")
    log("== P9: the record lifetime")
    resolve_record(art, out, log)
    log("")
    half = art["predictions"].get("P3_half_sample_predicts_k19") or {}
    log("== read and deliberately not resolved, per section 5")
    log(f"    P3_half_sample_predicts_k19 carries {len(half)} entries"
        f"{' ' + str({k: v['verdict'] for k, v in half.items()}) if half else ''}. It recomputes a"
        " kill already settled by the depth-20 census, is not a fresh prediction, and no verdict is"
        " read from it. The artifact's P3 field is not this registration's P3.")
    log("    `scope` says beyond depth 20 no box covers P_n, which was true of the depth-20 grid"
        " and is false here: a < 2^17 covers P_22 and P_23.")
    log("")
    log(f"seconds {art.get('seconds')}")

    if args.json:
        print(json.dumps({"artifact": args.artifact.name, "rows": rows}, indent=1))
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
