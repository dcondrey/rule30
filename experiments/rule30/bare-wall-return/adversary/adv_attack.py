"""Run test_rank on every candidate in a module with a CANDIDATES = {name: order} dict (or a
candidates() list of (name, order)). Saves each counterexample as cex_<tag>_<name>.json.
Usage: adv_attack.py MODULE_PATH TAG W [--chains]"""
import json
import sys
import time

from adv_returns import load, test_rank


def main():
    mp, tag, W = sys.argv[1], sys.argv[2], int(sys.argv[3])
    chains = "--chains" in sys.argv
    import importlib.util
    spec = importlib.util.spec_from_file_location("cands", mp)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    cands = mod.CANDIDATES.items() if hasattr(mod, "CANDIDATES") else mod.candidates()
    summary = {}
    for name, order in cands:
        t0 = time.time()
        r = test_rank(getattr(mod, name), W, order, chains=chains, rank_name=name)
        r["seconds"] = round(time.time() - t0, 2)
        summary[name] = {k: r[k] for k in ("verdict", "h", "h_next", "gap", "rank_h", "rank_h_next", "seconds",
                                           "direct_returns_checked", "chain_returns_checked") if k in r}
        if r["verdict"].startswith("refuted"):
            r["replay"] = "from adv_returns import first_return; first_return(%d) == (%d, %d)" % (r["h"], r["h_next"], r["gap"])
            open("cex_%s_%s.json" % (tag, name), "w").write(json.dumps(r, default=str) + "\n")
        print(name, json.dumps(summary[name], default=str), flush=True)
    open("attack_%s_W%d.json" % (tag, W), "w").write(json.dumps(summary, indent=1, default=str) + "\n")


if __name__ == "__main__":
    main()
