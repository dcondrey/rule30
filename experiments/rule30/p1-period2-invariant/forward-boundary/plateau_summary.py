"""Structural summary of the plateau words recorded by forward_survivor_plateau.py (data, not a claim).

For w = 30..40: each plateau word (alive at one of the last three nonempty free levels), its
width, its rho word in the {1,2} coding for k = 0..M(w) (1 = rho_k = 1 = l_(2k) = 0,
2 = l_(2k) = 1, l_t = s(t,-1)), whether that rho word is hard-core (no factor 11), the longest
common suffix among the plateau words of the same w, and whether any plateau word of width w
shares its rightmost SUFFIX cells with a plateau word of a smaller recorded width.
"""
import json
import os
import numpy as np
from forward_survivor_plateau import simulate

HERE = os.path.dirname(os.path.abspath(__file__))
IN_JSON = os.path.join(HERE, "plateau_words_w30-40.json")
OUT_LOG = os.path.join(HERE, "plateau_summary_w30-40.log")
SUFFIX = 12
W_FROM, W_TO = 30, 40
INJ_L_MAX = 30


def rho_word(word, M):
    seed = np.array([[int(c) for c in word]], dtype=np.uint8)
    out = []
    row = seed
    for k in range(M + 1):
        if k > 0:
            row = simulate(row, 2 * k - 2, 2 * k)
        out.append("1" if row[0, -1] == 0 else "2")
    return "".join(out)


def survived(word, M):
    seed = np.array([[int(c) for c in word]], dtype=np.uint8)
    row = seed
    n = 0
    for k in range(M + 2):
        if k > 0:
            row = simulate(row, 2 * k - 2, 2 * k)
        if row[0, -2] != row[0, -1]:
            n = k
        else:
            break
    return n


def common_suffix(words):
    if not words:
        return ""
    s = words[0]
    for x in words[1:]:
        i = 0
        while i < min(len(s), len(x)) and s[-1 - i] == x[-1 - i]:
            i += 1
        s = s[len(s) - i:] if i else ""
    return s


def main():
    with open(IN_JSON) as f:
        data = json.load(f)
    widths = data["widths"]
    out = open(OUT_LOG, "w")

    def log(s=""):
        print(s, flush=True)
        out.write(s + "\n")

    log(f"# plateau summary from {os.path.basename(IN_JSON)}; suffix length {SUFFIX}; rho coding 1 = l_(2k)=0, 2 = l_(2k)=1")
    log("")
    log("# argmax words of table 1, their rho word for k = 0..M(w), hard-core flag, and the table-2 gap (w = 12..40)")
    hcd = data.get("hardcore", {})
    for w in sorted(int(x) for x in widths):
        e = widths[str(w)]
        rw = rho_word(e["argmax"], e["M"])
        gap = hcd[str(w)]["free_hc"] - e["free"] if str(w) in hcd else None
        log(f"  w={w:2d} M={e['M']:2d} free={e['free']:2d} free_hc-free={gap!s:>5} argmax={e['argmax']} rho={rw} hardcore={'yes' if '11' not in rw else 'no'}")
    log("")
    log("# post-hoc check (not pre-registered): on the (L1)-only level L the map seed -> (rho_0..rho_(L/2-1)) is injective, L = 2..%d" % INJ_L_MAX)
    from forward_survivor_plateau import extend, filter_level
    level = np.array([[0, 1], [1, 0]], dtype=np.uint8)
    L = 2
    while L <= INJ_L_MAX:
        if L >= 4:
            level = filter_level(extend(level), L // 2 - 1, hardcore=False)
        n = L // 2
        row = level
        rho = np.zeros((len(level), n), dtype=np.uint8)
        for k in range(n):
            if k > 0:
                row = simulate(row, 2 * k - 2, 2 * k)
            rho[:, k] = 1 - row[:, -1]
        distinct = len({r.tobytes() for r in rho})
        hc_count = int(sum("11" not in "".join(map(str, r)) for r in rho))
        log(f"  L={L:2d} seeds={len(level):6d} distinct rho prefixes={distinct:6d} injective={'yes' if distinct == len(level) else 'NO'} hard-core prefixes={hc_count}")
        L += 2
    plateau_by_w = {}
    for w in sorted(int(x) for x in widths):
        entry = widths[str(w)]
        words = {}
        for lev in entry["levels"]:
            for word in lev["words"]:
                words[word] = max(words.get(word, -1), lev["extra"])
        plateau_by_w[w] = words

    for w in range(W_FROM, W_TO + 1):
        if w not in plateau_by_w:
            continue
        entry = widths[str(w)]
        M, k = entry["M"], entry["k"]
        words = plateau_by_w[w]
        levels = [(lev["extra"], lev["count"]) for lev in entry["levels"]]
        log("")
        log(f"w={w} k={k} M(w)={M} free={entry['free']} last three nonempty free levels (extra, count) = {levels}; {len(words)} plateau words")
        n_hc = 0
        rhos = []
        for word in sorted(words, key=lambda x: (-words[x], x)):
            rw = rho_word(word, M)
            rhos.append(rw)
            hc = "11" not in rw
            n_hc += hc
            surv = survived(word, M)
            assert surv == k + words[word], (w, word, surv, k, words[word])
            log(f"  {word} width={len(word)} survives_even_steps={surv} rho[0..{M}]={rw} hardcore={'yes' if hc else 'no'}")
        cs = common_suffix(list(words))
        cp = common_suffix([x[::-1] for x in words])[::-1]
        rcs = common_suffix(rhos)
        rcp = common_suffix([x[::-1] for x in rhos])[::-1]
        log(f"  longest common suffix of the {len(words)} plateau words: '{cs}' (length {len(cs)}); hard-core rho words: {n_hc}/{len(words)}")
        log(f"  longest common prefix of the plateau words: '{cp}' (length {len(cp)} of {w})")
        log(f"  rho words: longest common prefix '{rcp}' (length {len(rcp)}), longest common suffix '{rcs}' (length {len(rcs)} of {M + 1}, i.e. rho_{M + 1 - len(rcs)}..rho_{M} shared)")
        smaller = {}
        for w2 in sorted(plateau_by_w):
            if w2 >= w:
                continue
            for word2 in plateau_by_w[w2]:
                if len(word2) >= SUFFIX:
                    smaller.setdefault(word2[-SUFFIX:], set()).add(w2)
        n_match = 0
        for word in sorted(words):
            ws = sorted(smaller.get(word[-SUFFIX:], ()))
            if ws:
                n_match += 1
                log(f"    {word} rightmost {SUFFIX} = {word[-SUFFIX:]} also ends a plateau word of widths {ws}")
        log(f"  right-suffix-extensions: {n_match}/{len(words)} plateau words share their rightmost {SUFFIX} cells with a plateau word of a smaller recorded width "
            f"({len({x[-SUFFIX:] for x in words})} distinct {SUFFIX}-suffixes among the {len(words)})")
    out.close()


if __name__ == "__main__":
    main()
