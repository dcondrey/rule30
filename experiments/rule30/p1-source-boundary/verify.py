"""Independent verifier for experiments/rule30/p1-source-boundary.

Checks, with implementations that share no code with the producing scripts:
  V1  every minimal forbidden word recorded in trace_exclusions.json is UNSAT
      at every phase in a CNF light-cone model (pysat), and both maximal proper
      factors are SAT at some phase; the sample-word exclusions in
      sample_extension.json likewise (all words for Rule 30 and 210, with a
      per-file cap on the number of SAT calls, sampled deterministically);
  V2  Rule 90: every word of length N is realizable (SAT) for a deterministic
      sample of words and phases;
  V3  the one-step block lemma: a maximal run of >= 2 ones at [a, b] at time t
      has a successor overlapping it at time t+1 iff x_t(a-2) = 0, and no new
      block created to its right overlaps it (exhaustive over local windows);
  V4  the random-reference lifetime histogram against the geometric law 2^-k
      (chi-square statistic reported; the SCOPE tail criterion evaluated on both
      histograms);
  V5  the driven-source identity re-derived on an actual simulated diagram
      (left half-plane built by forcing the centre through x(t,-1));
  V6  a corrupted copy of trace_exclusions.json (one realizable word inserted
      as forbidden) must FAIL V1.
Writes verification.json with status, sha256 of RESULTS.md and artifacts.
"""
from __future__ import annotations

import hashlib
import json
import random
import sys
import time
from itertools import product
from pathlib import Path

import numpy as np
from pysat.solvers import Cadical153

HERE = Path(__file__).resolve().parent


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


# ---------------------------------------------------------------- V1/V2: SAT cone
class Cone:
    def __init__(self, word: str, phase: int, N: int, rule: int):
        self.n = 0
        self.clauses: list[list[int]] = []
        self.var = {}
        p = len(word)
        for i in range(1, N + 1):
            self.var[(0, i)] = self.new()
        for t in range(N - 1):
            c = int(word[(phase + t) % p])
            for i in range(1, N - t):
                a = self.const(c) if i == 1 else self.var[(t, i - 1)]
                b = self.var[(t, i)]
                r = self.var[(t, i + 1)]
                y = self.new()
                self.var[(t + 1, i)] = y
                if rule == 30:
                    o = self.new()
                    self.or_gate(o, b, r)
                    self.xor_gate(y, a, o)
                elif rule == 210:
                    o = self.new()
                    self.and_gate(o, -b, r)
                    self.xor_gate(y, a, o)
                elif rule == 90:
                    self.xor_gate(y, a, r)
                else:
                    raise ValueError(rule)
        self.col1 = [self.var[(t, 1)] for t in range(N)]

    def new(self) -> int:
        self.n += 1
        return self.n

    def const(self, c: int) -> int:
        v = self.new()
        self.clauses.append([v] if c else [-v])
        return v

    def or_gate(self, o, b, r):
        self.clauses += [[-o, b, r], [o, -b], [o, -r]]

    def and_gate(self, o, b, r):
        self.clauses += [[o, -b, -r], [-o, b], [-o, r]]

    def xor_gate(self, y, a, o):
        self.clauses += [[-y, a, o], [-y, -a, -o], [y, -a, o], [y, a, -o]]

    def realizable(self, u: str, times: list[int] | None = None) -> bool:
        times = times if times is not None else list(range(len(u)))
        assum = [self.col1[t] if ch == "1" else -self.col1[t] for t, ch in zip(times, u)]
        with Cadical153(bootstrap_with=self.clauses) as s:
            return s.solve(assumptions=assum)


def check_exclusions(path: Path, cap: int, rng: random.Random, sample_mode: bool) -> dict:
    data = json.loads(path.read_text())
    n_unsat_ok = n_unsat_bad = n_factor_ok = n_factor_bad = 0
    n_r90_ok = n_r90_bad = 0
    items = []
    for r in data["results"]:
        if sample_mode:
            if "sample" not in r:
                continue
            for u in r["sample"]["minimal_forbidden"]:
                items.append((r, u, True))
        else:
            for u in r["minimal_forbidden"]:
                items.append((r, u, False))
    rng.shuffle(items)
    items = items[:cap]
    cones: dict[tuple, Cone] = {}

    def cone(word, phase, N, rule):
        k = (word, phase, N, rule)
        if k not in cones:
            cones[k] = Cone(word, phase, N, rule)
        return cones[k]

    for r, u, is_sample in items:
        word, N, rule, p = r["word"], r["N"], r["rule"], r["period"]
        if is_sample:
            zero_phases = [j for j in range(p) if word[j] == "0"]
            def times_for(j, L):
                ts = [t for t in range(N) if word[(j + t) % p] == "0"]
                return ts[:L]
            realizable_any = lambda v: any(
                cone(word, j, N, rule).realizable(v, times_for(j, len(v))) for j in zero_phases)
        else:
            realizable_any = lambda v: any(cone(word, j, N, rule).realizable(v) for j in range(p))
        if realizable_any(u):
            n_unsat_bad += 1
        else:
            n_unsat_ok += 1
        if len(u) > 1:
            if realizable_any(u[:-1]) and realizable_any(u[1:]):
                n_factor_ok += 1
            else:
                n_factor_bad += 1
    if not sample_mode:
        for r in data["results"]:
            if r["rule"] != 90:
                continue
            if r["minimal_forbidden"]:
                n_r90_bad += 1
            N, p = r["N"], r["period"]
            for _ in range(3):
                u = "".join(rng.choice("01") for _ in range(N))
                j = rng.randrange(p)
                if cone(r["word"], j, N, 90).realizable(u):
                    n_r90_ok += 1
                else:
                    n_r90_bad += 1
    return {"file": path.name, "sat_calls_items": len(items), "unsat_ok": n_unsat_ok,
            "unsat_bad": n_unsat_bad, "factor_ok": n_factor_ok, "factor_bad": n_factor_bad,
            "rule90_ok": n_r90_ok, "rule90_bad": n_r90_bad,
            "pass": n_unsat_bad == 0 and n_factor_bad == 0 and n_r90_bad == 0}


# ---------------------------------------------------------------- V3: block lemma
def rule30_row(x: list[int]) -> list[int]:
    n = len(x)
    return [(x[i - 1] if i > 0 else 0) ^ (x[i] | (x[i + 1] if i + 1 < n else 0)) for i in range(n)]


def block_lemma() -> dict:
    """Window: 4 free cells, then 0, then 1^L (L = 2..4), then 0, then 3 free cells."""
    bad = 0
    total = 0
    for L in (2, 3, 4):
        for left in product((0, 1), repeat=4):
            for right in product((0, 1), repeat=3):
                x = list(left) + [0] + [1] * L + [0] + list(right)
                a = 5
                b = a + L - 1
                y = rule30_row(x)
                # successor blocks overlapping [a,b]
                runs = []
                i = 0
                while i < len(y):
                    if y[i]:
                        j = i
                        while j + 1 < len(y) and y[j + 1]:
                            j += 1
                        if j > i:
                            runs.append((i, j))
                        i = j + 1
                    else:
                        i += 1
                overl = [(s, e) for s, e in runs if s <= b and e >= a]
                survive = x[a - 2] == 0
                total += 1
                if survive != (len(overl) == 1):
                    bad += 1
                elif survive and overl[0][1] != a:
                    bad += 1
    return {"windows": total, "violations": bad, "pass": bad == 0}


# ---------------------------------------------------------------- V4: lifetimes
def tail_criterion(hist: dict[str, int]) -> dict:
    ks = sorted(int(k) for k in hist)
    h = np.zeros(max(ks) + 2, dtype=np.int64)
    for k in ks:
        h[k] = hist[str(k)]
    total = h.sum()
    surv = total - np.cumsum(h)  # surv[k] = # life > k
    ratios = []
    for k in range(1, len(surv) - 1):
        if surv[k] >= 100 and surv[k - 1] >= 100:
            ratios.append((k, surv[k + 1] / surv[k]))
    stable = False
    window = None
    for i in range(len(ratios) - 7):
        vals = [v for _, v in ratios[i:i + 8]]
        if max(vals) - min(vals) < 0.05:
            stable = True
            window = (ratios[i][0], ratios[i + 7][0], float(np.mean(vals)))
            break
    # chi-square against 2^-k on classes with expected >= 5
    expected = total * np.array([2.0 ** -k for k in range(len(h))])
    sel = expected >= 5
    sel[0] = False  # lifetime 0 does not exist
    chi = float((((h[sel] - expected[sel]) ** 2) / expected[sel]).sum())
    return {"total": int(total), "ratios": [(k, float(v)) for k, v in ratios],
            "exponential_tail_by_scope_criterion": stable, "stable_window": window,
            "chi_square_vs_2^-k": chi, "chi_square_dof": int(sel.sum()) - 1,
            "mean": float((np.arange(len(h)) * h).sum() / total)}


# ---------------------------------------------------------------- V5: driven source
def driven_identity(rng: random.Random) -> dict:
    """Simulate a full diagram: the left half-plane is any row; at each step the
    cell x(t,-1) is overwritten so that the centre follows the word; the source
    at -1 is read from the diagram and compared with c_(t+1) XOR rho_t on Z(c)."""
    bad = 0
    checks = 0
    for p in range(1, 7):
        for w in product("01", repeat=p):
            c = [int(ch) for ch in w]
            for _ in range(20):
                W = 64
                x = [rng.randrange(2) for _ in range(2 * W + 1)]
                x[W] = c[0]
                T = 30
                for t in range(T):
                    x[W - 1] = c[(t + 1) % p] ^ (x[W] | x[W + 1])
                    s = x[W - 1] & (1 - x[W])
                    rho = x[W + 1]
                    checks += 1
                    if x[W] == 0:
                        bad += s != (c[(t + 1) % p] ^ rho)
                    else:
                        bad += s != 0
                    x = rule30_row(x)
                    assert x[W] == c[(t + 1) % p]
    return {"checks": checks, "violations": bad, "pass": bad == 0}


def main() -> None:
    t0 = time.time()
    rng = random.Random(20260929)
    out: dict = {"date": "2026-09-29", "checks": {}}
    te = HERE / "trace_exclusions.json"
    se = HERE / "sample_extension.json"
    out["checks"]["V1_trace"] = check_exclusions(te, cap=600, rng=rng, sample_mode=False)
    out["checks"]["V1_sample_main"] = check_exclusions(te, cap=300, rng=rng, sample_mode=True)
    if se.exists():
        out["checks"]["V1_sample_extension"] = check_exclusions(se, cap=800, rng=rng, sample_mode=True)
    out["checks"]["V3_block_lemma"] = block_lemma()
    sb = HERE / "source_boundary.json"
    if sb.exists():
        d = json.loads(sb.read_text())
        out["checks"]["V4_orbit_tail"] = tail_criterion(d["orbit"]["blocks"]["histogram"])
        out["checks"]["V4_random_tail"] = tail_criterion(d["random"]["blocks"]["histogram"])
    out["checks"]["V5_driven_identity"] = driven_identity(rng)
    # V6 corrupted control: insert a realizable word as forbidden
    data = json.loads(te.read_text())
    r0 = next(r for r in data["results"] if r["rule"] == 30 and r["word"] == "01")
    r0["minimal_forbidden"] = ["01"] + r0["minimal_forbidden"]  # 01 is realizable
    data["results"] = [r0]
    tmp = HERE / "_corrupted_trace_exclusions.json"
    tmp.write_text(json.dumps(data))
    corrupted = check_exclusions(tmp, cap=100000, rng=random.Random(1), sample_mode=False)
    tmp.unlink()
    out["checks"]["V6_corrupted_control"] = {"result": corrupted,
                                             "pass": corrupted["pass"] is False}
    passes = [v["pass"] for k, v in out["checks"].items() if "pass" in v]
    out["status"] = "pass" if all(passes) else "fail"
    out["artifacts"] = {p.name: sha256(p) for p in sorted(HERE.iterdir())
                        if p.suffix in (".json", ".md", ".py", ".log") and p.name != "verification.json"}
    out["wall_seconds"] = time.time() - t0
    (HERE / "verification.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v.get("pass") for k, v in out["checks"].items()}, indent=1))
    print("status", out["status"], f"{out['wall_seconds']:.0f}s")
    sys.exit(0 if out["status"] == "pass" else 1)


if __name__ == "__main__":
    main()
