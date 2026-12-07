from __future__ import annotations

import json
from math import lcm
from pathlib import Path

from core import failure, raw_successors, singleton_history, singleton_right, twist

HERE = Path(__file__).resolve().parent


def cascade(seed, depth):
    width = seed.bit_length()
    words = [[1]]
    for k in range(1, depth + 1):
        previous = words[k - 1]
        older = words[k - 2] if k >= 2 else [0]
        period = lcm(len(previous), len(older))
        drive = [previous[t % len(previous)] | older[t % len(older)] for t in range(period)]
        initial = (seed >> (width - k - 1)) & 1
        value, word = initial, []
        for t in range(2 * period):
            word.append(value)
            value ^= drive[t % period]
        assert value == initial
        while len(word) > 1 and word[:len(word) // 2] == word[len(word) // 2:]:
            word = word[:len(word) // 2]
        words.append(word)
    return words


def paired_state(words, j, height, q, t):
    h = 2 * q
    value = lambda k, s: words[k][s % len(words[k])]

    def lap(clock):
        rho = value(j, clock)
        mu = sum(value(j + k, clock + rho * h) << (k - 1) for k in range(1, height + 1))
        nu = sum(value(j + k, clock + (1 - rho) * h) << (k - 1) for k in range(1, height + 1))
        return mu, nu

    y, z = value(j - 1, t), value(j - 2, t)
    delta = y ^ value(j - 1, t + 1)
    old_delta = value(j - 1, t - 1) ^ y
    flag = old_delta & (1 - value(j - 2, t - 1))
    letter = "." if not delta else "T1" if z else "T0"
    return (*lap(t), *lap(t + q), (y << 1) | flag), letter


def main():
    history = singleton_history(64)
    certificates, samples, escape_edges = [], 0, []
    for onset in range(1, 65):
        seed = singleton_right(history[onset], onset)
        depth = min(24, seed.bit_length() - 1)
        if depth < 8:
            continue
        words = cascade(seed, depth)
        for j in range(2, depth - 4):
            P = len(words[j])
            if P < 8 or len(words[j - 1]) != P // 2 or len(words[j - 2]) >= P // 2:
                continue
            if any(len(words[k]) != P for k in range(j, j + 6)):
                continue
            q = P // 4
            states, letters = [], []
            for t in range(q + 1):
                s, ell = paired_state(words, j, 5, q, t)
                states.append(s)
                letters.append(ell)
            assert states[-1] == twist(states[0])
            for t in range(q):
                assert dict(raw_successors(states[t], 5))[letters[t]] == states[t + 1]
                samples += 1
                s, target = states[t:t + 2]
                allowed = lambda x: failure(x[0], x[1], 5) and failure(x[2], x[3], 5)
                escaped = lambda x: not (failure(x[0] & 15, x[1] & 15, 4)
                                        and failure(x[2] & 15, x[3] & 15, 4))
                if allowed(s) and allowed(target) and escaped(s) and escaped(target) and target[4] == (s[4] ^ 2):
                    escape_edges.append({"onset": onset, "run_start": j, "period": P,
                                         "clock": t, "source": s, "target": target,
                                         "twisted_source": twist(s), "letter": letters[t]})
            certificates.append({"onset": onset, "seed": str(seed), "depth": depth,
                                 "run_start": j, "period": P,
                                 "prehistory": [str(row) for row in history[:onset + 1]],
                                 "diagonals": ["".join(map(str, w)) for w in words[:j + 6]],
                                 "states": states, "letters": letters[:q]})
    out = {"schema": "rule30.period4.actual-cascade.v1", "source_onsets": [1, 64],
           "certificates": certificates, "transition_samples": samples,
           "actual_escape_edges": escape_edges,
           "scope": "Full singleton prehistory retained; diagonals inside its actual right strip. Only pointwise failure-ok cuts, never a closed actual failing walk."}
    (HERE / "actual_cascade.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({"certified_runs": len(certificates), "actual_transitions": samples,
                      "actual_escape_edges": len(escape_edges)}))


if __name__ == "__main__":
    main()
