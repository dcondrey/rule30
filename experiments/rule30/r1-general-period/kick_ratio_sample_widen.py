"""Widen the kick-filter-ratio sanity check RESULTS-p1-kick-filter-ratio-
mechanism.md flags as owed: its tame/resonant separation (tame has a kick
ratio <=0.29 or 0 in the first period; resonant never drops below ~0.39-0.48)
rests on 4 hand-picked examples, width 16, first period only. This script
reuses `strip_general_p.zero_phase_schedule` and `strip_sets.micro` (frozen,
read-only) directly and runs both candidate quantities over every
separated-gap word already labelled in separated-gap-resonance-sweep.json
(reused read-only, no new CA sweep) plus the k=1/k=2 clustered families:

- `kick_only_ratios`: the ratio for schedule segments that actually cross a
  '1' (the mechanism doc's STATED definition).
- `all_filter_ratios`: the ratio for every schedule segment, kick or bare
  (what the mechanism doc's OWN reported number lists actually are --
  confirmed by reproducing its tame_adjacent_p6 = [0.522, 0.287, 0.638,
  0.392] and resonant_p7 = [0.834, 0.593, 0.708, 0.647, 0.392] exactly this
  way; those words have only 1-2 true kicks per period, not 4-5, so the
  doc's own lists cannot be kick-only).
"""
from __future__ import annotations
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FAMILY_SEAM = HERE.parent / "family-seam"
sys.path.insert(0, str(FAMILY_SEAM))
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True

from strip_sets import micro  # noqa: E402
from strip_general_p import zero_phase_schedule  # noqa: E402


def filter_ratios_first_period(cw, width=16, rule=30):
    """Returns (kick_only_ratios, all_ratios, min_is_kick) for the first
    period. ratio = count right after the filter / count right after the
    segment's micro calls but right before the filter (matches the
    mechanism doc's stated definition of a single ratio). min_is_kick says
    whether the segment producing min(all_ratios) was a kick (crossed a
    '1') or a bare-0 segment."""
    schedules, zpos = zero_phase_schedule(cw)
    z = len(schedules)
    rows = np.arange(1 << width, dtype=np.uint32)
    kick_only, all_ratios, is_kick_flags = [], [], []
    for i in range(z):
        sched = schedules[i % z]
        for b in sched:
            rows = micro(rows, b, width, rule)
        pre = len(rows)
        rows = rows[(rows & 1) == 0]
        post = len(rows)
        if pre > 0:
            ratio = post / pre
            all_ratios.append(ratio)
            is_kick_flags.append(1 in sched)
            if 1 in sched:
                kick_only.append(ratio)
        if post == 0:
            break
    min_is_kick = None
    if all_ratios:
        min_idx = all_ratios.index(min(all_ratios))
        min_is_kick = is_kick_flags[min_idx]
    return kick_only, all_ratios, min_is_kick


def main():
    width = 16
    out = {}

    raw = json.loads((HERE / 'separated-gap-resonance-sweep.json').read_text())
    for key, row in raw.items():
        if row['all_survive'] or row['peak'] is None:
            continue
        p, g1, g2, peak = row['p'], row['g1'], row['g2'], row['peak']
        word = '1' + '0' * g1 + '1' + '0' * g2
        cw = [int(c) for c in word]
        kick_only, all_r, min_is_kick = filter_ratios_first_period(cw, width)
        out[key] = dict(
            p=p, g1=g1, g2=g2, peak=peak, peak_over_p=round(peak / p, 4),
            kick_only_ratios=[round(r, 4) for r in kick_only],
            all_filter_ratios=[round(r, 4) for r in all_r],
            min_kick_only=round(min(kick_only), 4) if kick_only else None,
            min_all=round(min(all_r), 4) if all_r else None,
            min_all_is_kick=min_is_kick,
            label='resonant' if peak / p >= 1.4 else 'tame')

    for p in range(5, 13):
        cw = [0] * (p - 1) + [1]
        kick_only, all_r, min_is_kick = filter_ratios_first_period(cw, width)
        out[f'k1_isolated_p{p}'] = dict(
            p=p, family='k1_isolated',
            kick_only_ratios=[round(r, 4) for r in kick_only],
            all_filter_ratios=[round(r, 4) for r in all_r],
            min_kick_only=round(min(kick_only), 4) if kick_only else None,
            min_all=round(min(all_r), 4) if all_r else None,
            min_all_is_kick=min_is_kick, label='tame')
        cw2 = [0] * (p - 2) + [1, 1]
        kick_only2, all_r2, min_is_kick2 = filter_ratios_first_period(cw2, width)
        out[f'k2_adjacent_p{p}'] = dict(
            p=p, family='k2_adjacent',
            kick_only_ratios=[round(r, 4) for r in kick_only2],
            all_filter_ratios=[round(r, 4) for r in all_r2],
            min_kick_only=round(min(kick_only2), 4) if kick_only2 else None,
            min_all=round(min(all_r2), 4) if all_r2 else None,
            min_all_is_kick=min_is_kick2, label='tame')

    def ranges(field):
        tame = [v[field] for v in out.values() if v['label'] == 'tame' and v[field] is not None]
        res = [v[field] for v in out.values() if v['label'] == 'resonant' and v[field] is not None]
        return dict(n_tame=len(tame), n_resonant=len(res),
                    tame_range=[min(tame), max(tame)] if tame else None,
                    resonant_range=[min(res), max(res)] if res else None,
                    separates_cleanly=(max(tame) < min(res)) if tame and res else None)

    n_min_is_kick = sum(1 for v in out.values() if v.get('min_all_is_kick') is True)
    n_min_is_bare = sum(1 for v in out.values() if v.get('min_all_is_kick') is False)

    summary = dict(kick_only=ranges('min_kick_only'), all_filter=ranges('min_all'),
                   min_ratio_attribution=dict(n_min_is_kick=n_min_is_kick, n_min_is_bare=n_min_is_bare))

    dest = HERE / 'kick-ratio-sample-widen.json'
    dest.write_text(json.dumps(dict(cases=out, summary=summary), indent=2) + '\n')

    for key, row in out.items():
        print(key, 'min_kick_only=', row['min_kick_only'], 'min_all=', row['min_all'],
              'label=', row['label'], flush=True)
    print('---summary---', flush=True)
    print(json.dumps(summary, indent=2), flush=True)
    print('wrote', dest, flush=True)


if __name__ == '__main__':
    main()
