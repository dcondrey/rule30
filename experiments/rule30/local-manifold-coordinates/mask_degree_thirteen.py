"""Registered exact cubic-span calculation at depth thirteen only."""
from itertools import combinations
from pathlib import Path
import hashlib
import json
import time
import mask_cubic_span as exact

BASE = Path(__file__).resolve().parent
K = 13
exact.K = K
exact.LIMIT = (1 << K) - 1
exact.TERMS = [sum(1 << i for i in indices) for degree in range(4)
               for indices in combinations(range(K), degree)]
assert len(exact.TERMS) == 378


def run():
    started = time.monotonic()
    features = [sum(1 << j for j, term in enumerate(exact.TERMS)
                    if mask & term == term) for mask in range(1 << K)]
    results = []
    obstruction = None
    last_update = started
    for center in range(1 << K):
        obs = exact.observations(center)
        result = exact.span(obs, features)
        result.update(center_code=center, center=exact.word(exact.bits(center, K + 1)),
                      realizable_masks=len(obs), right_seed_prefixes=1 << K)
        if result['status'] == 'obstruction':
            result['witnesses'] = exact.replay(center, obs, result['masks'])
            obstruction = result
        results.append(result)
        now = time.monotonic()
        if len(results) == 1 or obstruction or now - last_update > 20:
            print(json.dumps(dict(centers_completed=len(results), center=result['center'],
                       status=result['status'], realizable_masks=len(obs), rank=result['rank'],
                       elapsed_seconds=round(now-started, 2))), flush=True)
            last_update = now
        if obstruction:
            break
    out = dict(depth=K, maximum_tested_degree=3, feature_count=len(exact.TERMS),
               feature_monomials=exact.TERMS,
               center_order='increasing little-endian code', centers_completed=len(results),
               all_centers_completed=len(results) == 1 << K,
               center_seed_pairs=len(results) * (1 << K), first_obstruction=obstruction,
               results=results, elapsed_seconds=round(time.monotonic()-started, 3),
               code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               helper_sha256=hashlib.sha256(Path(exact.__file__).read_bytes()).hexdigest(),
               scope='Complete realizable-mask cubic span at depth thirteen; stop at first obstruction or all centers. No trace theorem.')
    BASE.joinpath('mask_degree_thirteen.json').write_text(json.dumps(out, indent=2)+'\n')
    print(json.dumps({k: v for k, v in out.items()
                      if k not in ('results', 'feature_monomials', 'first_obstruction')}, indent=2))
    if obstruction:
        print(json.dumps(obstruction, indent=2))


if __name__ == '__main__':
    run()
