"""Replay the index-15 lifetime-46 record pair of cap18-mass-census-23.json on its explicit word.

The census reports lifetime 46 at the least pair (81664, 16385540) from the vectorised sweep in
cap18_lifetime_census.py. This replays that pair through the frozen panel/cert33.py direct_step on
the explicit 32,934,417-symbol endpoint, the check that confirmed the lifetime-36 record, and
replays (31051, 1202824) as a positive control. Pure Python, about two minutes.
"""
import hashlib
import json
import time
from pathlib import Path

import cap18_lifetime_census as census

HERE = Path(__file__).resolve().parent
PAIRS = [((31051, 1202824), 36, "control: lifetime-36 record, replayed in cap18-mass-census-20"),
         ((81664, 16385540), 46, "cap18-mass-census-23 record pair")]


def main():
    fam = census.family(15)
    out = []
    for (a, b), want, role in PAIRS:
        word = census.endpoint(fam, a, b)
        t = time.time()
        got, tape, censored = census.replay(word)
        out.append(dict(a=a, b=b, role=role, word_length=len(word), expected=want, ell=got,
                        censored=censored, further_tape=tape, seconds=round(time.time()-t, 1)))
        print(a, b, 'expected', want, 'got', got, 'censored', censored, flush=True)
        assert not censored and got == want, (a, b, got, want)
    report = dict(schema='rule30.cap18-lifetime-replay.v1', family_index=15, step_cap=census.STEP_CAP,
                  pairs=out,
                  source_sha256={p: hashlib.sha256((HERE/p).read_bytes()).hexdigest()
                                 for p in ('panel/cert33.py', 'cap18_lifetime_census.py', 'capacity18-joint-15.json',
                                           'replay_cap18_lifetime46.py')})
    (HERE/'cap18-lifetime46-replay.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    main()
