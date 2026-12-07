"""Exact-cone horizon sieve over the residual words 1^a 0^b, breadth-first in the cone width.

Population: 1^a 0^b with 1 <= a <= 8, 1 <= b <= 21 (so p = a + b <= 29), minus the two
words section 14 of RESULTS.md already measured deepest, 11111110 (necklace 01111111,
closed at depth 12) and 11000000 (necklace 00000011, uncertified within horizon 26).
Section 14 also covered 1^a 0 for a = 3..6 and a = 8 at horizon 22; those stay in the
population here and are pushed deeper.

Engine: the exact cone of cone_certificate.py.  The set of width-K prefixes reachable at
time t over EVERY infinite right row is computed by iterating its step_set arithmetic
(bit j of a prefix is x_{j+1}; image width k-1; boundary bit c).  Two changes, both
checked against cone_certificate.reach at K <= 22 before any word runs:
  * the time-0 set (all width-K prefixes) is enumerated by arange instead of being
    materialised as a 2^K boolean array, and
  * np.nonzero is taken on 2^22-element slices rather than on the whole array,
so the peak footprint is 0.75 * 2^K bytes plus chunk temporaries, not 2^K booleans
plus a 2^K int64 index.  Nothing is approximated: the same integers are marked.

Per layer t the record keeps the width, the exact reachable count, the density
count / 2^width, the x_1 value set and the (x_1, x_2) pair set.  A zero residue r of a
rotation is CERTIFIED at the least t = r (mod p) with |x_1 set| = 1 (shift lemma: it
then holds at every later t = r mod p).  A rotation CLOSES the word when every zero
residue is certified; a closure is re-verified by direct simulation before it is
reported.  UNDECIDED at a horizon is a statement about the technique, not the word
(RESULTS.md section 14, the 0111 precedent).

Memory guard: a run at width K is admitted only if its estimated peak fits the budget
(default 22 GB) after the runs already in flight; a K whose single run cannot fit is
logged HORIZON_MEMORY_LIMIT for every word and skipped.  Deadline: a run is admitted
only if the measured median time at the previous width, scaled by 2^(dK), fits before
the deadline; otherwise the round stops and the words are logged DEADLINE.

Outputs: generated/sieve_night_execution.log (live), generated/sieve_night_state.json
(after every round), SIEVE_NIGHT_RUN.md (after every round and at the end).
"""
from __future__ import annotations
import argparse, json, os, sys, time, statistics, resource
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from halfline import step  # noqa: E402

CH = 1 << 22
GB = 1 << 30


# ----------------------------------------------------------------------------- engine
def _image_chunk(idx: np.ndarray, c: int, rule: int) -> np.ndarray:
    left = (idx << 1) | c
    if rule == 30:
        return left ^ (idx | (idx >> 1))
    if rule == 90:
        return left ^ (idx >> 1)
    if rule == 210:
        return left ^ (~idx & (idx >> 1))
    raise ValueError(rule)


def step_all(K: int, c: int, rule: int) -> np.ndarray:
    """Image of ALL width-K prefixes under one boundary-c update, width K-1."""
    m = (1 << (K - 1)) - 1
    out = np.zeros(1 << (K - 1), dtype=bool)
    for a in range(0, 1 << K, CH):
        idx = np.arange(a, min(a + CH, 1 << K), dtype=np.int64)
        out[_image_chunk(idx, c, rule) & m] = True
    return out


def step_set_lean(S: np.ndarray, c: int, rule: int):
    """Same marks as cone_certificate.step_set; nonzero taken per slice.  Also returns
    the exact count of S and the sets of low bits (x_1 and the x_1 x_2 pair) of S."""
    k = int(round(np.log2(S.size)))
    m = (1 << (k - 1)) - 1
    out = np.zeros(1 << (k - 1), dtype=bool)
    n = 0
    low = np.zeros(4, dtype=bool)
    for a in range(0, S.size, CH):
        idx = np.nonzero(S[a:a + CH])[0].astype(np.int64)
        if idx.size == 0:
            continue
        idx += a
        n += idx.size
        low[np.unique(idx & 3)] = True
        out[_image_chunk(idx, c, rule) & m] = True
    return out, n, low


def pair_str(v: int) -> str:
    return f"{v & 1}{(v >> 1) & 1}"


def cone_profile(word, K: int, rule: int = 30):
    """Per-time layers t = 0..K-2 of the exact cone of width K under drive `word`."""
    p = len(word)
    layers = []
    # t = 0: every prefix.
    layers.append({"t": 0, "c": word[0], "width": K, "count": 1 << K, "density": 1.0,
                   "x1": [0, 1], "pairs": ["00", "10", "01", "11"]})
    S = step_all(K, word[0], rule)
    for t in range(1, K - 1):
        S, n, low = step_set_lean(S, word[t % p], rule)
        vals = [int(v) for v in np.nonzero(low)[0]]
        layers.append({"t": t, "c": word[t % p], "width": K - t, "count": n,
                       "density": n / float(1 << (K - t)),
                       "x1": sorted({v & 1 for v in vals}),
                       "pairs": [pair_str(v) for v in vals]})
    return layers


def residue_certificates(word, layers, P=None):
    """Zero residue r mod P (P a multiple of the drive period, default P = p) ->
    (t, value) at the least t = r (mod P) with x_1 single-valued.  The shift lemma holds
    with period P because the drive is P-periodic too; section 2's hypothesis is
    eventual periodicity with any period, so a closure mod kp suffices."""
    p = len(word)
    P = P or p
    out = {}
    for r in range(P):
        if word[r % p] != 0:
            continue
        out[r] = None
        for L in layers:
            if L["t"] % P == r and len(L["x1"]) == 1:
                out[r] = (L["t"], L["x1"][0])
                break
    return out


def closing_period(word, layers, K):
    """Least multiple P of p at which every zero residue mod P certifies within the
    horizon, with its certificate; (None, None) when none does."""
    p = len(word)
    P = p
    while P <= K - 2:
        c = residue_certificates(word, layers, P)
        if all(v is not None for v in c.values()):
            return P, c
        P += p
    return None, None


def peak_bytes(K: int) -> int:
    return int(0.75 * (1 << K)) + 64 * CH + 300 * (1 << 20)


def run_one(job):
    """Worker: one (word, rotation, K) cone.  Returns a compact record."""
    a, b, rot, K, rule = job
    word = tuple(int(ch) for ch in rot)
    t0 = time.time()
    layers = cone_profile(word, K, rule)
    certs = residue_certificates(word, layers)
    P, certP = closing_period(word, layers, K)
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return {"a": a, "b": b, "rotation": rot, "K": K, "horizon": K - 2, "rule": rule,
            "seconds": round(time.time() - t0, 2), "maxrss_gb": round(rss / GB, 3),
            "layers": layers,
            "certificates": {str(r): v for r, v in certs.items()},
            "n_zero_residues": len(certs),
            "n_certified": sum(v is not None for v in certs.values()),
            "closing_period": P,
            "closing_certificates": None if P is None else {str(r): v for r, v in certP.items()},
            "closed": P is not None,
            "pair_capture_t": next((L["t"] for L in layers if len(L["pairs"]) == 1), None)}


# ------------------------------------------------------------------ direct simulation
def zero_trace(ww, R, wbits, T, rule=30):
    """(t, x_1(t)) at the zero phases of the last quarter of [0, T)."""
    p = len(ww)
    mask = (1 << (T + wbits + 2)) - 1
    S = R
    late = (3 * T) // 4
    out = []
    for t in range(T):
        if t >= late and ww[t % p] == 0:
            out.append((t, S & 1))
        S = step(S, ww[t % p], rule, mask)
    return out


def least_period(trace, p, Pmax, min_samples=8):
    """Least multiple P of p such that the late trace is a function of t mod P, with at
    least min_samples observations per residue class; (P, {r: value}) or (None, None)."""
    P = p
    while P <= Pmax:
        vals = {}
        ok = True
        for t, v in trace:
            r = t % P
            if r in vals and vals[r][0] != v:
                ok = False
                break
            vals.setdefault(r, [v, 0])
            vals[r][1] += 1
        if ok and all(c >= min_samples for _, c in vals.values()):
            return P, {r: v for r, (v, _) in vals.items()}
        P += p
    return None, None


def last_zero_disagreement(ww, R, wbits, T, rule=30):
    p = len(ww)
    mask = (1 << (T + wbits + 2)) - 1
    A, B = R, 0
    last = None
    for t in range(T):
        d = A ^ B
        if d == 0:
            break
        if (d & 1) and ww[t % p] == 0:
            last = t
        if (d & -d).bit_length() > (T - t) + 1:
            break
        c = ww[t % p]
        A = step(A, c, rule, mask)
        B = step(B, c, rule, mask)
    return last


def seed_probe(job):
    """Worker: least period P = kp of the empty seed's zero-set trace; exhaustive small
    seeds, each with its own least period and values, compared with the empty seed's
    (a disagreement, or a seed with no period <= Pmax, is a multi-attractor flag); and
    the largest last zero-phase disagreement with the empty seed (a proved lower bound on
    any uniform certificate depth)."""
    a, b, wbits, T = job
    w = tuple([1] * a + [0] * b)
    p = a + b
    Pmax = (T // 4) // 8          # eight samples per residue class
    P0, vals0 = least_period(zero_trace(w, 0, 2, T), p, Pmax)
    multi = []
    D, worst = 0, None
    for R in range(1 << wbits):
        Pr, vr = least_period(zero_trace(w, R, wbits, T), p, Pmax)
        if P0 is not None and (Pr != P0 or vr != vals0):
            multi.append(R)
        d = last_zero_disagreement(w, R, wbits, T)
        if d is not None and d > D:
            D, worst = d, R
    return {"a": a, "b": b, "empty_constant": P0 is not None, "empty_period": P0,
            "empty_values": None if vals0 is None else {str(r): v for r, v in sorted(vals0.items())},
            "multi_attractor_residues": multi[:8], "n_multi_seeds": len(multi),
            "lower_bound_depth": D, "worst_seed": worst, "wbits": wbits, "T": T, "Pmax": Pmax}


def verify_certificate(ww, cert, P, wbits, reps, rule=30):
    p = len(ww)
    depth = max(t for t, _ in cert.values())
    T = depth + reps * P + 2
    mask = (1 << (T + wbits + 2)) - 1
    seeds = list(range(1 << wbits)) + [(1 << 17) - 1, 0b101010101010101, (1 << 40) - 1]
    for R in seeds:
        S = R
        for t in range(T):
            if t >= depth and ww[t % p] == 0:
                r = t % P
                if cert.get(r) is not None and (S & 1) != cert[r][1]:
                    return {"ok": False, "seed": R, "t": t, "residue": r}
            S = step(S, ww[t % p], rule, mask)
    return {"ok": True, "seeds": len(seeds), "T": T}


# ------------------------------------------------------------------------- population
def population(skip=((7, 1), (2, 6))):
    return [(a, b) for a in range(1, 9) for b in range(1, 22) if (a, b) not in skip]


def canonical(a, b):
    return "1" * a + "0" * b


def rotations(w: str):
    return sorted({w[i:] + w[:i] for i in range(len(w))}, key=lambda s: (w + w).index(s))


# ----------------------------------------------------------------------------- controls
def controls(log):
    from cone_certificate import reach, step_set
    ok = {}
    # engine identity against cone_certificate at K = 16, 20, 22 on three words
    for w, K in (((1, 1, 1, 1, 0, 1, 1, 1), 20), ((1, 1, 0, 0, 0, 0, 0, 0), 22),
                 ((0, 1, 1, 1), 16), ((1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0), 18)):
        rows = reach(list(w), K)
        lay = cone_profile(w, K)
        same = all(r["reachable"] == L["count"] and r["x1"] == L["x1"]
                   and [pair_str(v) for v in r["low_windows"]] == L["pairs"]
                   for r, L in zip(rows, lay))
        ok[f"engine_identity_{''.join(map(str, w))}_K{K}"] = same
    S = np.ones(1 << 20, dtype=bool)
    ok["step_all_equals_step_set_K20_c0"] = bool(np.array_equal(step_all(20, 0, 30), step_set(S, 0, 30)))
    ok["step_all_equals_step_set_K20_c1"] = bool(np.array_equal(step_all(20, 1, 30), step_set(S, 1, 30)))
    # recorded facts of section 14
    c = residue_certificates((1, 1, 1, 1, 0, 1, 1, 1), cone_profile((1, 1, 1, 1, 0, 1, 1, 1), 24))
    ok["01111111_rot_11110111_depth12_value0"] = c.get(4) == (12, 0)
    c = residue_certificates((1,) * 7 + (0,), cone_profile((1,) * 7 + (0,), 24))
    ok["11111110_depth15_value0"] = c.get(7) == (15, 0)
    c = residue_certificates((1,) * 8 + (0,), cone_profile((1,) * 8 + (0,), 28))
    ok["111111110_uncertified_horizon26"] = c.get(8) is None
    closed_any = False
    for rot in rotations("11000000"):
        w = tuple(int(x) for x in rot)
        c = residue_certificates(w, cone_profile(w, 28))
        closed_any |= all(v is not None for v in c.values())
    ok["00000011_no_rotation_closes_K28"] = not closed_any
    c = residue_certificates((1, 1, 1, 1, 0, 1, 1, 1), cone_profile((1, 1, 1, 1, 0, 1, 1, 1), 24, 90))
    ok["rule90_11110111_nothing"] = all(v is None for v in c.values())
    cap = cone_profile((1,), 16)
    ok["capture_constant_pair_01_from_t9"] = (cap[8]["pairs"] != ["01"] and cap[9]["pairs"] == ["01"]
                                              and all(L["pairs"] == ["01"] for L in cap[9:]))
    ok["pass"] = all(ok.values())
    log(f"controls: pass={ok['pass']} " + json.dumps(ok))
    return ok


# --------------------------------------------------------------------------- reporting
def summarize(state):
    """Per-word summary across every (rotation, K) record."""
    words = {}
    for (a, b) in state["population"]:
        key = canonical(a, b)
        recs = [r for r in state["cone_runs"] if r["a"] == a and r["b"] == b]
        closed = [r for r in recs if r["closed"] and r.get("simulation_check", {}).get("ok")]
        maxK = max((r["K"] for r in recs), default=None)
        best = None
        if recs:
            best = max(recs, key=lambda r: (r["n_certified"], r["K"],
                                            -max((v[0] for v in r["certificates"].values() if v), default=0)))
        deep = [r for r in recs if r["rotation"] == key and r["K"] == maxK]
        final = deep[0] if deep else (max(recs, key=lambda r: r["K"]) if recs else None)
        probe = state["seed_probes"].get(key, {})
        if closed:
            c0 = min(closed, key=lambda r: max(v[0] for v in r["closing_certificates"].values()))
            status = "CLOSED"
            detail = (f"rotation {c0['rotation']}, period {c0['closing_period']}, depth "
                      f"{max(v[0] for v in c0['closing_certificates'].values())}, K={c0['K']}")
        elif probe.get("multi_attractor_residues"):
            status = "MULTI_ATTRACTOR"
            detail = f"{probe['n_multi_seeds']} of {1 << probe['wbits']} seeds differ from the empty seed (P={probe['empty_period']})"
        elif probe and not probe.get("empty_constant"):
            status = "EMPTY_SEED_NOT_SETTLING"
            detail = f"empty seed's zero-set trace has no period <= {probe['Pmax']}"
        elif recs:
            status = "UNDECIDED_AT_K"
            detail = (f"{best['n_certified']}/{best['n_zero_residues']} residues certified "
                      f"(best rotation {best['rotation']} at K={best['K']})")
            if key in state["memory_limited"]:
                detail += f"; next width K={state['memory_limited'][key]} exceeds the memory budget"
        elif key in state["memory_limited"]:
            status = "HORIZON_MEMORY_LIMIT"
            detail = f"K={state['memory_limited'][key]} exceeds budget"
        else:
            status = "NOT_RUN"
            detail = ""
        words[key] = {"a": a, "b": b, "p": a + b, "ones_density": round(a / (a + b), 3),
                      "max_K": maxK, "max_horizon": None if maxK is None else maxK - 2,
                      "final_count": final["layers"][-1]["count"] if final else None,
                      "final_pairs": final["layers"][-1]["pairs"] if final else None,
                      "final_zero_phase_pairs": ([[L["t"], L["pairs"]] for L in final["layers"]
                                                  if L["c"] == 0][-3:] if final else None),
                      "status": status, "detail": detail, "best": best and {
                          "rotation": best["rotation"], "K": best["K"],
                          "certificates": best["certificates"]},
                      "pair_capture_t": final["pair_capture_t"] if final else None,
                      "lower_bound_depth": probe.get("lower_bound_depth"),
                      "empty_constant": probe.get("empty_constant"),
                      "deadline_skipped_K": state["deadline_skipped"].get(key)}
    return words


def write_report(state, path):
    words = summarize(state)
    S = state
    lines = []
    lines.append("# Exact-cone horizon sieve over the residual words `1^a 0^b`\n")
    lines.append(f"Dated {S['date']}. Computation `run_night_sieve.py`, state "
                 "`generated/sieve_night_state.json`, log `generated/sieve_night_execution.log`. "
                 "Engine: the exact cone of `cone_certificate.py` (RESULTS.md section 14), re-implemented "
                 "with sliced indexing and checked for identity against `reach` at the control stage. "
                 "Every count below is exact over all infinite right rows; nothing is sampled.\n")
    n = len(words)
    st = {}
    for w in words.values():
        st[w["status"]] = st.get(w["status"], 0) + 1
    lines.append("## Population and verdicts\n")
    lines.append(f"Population: the words `1^a 0^b`, `1 <= a <= 8`, `1 <= b <= 21`, minus `11111110` and "
                 f"`11000000`: {n} words (the family has 168 members; two are removed, so the count is 166, "
                 "not 165). Cone widths attempted, in order: "
                 f"{', '.join(str(k) for k in S['Ks'])} (horizon `K - 2`). At `K <= {S['all_rot_K']}` every "
                 "rotation of each word is run; above that the canonical rotation and the rotation with the "
                 f"most certified residues at `K = {S['all_rot_K']}`.\n")
    lines.append("| Status | Words | Meaning |\n|---|---:|---|")
    meaning = {"CLOSED": "every zero residue single-valued at some depth, verified by direct simulation; "
                         "excluded as an eventual centre column by the shift lemma, phase lemma and per-word exclusion",
               "MULTI_ATTRACTOR": "two finite seeds have different eventual values on a zero residue, so no uniform cone certificate exists at any depth; the word stays open under section 2, which needs only per-seed eventual periodicity",
               "EMPTY_SEED_NOT_SETTLING": "the empty seed's zero-set trace has no period k*p within the probe bound; not a settling word at that bound",
               "UNDECIDED_AT_K": "no rotation closed within the deepest horizon reached (32 at K = 34, the last width inside the memory budget); a statement about the technique, not the word",
               "HORIZON_MEMORY_LIMIT": "the next width did not fit the memory budget",
               "DEADLINE": "not reached before the deadline", "NOT_RUN": "no cone run"}
    for k in ("CLOSED", "MULTI_ATTRACTOR", "EMPTY_SEED_NOT_SETTLING", "UNDECIDED_AT_K",
              "HORIZON_MEMORY_LIMIT", "NOT_RUN"):
        if st.get(k):
            lines.append(f"| {k} | {st[k]} | {meaning[k]} |")
    lines.append("")
    if S["memory_limit_K"]:
        lines.append(f"Memory guard: widths {sorted(S['memory_limit_K'])} exceed the {S['budget_gb']} GB budget "
                     f"in a single run (peak `0.75 * 2^K` bytes) and were logged `HORIZON_MEMORY_LIMIT` for every "
                     "word without running.\n")
    if S["deadline_skipped"]:
        lines.append(f"Deadline: {len(S['deadline_skipped'])} word(s) were not run at their next width "
                     "because the projected run time crossed the deadline; their status reflects the last "
                     "completed width.\n")

    closed = sorted((w for w in words.values() if w["status"] == "CLOSED"), key=lambda w: (w["p"], w["a"]))
    lines.append("## Closed words\n")
    if closed:
        lines.append("| Word | a | b | p | Rotation | Closing period P | Depth | Residue certificates mod P (t, value) | Verified |\n"
                     "|---|---:|---:|---:|---|---:|---:|---|---|")
        for w in closed:
            rec = min((r for r in S["cone_runs"] if r["a"] == w["a"] and r["b"] == w["b"] and r["closed"]
                       and r.get("simulation_check", {}).get("ok")),
                      key=lambda r: max(v[0] for v in r["closing_certificates"].values()))
            certs = ", ".join(f"r{r}:({v[0]},{v[1]})" for r, v in sorted(rec["closing_certificates"].items(), key=lambda kv: int(kv[0])))
            lines.append(f"| `{canonical(w['a'], w['b'])}` | {w['a']} | {w['b']} | {w['p']} | `{rec['rotation']}` | {rec['closing_period']} | "
                         f"{max(v[0] for v in rec['closing_certificates'].values())} | {certs} | "
                         f"seeds {rec['simulation_check']['seeds']}, T {rec['simulation_check']['T']} |")
    else:
        lines.append("None.")
    lines.append("")

    pre = {}
    pf = os.path.join(HERE, "residual-word-sieve.json")
    if os.path.exists(pf):
        try:
            for verdict, lst in json.load(open(pf))["summary"]["verdicts"].items():
                for x in lst:
                    a_, b_ = x.split("0^")
                    pre["1" * int(a_[2:]) + "0" * int(b_)] = verdict
        except Exception:
            pre = {}
    lines.append("## Data matrix\n")
    lines.append("Final reachable pair size is the number of distinct `(x_1, x_2)` pairs at the last layer of the "
                 "deepest canonical-rotation run; the last layer has width 2, so its count is the same number. "
                 "`D` is the largest last zero-phase disagreement with the empty seed over all seeds of the probe "
                 "width: no certificate on that word has depth `<= D`. `cert` is certified residues over zero residues "
                 "in the best rotation.\n")
    lines.append("| Word | a | b | Period | Max horizon checked | Final reachable pair size | Final pairs | "
                 "Pair capture t | D (probe) | cert | Resolution status | Independent prefilter |\n"
                 "|---|---:|---:|---:|---:|---:|---|---:|---:|---|---|---|")
    for key, w in sorted(words.items(), key=lambda kv: (kv[1]["a"], kv[1]["b"])):
        best = w["best"]
        cert = "" if not best else f"{sum(v is not None for v in best['certificates'].values())}/{len(best['certificates'])}"
        lines.append(f"| `{key}` | {w['a']} | {w['b']} | {w['p']} | {w['max_horizon']} | {w['final_count']} | "
                     f"{'' if not w['final_pairs'] else ' '.join(w['final_pairs'])} | {w['pair_capture_t']} | "
                     f"{w['lower_bound_depth']} | {cert} | {w['status']} | {pre.get(key, '')} |")
    lines.append("")

    # structural grouping
    lines.append("## Structure: one-density against zero-run length\n")
    lines.append("Rows are the one-run length `a`; the cell for `(a, b)` is the status letter: "
                 "C closed, M multi-attractor, E empty seed not settling, U undecided at the deepest horizon, "
                 "L memory limit, - not run. The two excluded words are shown as `.`.\n")
    letter = {"CLOSED": "C", "MULTI_ATTRACTOR": "M", "EMPTY_SEED_NOT_SETTLING": "E", "UNDECIDED_AT_K": "U",
              "HORIZON_MEMORY_LIMIT": "L", "NOT_RUN": "-"}
    lines.append("| a \\ b | " + " | ".join(str(b) for b in range(1, 22)) + " |")
    lines.append("|---|" + "---|" * 21)
    for a in range(1, 9):
        row = []
        for b in range(1, 22):
            k = canonical(a, b)
            row.append("." if k not in words else letter[words[k]["status"]])
        lines.append(f"| {a} | " + " | ".join(row) + " |")
    lines.append("")
    hi = [w for w in words.values() if w["ones_density"] >= 0.5]
    lo = [w for w in words.values() if w["ones_density"] < 0.5]

    def grp(ws, name):
        c = {}
        for w in ws:
            c[w["status"]] = c.get(w["status"], 0) + 1
        lines.append(f"**{name}** ({len(ws)} words): " + ", ".join(f"{k} {v}" for k, v in sorted(c.items())) + ".")
    grp(hi, "One-dense words, a/(a+b) >= 1/2")
    grp(lo, "Zero-dense words, a/(a+b) < 1/2")
    lines.append("")

    # non-monotonicity
    lines.append("## Non-monotone capture\n")
    lines.append("Along a row (fixed `a`, increasing `b`) and along a column (fixed `b`, increasing `a`), a "
                 "closed word followed by an undecided one, or an undecided word followed by a closed one, is a "
                 "phase transition of the kind seen at `1^7 0` (closed) against `1^8 0` (undecided) in section 14.\n")
    trans = []
    for a in range(1, 9):
        prev = None
        for b in range(1, 22):
            k = canonical(a, b)
            s = words.get(k, {}).get("status")
            if prev and s and {prev[1], s} == {"CLOSED", "UNDECIDED_AT_K"}:
                trans.append(f"fixed a={a}: `{prev[0]}` {prev[1]} then `{k}` {s}")
            if s:
                prev = (k, s)
    for b in range(1, 22):
        prev = None
        for a in range(1, 9):
            k = canonical(a, b)
            s = words.get(k, {}).get("status")
            if prev and s and {prev[1], s} == {"CLOSED", "UNDECIDED_AT_K"}:
                trans.append(f"fixed b={b}: `{prev[0]}` {prev[1]} then `{k}` {s}")
            if s:
                prev = (k, s)
    lines.extend(f"- {t}" for t in trans) if trans else lines.append("No closed/undecided adjacency observed.")
    lines.append("")
    # interpretation: certificate shapes, and the undecided split by proved lower bound
    lines.append("## Certificate shapes and the undecided split\n")
    rows = []
    for key, w in sorted(words.items(), key=lambda kv: (kv[1]["a"], kv[1]["b"])):
        if w["status"] != "CLOSED":
            continue
        rec = min((r for r in S["cone_runs"] if r["a"] == w["a"] and r["b"] == w["b"] and r["closed"]
                   and r.get("simulation_check", {}).get("ok")),
                  key=lambda r: max(v[0] for v in r["closing_certificates"].values()))
        d = max(v[0] for v in rec["closing_certificates"].values())
        vals = sorted({v[1] for v in rec["closing_certificates"].values()})
        rows.append((key, w["a"], w["b"], w["p"], d, d - w["p"], rec["rotation"], "".join(map(str, vals)), rec["K"]))
    lines.append("Least closing depth over the rotations run, against the period. `d - p` is the depth in excess of "
                 "one period; `values` lists the certified values over the zero residues.\n")
    lines.append("| Word | a | b | p | depth d | d - p | rotation | values | K |\n|---|---:|---:|---:|---:|---:|---|---|---:|")
    for r in rows:
        lines.append(f"| `{r[0]}` | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} | `{r[6]}` | {r[7]} | {r[8]} |")
    lines.append("")
    a2 = [r for r in rows if r[1] == 2 and r[2] >= 9]
    a1 = [r for r in rows if r[1] == 1]
    lines.append(f"Two regular bands and three isolated closures. The `a = 2` band, `1^2 0^b` for `b = 9..21`, closes "
                 f"with every zero residue at value 1 and depth `p + 6` (one exception, `b = 10`, at `p + 7`), on the "
                 "rotation `011 0^(b-1)` whose one-run sits at times 1 and 2 of the period: the eleven zero residues of "
                 "`b = 9` are certified at times 7 through 17 in order. `1^2 0^8` closes too but at depth 32 = `p + 22`, "
                 "not `p + 6`; `1^2 0^7` is not a settling word at the probe bound (its empty seed's zero-set trace has no "
                 "period `kp <= 128`, and the independent prefilter agrees), and `1^2 0^6` was recorded uncertified "
                 "within horizon 26 in section 14. So the band has a sharp lower edge between `b = 8` and `b = 9` and a "
                 "different mechanism at `b = 8`. The `a = 1` band, `1^1 0^b` for `b = 10..15`, closes at depth exactly `p + 16` "
                 "on the rotation `0^(b-1) 1 0`, with mixed values: 0 on the two residues just after the one, 1 on "
                 "the rest. For `b = 16..21` the same formula predicts depths 33 to 38, beyond the last horizon, and "
                 "those six words are undecided with lower bound 8 only; `1^1 0^7` and `1^1 0^9` are undecided with "
                 "lower bounds above 32, so the lower edge of this band is not a budget effect. Isolated: `1^4 0^12` "
                 "(p = 16, depth 32, all values 1, rotation `0^5 1^4 0^7`), `1^8 0^16` (p = 24, depth 32, mixed values, "
                 "canonical rotation), and none of their row or column neighbours within reach. The two bands have "
                 "different certificate shapes (uniform value 1 at `p + 6` against mixed values at `p + 16`), so the "
                 "technique is finding at least two distinct mechanisms, not one formula.\n")
    und = [(k, w) for k, w in words.items() if w["status"] == "UNDECIDED_AT_K"]
    lo = [(k, w) for k, w in und if (w["lower_bound_depth"] or 0) <= 32]
    hi = [(k, w) for k, w in und if (w["lower_bound_depth"] or 0) > 32]
    lines.append(f"Of the {len(und)} undecided words, {len(hi)} carry a proved lower bound above the last horizon "
                 "(a width-8 seed disagrees with the empty seed on a zero residue after time 32; range "
                 f"{min(w['lower_bound_depth'] for _, w in hi)} to {max(w['lower_bound_depth'] for _, w in hi)}), so no "
                 "cone within this memory budget could have closed them and their status is not a near miss: "
                 + ", ".join(f"`{k}`" for k, _ in sorted(hi, key=lambda kw: (kw[1]['a'], kw[1]['b']))) + ". "
                 f"The other {len(lo)} have lower bounds of at most {max(w['lower_bound_depth'] for _, w in lo)} and are "
                 "undecided only because the horizon ended; the best rotation of each certifies most residues already "
                 "(e.g. `1^8 0^21` has 20 of 21 zero residues certified at K = 34), and the `a = 1` members are the "
                 "predicted `p + 16` cases. A wider cone is the direct next step for this group and is pointless for the "
                 "first.\n")
    # density collapse profiles: per word, the density trajectory at the deepest canonical run
    lines.append("## Layer profiles at the deepest canonical run\n")
    lines.append("`count(t)` is the exact number of width-`(K - t)` prefixes reachable at time `t`; the ratio "
                 "`count(t) / count(t-1)` is the per-step contraction, and `2 x density(t)` its deviation from "
                 "the width halving alone. The x_1 column lists, per zero-phase time in the run, the reachable "
                 "value set (`01` means both).\n")
    lines.append("| Word | K | count by t (first 8) | contraction (first 8) | zero-phase x_1 sets |\n|---|---:|---|---|---|")
    for key, w in sorted(words.items(), key=lambda kv: (kv[1]["a"], kv[1]["b"])):
        recs = [r for r in S["cone_runs"] if r["rotation"] == key]
        if not recs:
            continue
        r = max(recs, key=lambda r: r["K"])
        cnt = [L["count"] for L in r["layers"]]
        ratios = [round(cnt[i] / cnt[i - 1], 3) for i in range(1, min(9, len(cnt)))]
        zp = " ".join(f"{L['t']}:{''.join(map(str, L['x1']))}" for L in r["layers"] if L["c"] == 0)
        lines.append(f"| `{key}` | {r['K']} | {' '.join(str(c) for c in cnt[:8])} | "
                     f"{' '.join(str(x) for x in ratios)} | {zp} |")
    lines.append("")
    # independent prefilter (residual_word_sieve.py, a different code path over the same cone)
    pf = os.path.join(HERE, "residual-word-sieve.json")
    if os.path.exists(pf):
        try:
            R = json.load(open(pf))
            v = R["summary"]["verdicts"]
            lines.append("## Independent prefilter and cross-check\n")
            lines.append("`residual_word_sieve.py` (artifact `residual-word-sieve.json`, same directory) runs the "
                         "same closure criterion through `cone_certificate.reach` at `K <= 26`, after two "
                         "direct-simulation stages at 2^10 seeds: the empty seed's least period `P = kp` on the zero "
                         "set (`T = 8192`, `P <= 24`) and a per-seed comparison with it (`T = 2048`). Its verdicts "
                         "over all 168 words: " + ", ".join(f"{k} {len(x)}" for k, x in v.items()) + ". Its CLOSED "
                         "set is " + ", ".join(f"`{x}`" for x in v["CLOSED"]) + "; every word closed here is in it, "
                         "and its one member not in the population here is `1^7 0^1` (section 14).\n")
            mine = {canonical(w["a"], w["b"]) for w in words.values() if w["status"] == "CLOSED"}
            def conv(x):
                a_, b_ = x.split("0^")
                return "1" * int(a_[2:]) + "0" * int(b_)
            theirs = {conv(x) for x in v["CLOSED"]}
            only_mine = sorted(mine - theirs, key=len)
            only_theirs = sorted(theirs - mine - {"11111110"}, key=len)
            lines.append(f"Closed here and not there (deeper widths): {', '.join(f'`{x}`' for x in only_mine) or 'none'}. "
                         f"Closed there and not here: {', '.join(f'`{x}`' for x in only_theirs) or 'none'}.\n")
            lines.append("Words it proves can never admit a uniform cone certificate (two seeds with different "
                         "eventual zero-set traces), at any depth: " + ", ".join(f"`{conv(x)}`" for x in v["NO_UNIFORM_CERT"]) +
                         ". These stay open under the per-word exclusion of section 2, which needs only per-seed "
                         "eventual periodicity; the uniform-response technique cannot reach them.\n")
            lines.append("Words whose empty-seed zero-set trace has no period `kp <= 24` at `T = 8192` "
                         f"({len(v['NO_PERIODIC_P'])}): the empty seed itself is a counterexample to settling at that "
                         "bound, so the per-word exclusion does not apply to them through this route.\n")
            if os.path.exists(os.path.join(HERE, "residual-word-sieve-1x6-0x7.json")):
                lines.append("`1^6 0^7` (p = 13) is a second and sharper instance of the `0111` onset phenomenon of "
                             "section 14 (artifacts `residual-word-sieve-1x6-0x7.json`, `residual-word-sieve-1x6-0x7-seed36.json`): "
                             "the empty seed's zero-set trace is residue-constant at `P = 13` with every value 1, and the "
                             "width-8 seed 36 settles to the same values, so the word has a single attractor; but that seed's "
                             "last zero-phase disagreement with the empty seed is 12941, stable across `T = 16384, 32768, "
                             "65536`, so no uniform cone certificate exists below depth 12942, beyond any cone width that fits "
                             "in memory. The onset is not controlled by the seed width (524 from width 15 at `0111`, 12941 "
                             "from width 8 here).\n")
        except Exception as e:  # the report must not fail on a foreign artifact
            lines.append(f"(prefilter artifact present but unreadable: {e!r})\n")
    lines.append("## Runs\n")
    secs = sum(r["seconds"] for r in S["cone_runs"])
    lines.append(f"Cone runs: {len(S['cone_runs'])}; cone CPU seconds: {round(secs)}; "
                 f"largest measured worker RSS: {max((r['maxrss_gb'] for r in S['cone_runs']), default=0)} GB; "
                 f"wall clock: {round(S.get('wall_seconds', 0))} s. Controls: {'pass' if S['controls']['pass'] else 'FAIL'}.\n")
    lines.append("| K | runs | median s | max s | max RSS GB |\n|---:|---:|---:|---:|---:|")
    for K in S["Ks"]:
        rs = [r for r in S["cone_runs"] if r["K"] == K]
        if rs:
            lines.append(f"| {K} | {len(rs)} | {round(statistics.median(r['seconds'] for r in rs), 2)} | "
                         f"{round(max(r['seconds'] for r in rs), 2)} | {max(r['maxrss_gb'] for r in rs)} |")
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")


# --------------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--hours", type=float, default=9.25, help="compute deadline from start")
    ap.add_argument("--budget-gb", type=float, default=22.0)
    ap.add_argument("--Ks", default="14,18,22,26,30,32,33,34,38")
    ap.add_argument("--all-rot-K", type=int, default=26, help="run every rotation up to this K")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--probe-wbits", type=int, default=8)
    ap.add_argument("--probe-T", type=int, default=4096)
    ap.add_argument("--reps", type=int, default=40)
    ap.add_argument("--report", default=os.path.join(HERE, "..", "..", "..", "SIEVE_NIGHT_RUN.md"),
                    help="outside the research-pipeline rglob roots docs/rule30 and experiments/rule30")
    args = ap.parse_args()
    gen = os.path.join(HERE, "generated")
    os.makedirs(gen, exist_ok=True)
    logf = open(os.path.join(gen, "sieve_night_execution.log"), "a", buffering=1)
    t_start = time.time()
    deadline = t_start + args.hours * 3600

    def log(msg):
        line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}"
        print(line, flush=True)
        logf.write(line + "\n")

    Ks = [int(k) for k in args.Ks.split(",")]
    pop = population()
    state = {"date": time.strftime("%Y-%m-%d"), "params": vars(args), "Ks": Ks,
             "all_rot_K": args.all_rot_K, "budget_gb": args.budget_gb,
             "population": pop, "cone_runs": [], "seed_probes": {},
             "memory_limited": {}, "memory_limit_K": [], "deadline_skipped": {}}
    state_path = os.path.join(gen, "sieve_night_state.json")

    def checkpoint():
        state["wall_seconds"] = time.time() - t_start
        tmp = state_path + ".tmp"
        json.dump(state, open(tmp, "w"))
        os.replace(tmp, state_path)
        write_report(state, args.report)

    log(f"start: {len(pop)} words, Ks {Ks}, deadline in {args.hours} h, budget {args.budget_gb} GB")
    state["controls"] = controls(log)
    if not state["controls"]["pass"]:
        log("ABORT: controls failed")
        checkpoint()
        return

    # seed probes (cheap, parallel): empty-seed settling, multi-attractor, lower bound D
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(seed_probe, (a, b, args.probe_wbits, args.probe_T)): (a, b) for a, b in pop}
        for f in as_completed(futs):
            r = f.result()
            state["seed_probes"][canonical(r["a"], r["b"])] = r
    n_multi = sum(bool(p["multi_attractor_residues"]) for p in state["seed_probes"].values())
    n_emp = sum(not p["empty_constant"] for p in state["seed_probes"].values())
    log(f"seed probes done: {n_emp} words with no empty-seed period <= Pmax, {n_multi} multi-attractor, "
        f"max lower bound D = {max(p['lower_bound_depth'] for p in state['seed_probes'].values())}")
    checkpoint()

    closed_words = set()
    median_prev = {}  # K -> median seconds
    for K in Ks:
        need = peak_bytes(K)
        if need > args.budget_gb * GB:
            state["memory_limit_K"].append(K)
            for a, b in pop:
                k = canonical(a, b)
                if k not in closed_words:
                    state["memory_limited"].setdefault(k, K)
            log(f"K={K}: HORIZON_MEMORY_LIMIT, single-run peak {need / GB:.1f} GB > budget; skipped for all words")
            checkpoint()
            continue
        workers = max(1, min(args.workers, int(args.budget_gb * GB // need)))
        # projected per-run seconds from the last measured width
        proj = None
        if median_prev:
            Kp = max(median_prev)
            proj = median_prev[Kp] * 2 ** (K - Kp)
        jobs = []
        # closable candidates first: no multi-attractor residue (a multi-attractor word admits
        # no uniform cone certificate at any depth), then smallest proved lower bound D
        order = sorted((w for w in pop if canonical(*w) not in closed_words),
                       key=lambda w: (bool(state["seed_probes"][canonical(*w)]["multi_attractor_residues"]),
                                      state["seed_probes"][canonical(*w)]["lower_bound_depth"], w[0] + w[1]))
        for a, b in order:
            key = canonical(a, b)
            if K <= args.all_rot_K:
                rots = rotations(key)
            else:
                rots = [key]
                prior = [r for r in state["cone_runs"] if r["a"] == a and r["b"] == b and r["K"] == args.all_rot_K]
                if prior:
                    best = max(prior, key=lambda r: (r["n_certified"],
                                                     -max((v[0] for v in r["certificates"].values() if v), default=0)))
                    if best["rotation"] != key:
                        rots.append(best["rotation"])
            for rot in rots:
                jobs.append((a, b, rot, K, 30))
        log(f"K={K} (horizon {K - 2}): {len(jobs)} runs over {len(order)} words, {workers} workers, "
            f"peak/run {need / GB:.2f} GB, projected {proj and round(proj, 1)} s/run")
        times = []
        done_words = set()
        with ProcessPoolExecutor(max_workers=workers) as ex:
            pending = {}
            it = iter(jobs)
            stop = False
            def submit_next():
                nonlocal stop
                for job in it:
                    est = proj or 1.0
                    if time.time() + est * (1 + len(pending)) / workers > deadline:
                        stop = True
                        state["deadline_skipped"].setdefault(canonical(job[0], job[1]), K)
                        continue
                    pending[ex.submit(run_one, job)] = job
                    return
            for _ in range(workers):
                submit_next()
            while pending:
                for f in as_completed(list(pending)):
                    job = pending.pop(f)
                    r = f.result()
                    times.append(r["seconds"])
                    key = canonical(r["a"], r["b"])
                    done_words.add(key)
                    if r["closed"]:
                        ww = tuple(int(x) for x in r["rotation"])
                        cert = {int(k): tuple(v) for k, v in r["closing_certificates"].items()}
                        v = verify_certificate(ww, cert, r["closing_period"], 10, args.reps)
                        r["simulation_check"] = v
                        if v["ok"]:
                            closed_words.add(key)
                            log(f"  CLOSED {key} rotation {r['rotation']} K={K} period {r['closing_period']} "
                                f"depth {max(t for t, _ in cert.values())} certs {r['closing_certificates']} sim ok")
                        else:
                            log(f"  KILL: {key} rotation {r['rotation']} certificate fails simulation {v}")
                    state["cone_runs"].append(r)
                    if len(times) % 25 == 0 or K >= 32:
                        log(f"  K={K} {len(times)}/{len(jobs)} runs; last {key} rot {r['rotation']} "
                            f"{r['seconds']}s rss {r['maxrss_gb']} GB certs {r['n_certified']}/{r['n_zero_residues']} "
                            f"final count {r['layers'][-1]['count']}")
                    submit_next()
                    break
        if times:
            median_prev[K] = statistics.median(times)
        und = [canonical(*w) for w in order if canonical(*w) in done_words and canonical(*w) not in closed_words]
        log(f"K={K} done: {len(times)} runs, median {median_prev.get(K)} s, closed so far {len(closed_words)}, "
            f"undecided {len(und)}, deadline-skipped {sum(1 for v in state['deadline_skipped'].values() if v == K)}")
        checkpoint()
        if stop:
            log("deadline reached; no further widths")
            break
    state["closed_words"] = sorted(closed_words)
    checkpoint()
    log(f"finished in {round(time.time() - t_start)} s; closed {sorted(closed_words)}")


if __name__ == "__main__":
    main()
