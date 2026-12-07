"""Settling verdicts and last-slip times for long single-seed runs (files written by longrun).

Usage: uv run --offline --no-project python analyze_long.py OUT.json FILE [FILE ...]
For each sample string s of length n: the pre-registered detector (least q <= n/10 with preperiod <= 0.2 n and
tail >= 10 q), and the last index k with s[k] != s[k + 14] (the lag of the 001 attractor, 7 blocks of two
samples), which is the settling index when the seed settles onto a period dividing 14.
"""
import sys, json, re


def detect(s, qmax):
    n = len(s)
    for q in range(1, qmax + 1):
        i = n - q - 1
        while i >= 0 and s[i] == s[i + q]:
            i -= 1
        pre = i + 1
        if pre * 5 <= n and n - pre >= 10 * q:
            return pre, q
    return None


out = []
for fn in sys.argv[2:]:
    s = open(fn).read().strip()
    m = re.search(r"(\d+)_s?(?:eed)?(\d+)_T(\d+)", fn)
    n = len(s)
    last = max((k for k in range(n - 14) if s[k] != s[k + 14]), default=-1)
    d = detect(s, min(4000, n // 10))
    out.append(dict(file=fn, samples=n, last_slip_lag14=last, verdict=d, ones=s.count("1")))
json.dump(out, open(sys.argv[1], "w"), indent=1)
res = [o for o in out]
settled = [o for o in res if o["verdict"]]
print(f"{len(res)} runs, {len(settled)} with a detected period; periods {sorted(set(o['verdict'][1] for o in settled))}")
for o in res:
    if not o["verdict"]:
        print("no period:", o["file"], o["samples"], "last lag-14 slip", o["last_slip_lag14"])
