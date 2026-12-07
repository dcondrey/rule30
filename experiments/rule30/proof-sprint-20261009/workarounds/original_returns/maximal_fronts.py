from __future__ import annotations

import json
import argparse
from pathlib import Path

from transport import BACKGROUNDS

HERE = Path(__file__).resolve().parent


def clock(background, position, period):
    row = list(BACKGROUNDS[background])
    bits = 0
    for t in range(period):
        bits |= row[(position + t) % 7] << t
        row = [row[(i - 1) % 7] ^ (row[i] | row[(i + 1) % 7]) for i in range(7)]
    return bits


def successors(pair, period):
    previous, current = pair
    forcing = previous | current
    if forcing.bit_count() & 1:
        return ()
    prefix = forcing
    shift = 1
    while shift < period:
        prefix ^= prefix << shift
        shift *= 2
    mask = (1 << period) - 1
    value = (prefix << 1) & mask
    return ((current, value), (current, value ^ mask))


def search(right, left, period):
    initial = (clock(right, 1, period), clock(right, 0, period), 0)
    target = (clock(left, 1, period), clock(left, 0, period), 0)
    parents = {initial: None}
    queue, head, found = [initial], 0, None
    while head < len(queue) and len(queue) < 500000:
        current = queue[head]
        head += 1
        for pair in successors(current[:2], period):
            nxt = (*pair, (current[2] + 1) % 7)
            if nxt not in parents:
                parents[nxt] = current
                queue.append(nxt)
            if nxt == target:
                found = nxt
                break
        if found:
            break
    path = []
    if found:
        cursor = found
        while cursor is not None:
            path.append(list(cursor))
            cursor = parents[cursor]
        path.reverse()
    result = {"right": right, "left": left, "period": period, "displacement": period,
              "states": len(queue), "processed": head, "closed": head == len(queue),
              "found": bool(found), "path": path}
    if not found and result["closed"]:
        result["reachable_states"] = [list(state) for state in sorted(parents)]
    print(json.dumps({k: v for k, v in result.items() if k not in ("path", "reachable_states")}), flush=True)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--lift", action="store_true")
    args = parser.parse_args()
    searches = []
    for period in ((56, 112, 224) if args.lift else (28,)):
        searches.extend([search("B", "A", period), search("A", "B", period)])
        if any(not r["closed"] and not r["found"] for r in searches[-2:]):
            break
    result = {"schema": "rule30.period4.maximal-fronts.v1", "searches": searches,
              "scope": "Listed clocks only; exact periodic diagonal paths, retaining depth modulo seven. No statement about arbitrary clocks or Aux_0011."}
    output = "lifted_fronts.json" if args.lift else "maximal_fronts.json"
    (HERE / output).write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
