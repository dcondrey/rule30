"""Independent check of the checkerboard-tail theorems (RESULTS.md section 4).

Written against the definitions, sharing no code with checkerboard_tail.py or junction_profile.c:
cells are Python lists, one Rule 30 rule, explicit wall.

(V1) Junction autonomy: for v = "1" and j in {40, 77, 130}, the cells s(t, -(m_F(t) + delta)),
     m_F(t) = 2j + 1 - t, 0 <= delta <= D = 33, 0 <= t <= 2j, computed by direct simulation of the
     seed 1(01)^j, do not depend on j; they define the profile orbit P_t.
(V2) The orbit t -> (P_t|[0,33], t mod 2) computed by the cell-list recurrence alone returns to its
     start at t = 4096 and not before (so it is purely periodic with period 4096).
(V3) For every residue r in [0, 2048), the row at time 2j for j = r (+2048 if r < 40, to clear (V1)'s
     validity range) truncated to its first D + 1 cells is rebuilt from P_(2j) alone, run under the plain
     zero-wall rule, and its first (L1) failure gives the excess e(r) = K - j (valid while e <= 16).
     e is compared with direct simulation of the full seed for every j in [0, 8191] (file from
     cb_direct), so all four periods are covered.  The table must have maximum 16 and no class above.
(V4) For words v from the |v| <= 12 run (junction_profile output, theorem C2), the claimed maximum
     B_v is attained at the reported j* (when j* <= 1200) and not exceeded at 20 random j < 100 per
     word, by direct simulation.

(V5) Deep-tau consistency of junction_profile (the code path used for tau = 20, 26, 31, D up to 63):
     for v = 1, 10 and 50 random words decided at tau = 16, the tables at tau = 20, 26, 31 have the
     same maximum, no new values, and every count equal to the tau = 16 count times the period ratio.
(V6) Direct simulation (cb_direct) at the reported j* of every word decided at tau >= 20 with
     j* <= 60000 (excess must equal B_v), and at the reported exceptional j of every open word with
     jx <= 60000 (excess must exceed 31).

usage: verify_junction.py CBDIRECT_8191.txt JP_TXT[,JP_TXT...] NWORDS OUT.json [BIN_DIR]
       BIN_DIR holds the compiled junction_profile and cb_direct; without it V5 and V6 are skipped.
"""
import subprocess
import json
import random
import sys


def rule(l, c, r):
    return l ^ (c | r)


def zw_step(row):
    """row[m-1] = cell -m (list), wall cell 0 = 0; returns the next row, one cell longer."""
    w = len(row)
    get = lambda m: row[m - 1] if 1 <= m <= w else 0
    return [rule(get(m + 1), get(m), get(m - 1)) for m in range(1, w + 2)]


def K_cells(row, cap=100000):
    k = 0
    while k <= cap:
        if row[0] == (row[1] if len(row) > 1 else 0):
            return k
        row = zw_step(zw_step(row))
        k += 1
    return None


def seed_cells(v, j):
    s = v + "01" * j               # leftmost first, cell -1 last
    return [int(ch) for ch in reversed(s)]


def main():
    cbfile, jpfiles, nwords, out = sys.argv[1], sys.argv[2].split(","), int(sys.argv[3]), sys.argv[4]
    D = 33
    res = {}
    # V1
    profiles = {}
    for j in (40, 77, 130):
        row = seed_cells("1", j)
        P = []
        for t in range(2 * j + 1):
            mF = 2 * j + 1 - t
            P.append(tuple(row[mF + d - 1] if mF + d - 1 < len(row) else 0 for d in range(D + 1)))
            row = zw_step(row)
        profiles[j] = P
    T = 2 * 40
    ok1 = all(profiles[a][t] == profiles[b][t] for a in (40, 77, 130) for b in (40, 77, 130) for t in range(T + 1))
    res["V1_autonomy"] = ok1
    print("V1 junction profile independent of j for t <= 80:", ok1, flush=True)
    # V2: recurrence P_(t+1)(d) = P_t(d) ^ (P_t(d-1) | P_t(d-2)), P_t(-1) = b(m_F-1), P_t(-2) = b(m_F-2)
    def pstep(P, t):
        mF = 1 - t  # parity only
        a1, a2 = (mF - 1) & 1, (mF - 2) & 1
        ext = [a2, a1] + list(P)
        return tuple(ext[d + 2] ^ (ext[d + 1] | ext[d]) for d in range(D + 1))
    P0 = tuple([1] + [0] * D)   # v = "1": depth 0 is the leftmost 1, deeper cells zero
    assert P0 == profiles[40][0], (P0, profiles[40][0])
    orbit = [P0]
    P, t = P0, 0
    while True:
        P = pstep(P, t)
        t += 1
        if P == P0 and t % 2 == 0:
            break
        orbit.append(P)
        if t > 1 << 20:
            break
    per = t
    ok_v1_orbit = all(orbit[tt] == profiles[130][tt] for tt in range(2 * 130 + 1))
    res["V2_period"] = per
    res["V2_orbit_matches_direct"] = ok_v1_orbit
    print(f"V2 profile orbit period {per}; matches direct simulation for t <= 260: {ok_v1_orbit}", flush=True)
    # V3
    direct = {}
    for line in open(cbfile):
        j, K, e = map(int, line.split())
        direct[j] = e
    table = {}
    for r in range(per // 2):
        j = r
        P = orbit[(2 * j) % per]
        row = list(P)                      # cells m = 1..D+1 at time 2j (m_F(2j) = 1, depth m-1)
        k = 0
        e = None
        while k <= 16:
            if row[0] == row[1]:
                e = k
                break
            row = zw_step(zw_step(row))[:D + 1]   # truncation only touches cells deeper than the light cone needs
            k += 1
        table[r] = e if e is not None else 17
    mism = [j for j in sorted(direct) if direct[j] != table[j % (per // 2)]]
    hist = {}
    for e in table.values():
        hist[e] = hist.get(e, 0) + 1
    res["V3_table_hist"] = {str(k): v for k, v in sorted(hist.items())}
    res["V3_mismatches_vs_direct_0_8191"] = len(mism)
    res["V3_max"] = max(table.values())
    print(f"V3 table over j mod {per//2}: hist {res['V3_table_hist']}; mismatches with direct on j <= {max(direct)}: {len(mism)} {mism[:5]}", flush=True)
    # V4
    rng = random.Random(5)
    lines = []
    for fn in jpfiles:
        for line in open(fn):
            f = line.split()
            if f[3] == "0" and fn == jpfiles[0]:
                lines.append((f[0], int(f[2]), int(f[4].split("=")[1])))
    rng.shuffle(lines)
    bad = []
    checked = 0
    for v, B, jstar in lines[:nwords]:
        if jstar > 1200:
            jstar_ok = None
        else:
            Kd = K_cells(seed_cells(v, jstar))
            jstar_ok = (Kd - jstar == B)
            if not jstar_ok:
                bad.append((v, "j*", jstar, Kd - jstar, B))
        for _ in range(20):
            j = rng.randrange(0, 100)
            e = K_cells(seed_cells(v, j)) - j
            if e > B:
                bad.append((v, j, e, B))
        checked += 1
    res["V4_words_checked"] = checked
    res["V4_jstar_direct_checks"] = sum(1 for v, B, js in lines[:nwords] if js <= 1200)
    res["V4_failures"] = bad
    print(f"V4 {checked} words: claimed maxima attained at j* (when j* <= 1200) and never exceeded on 20 random j < 100 each; failures {bad[:5]}", flush=True)
    ok56 = True
    if len(sys.argv) > 5:
        B = sys.argv[5]
        parse = lambda line: (lambda f: (f[0], int(f[1]), int(f[2]), int(f[3]),
                                         int(f[4].split("=")[1]), int(f[5].split("=")[1]),
                                         {int(k): int(c) for k, c in (x.split(":") for x in f[6:])}))(line.split())
        dec16 = [parse(l) for l in open(jpfiles[0]) if parse(l)[3] == 0]
        sample = ["1", "10"] + [w[0] for w in rng.sample(dec16, 50)]
        base = {w[0]: w for w in dec16}
        v5bad = []
        for tau in (20, 26, 31):
            outp = subprocess.run([f"{B}/junction_profile", str(tau), "4", "-l"] + sample,
                                  capture_output=True, text=True, check=True).stdout
            for line in outp.splitlines():
                v, per, mx, nexc, js, jx, h = parse(line)
                v16 = base[v]
                ratio = per // v16[1]
                if mx != v16[2] or nexc != 0 or per % v16[1] or h != {e: c * ratio for e, c in v16[6].items()}:
                    v5bad.append((tau, v))
        res["V5_words"] = len(sample)
        res["V5_failures"] = v5bad
        print(f"V5 tau = 20, 26, 31 tables consistent with tau = 16 on {len(sample)} words: failures {v5bad}", flush=True)
        v6 = {"decided_checked": 0, "decided_skipped": 0, "open_checked": 0, "open_skipped": 0, "failures": []}
        for fn in jpfiles[1:]:
            tau = int(fn.rsplit("J", 1)[1].split(".")[0])
            for line in open(fn):
                v, per, mx, nexc, js, jx, h = parse(line)
                if nexc == 0:
                    if js > 60000:
                        v6["decided_skipped"] += 1
                        continue
                    o = subprocess.run([f"{B}/cb_direct", v, "list", str(js)], capture_output=True, text=True, check=True).stdout.split()
                    v6["decided_checked"] += 1
                    if int(o[2]) != mx:
                        v6["failures"].append((v, js, int(o[2]), mx))
                elif tau == 31:
                    if jx > 60000 or jx < 0:
                        v6["open_skipped"] += 1
                        continue
                    o = subprocess.run([f"{B}/cb_direct", v, "list", str(jx)], capture_output=True, text=True, check=True).stdout.split()
                    v6["open_checked"] += 1
                    if not int(o[2]) > 31:
                        v6["failures"].append((v, jx, int(o[2]), "> 31"))
        res["V6"] = v6
        print(f"V6 direct checks: {v6}", flush=True)
        ok56 = not v5bad and not v6["failures"]
    res["verdict"] = "PASS" if (ok1 and ok_v1_orbit and not mism and res["V3_max"] <= 16 and not bad and ok56) else "FAIL"
    print("VERDICT", res["verdict"])
    json.dump(res, open(out, "w"), indent=1)


if __name__ == "__main__":
    main()
