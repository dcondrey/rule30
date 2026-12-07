import json, sys, collections
R = [json.loads(l) for l in open(sys.argv[1])]
by = collections.defaultdict(dict)
for r in R: by[(r["word"], r["phase"])][r["W"]] = r
cnt_hist = collections.Counter(); capped = 0
print("N*(W) = number of extremal rows; T*; distinct cores")
shown = 0
for (w, f), d in sorted(by.items()):
    Ws = sorted(d)
    ns = [d[W]["n"] for W in Ws]
    cores = {W: {x.strip("0") for x in d[W]["rows"]} for W in Ws if not d[W]["capped"]}
    allc = set().union(*cores.values())
    # persistence: core at W also a core at W+1?
    pers = sum(1 for W in cores if W + 1 in cores and cores[W] <= cores[W + 1])
    cap = any(d[W]["capped"] for W in Ws)
    capped += cap
    if (w, f) in (("01", 0), ("001", 0), ("001", 1), ("001", 2), ("0111", 0), ("0001", 0), ("0011", 0)) or shown < 0:
        print(w, f, "N*:", ns[-12:], "T*-W:", [d[W]["T"] - W for W in Ws][-8:], "distinct cores overall", len(allc))
big = [(max(d[W]["n"] for W in d), k) for k, d in by.items()]
print("max N* over all cases:", max(big), "; cases with a capped W:", capped, "of", len(by))
# growth of N* at W = 16 vs W = 8 over cases
g = [(by[k][16]["n"], by[k][8]["n"], k) for k in by if 16 in by[k] and 8 in by[k]]
print("N*(16) distribution:", collections.Counter(min(a, 10) for a, b, k in g))
print("ratio N*(16)/N*(8) max:", max((a / b, k) for a, b, k in g if b))
