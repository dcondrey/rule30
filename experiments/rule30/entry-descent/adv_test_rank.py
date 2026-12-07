"""Test a candidate rank R for the bad-event budget: R(G y) + (y & 1) <= R(y) and R(y) >= 0.

Usage: python adv_test_rank.py MODULE_PATH[:NAME] [W] [--after K]
MODULE_PATH is a .py file defining NAME (default R): int -> int. Every seed y < 2^W is walked in
order of (width, value) along its trajectory y, G y, G^2 y, ... until certified entry (and K more
blocks with --after, default 0); every state on the way is checked. Returns the first failure in
that order (smallest seed width, then seed value, then block k) with the offending state.
A pass is a finite check, not a proof.
"""
import importlib.util
import json
import sys

from adv_lib import G, certified


def load(spec):
    path, _, name = spec.partition(":")
    mod_spec = importlib.util.spec_from_file_location("rank_mod", path)
    mod = importlib.util.module_from_spec(mod_spec)
    mod_spec.loader.exec_module(mod)
    return getattr(mod, name or "R")


def test(R, W, after=0, cap=4000):
    checked = 0
    for y0 in range(1 << W):
        y, extra, ry = y0, None, R(y0)
        for k in range(cap):
            if extra is None and certified(y):
                extra = after
            if extra is not None:
                if extra == 0:
                    break
                extra -= 1
            gy = G(y)
            rg = R(gy)
            checked += 1
            if ry < 0 or rg < 0 or rg + (y & 1) > ry:
                return dict(ok=False, seed=y0, seed_width=y0.bit_length(), k=k, state=y,
                            state_width=y.bit_length(), b=y & 1, R_state=ry, R_next=rg,
                            reason="negative" if min(ry, rg) < 0 else "R(Gy)+b > R(y)",
                            transitions_checked=checked)
            y, ry = gy, rg
        else:
            raise RuntimeError("seed %d not certified within cap" % y0)
    return dict(ok=True, W=W, after=after, transitions_checked=checked)


def main():
    args = sys.argv[1:]
    after = 0
    if "--after" in args:
        i = args.index("--after")
        after = int(args[i + 1])
        del args[i:i + 2]
    R = load(args[0])
    W = int(args[1]) if len(args) > 1 else 16
    print(json.dumps(test(R, W, after)))


if __name__ == "__main__":
    main()
