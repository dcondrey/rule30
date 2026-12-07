"""Exact recursive consumer using only SAT-synthesized payload labels."""
from __future__ import annotations

from collections import Counter
import json
from pathlib import Path

Key = tuple[str, int, int, int]


class SixStateConsumer:
    def __init__(self) -> None:
        table = json.loads(Path(__file__).with_name('summary_table.json').read_text())
        assert table['status'] == 'SAT' and table['states'] == 6
        self.labels = table['labels']
        self.encoding = {tuple(row['EUV']): row['state'] for row in table['encoding']}
        assert len(self.labels) == 6 and len(self.encoding) == 8
        for inputs, state in self.encoding.items():
            e, u, v = inputs
            label = self.labels[state]
            assert (label['E'], label['Q'], label['R']) == (e, u * v, u ^ v)
        self.cache: dict[Key, int] = {}
        self.counts: Counter[str] = Counter({'table_entries_loaded': 14})

    def _get(self, key: Key) -> int | None:
        self.counts['directory_reads'] += 1
        return self.cache.get(key)

    def _plan(self, key: Key) -> tuple[int | None, tuple[Key, ...], str]:
        kind, start, width, site = key
        self.counts['descriptor_plans'] += 1
        if kind == 'C':
            if abs(site) >= start:
                self.counts['source_cell_facts'] += 1
                return int(abs(site) == start), (), ''
            jump = 1 << (start.bit_length() - 1)
            a = start - jump
            return None, (('C', a, 0, site - jump), ('C', a, 0, site),
                          ('C', a, 0, site + jump), ('S', a, jump, site)), 'cell'
        end = start + width
        if all(j <= -end or j >= end - 1 for j in (site - width, site, site + width)):
            self.counts['source_state_zeros'] += 1
            return self.encoding[0, 0, 0], (), ''
        if start == 0 and width == 1:
            self.counts['singleton_initial_product_zeros'] += 1
            return self.encoding[0, 0, 0], (), ''
        if width == 1:
            self.counts['product_state_leaves_initialized'] += 1
            return None, tuple(('C', start, 0, site + offset)
                               for offset in (-1, 0, 1, 2)), 'leaf'
        half = width // 2
        return None, tuple(('S', a, half, j)
                           for a in (start, start + half)
                           for j in (site - width, site, site + width)), 'state'

    def _combine(self, operation: str, values: list[int]) -> int:
        self.counts['combinations'] += 1
        if operation == 'cell':
            return values[0] ^ values[1] ^ values[2] ^ self.labels[values[3]]['E']
        if operation == 'leaf':
            left, center, right, far = values
            return self.encoding[center * right, left * center, right * far]
        assert operation == 'state' and len(values) == 6
        early = [self.labels[value] for value in values[:3]]
        late = [self.labels[value] for value in values[3:]]
        outer_minus, center, outer_plus = [x['E'] ^ x['R'] ^ y['E']
                                           for x, y in zip(early, late)]
        return self.encoding[center, outer_minus, outer_plus]

    def _evaluate(self, root: Key) -> int:
        value = self._get(root)
        if value is not None:
            return value
        stack = [(root, None, 0)]
        self.counts['stack_frames_created'] += 1
        while stack:
            self.counts['stack_iterations'] += 1
            self.counts['stack_peak'] = max(self.counts['stack_peak'], len(stack))
            key, plan, next_child = stack[-1]
            if plan is None:
                value, children, operation = self._plan(key)
                self.counts['child_links_created'] += len(children)
                if value is not None:
                    self.cache[key] = value
                    self.counts['directory_writes'] += 1
                    stack.pop()
                else:
                    stack[-1] = key, (children, operation), 0
                continue
            children, operation = plan
            if next_child < len(children):
                child = children[next_child]
                if self._get(child) is None:
                    stack.append((child, None, 0))
                    self.counts['stack_frames_created'] += 1
                else:
                    stack[-1] = key, plan, next_child + 1
                continue
            values = [self._get(child) for child in children]
            assert all(value is not None for value in values)
            self.cache[key] = self._combine(operation, values)
            self.counts['directory_writes'] += 1
            stack.pop()
        answer = self._get(root)
        assert answer is not None
        return answer

    def cell(self, time: int, site: int = 0) -> int:
        if type(time) is not int or time < 0 or type(site) is not int:
            raise ValueError('Expected a nonnegative integer clock and integer site')
        return self._evaluate(('C', time, 0, site))

    def record(self, start: int, width: int, site: int = 0) -> int:
        if (type(start) is not int or start < 0 or type(width) is not int or
                width <= 0 or width & (width - 1) or type(site) is not int):
            raise ValueError('Expected nonnegative integer start, positive dyadic width and integer site')
        return self._evaluate(('S', start, width, site))

    def metrics(self) -> dict:
        self.counts['metric_record_scans'] += 3 * len(self.cache)
        return {'descriptor_records': len(self.cache),
                'state_records': sum(k[0] == 'S' for k in self.cache),
                'cell_records': sum(k[0] == 'C' for k in self.cache),
                'state_leaves': sum(k[0] == 'S' and k[2] == 1 for k in self.cache),
                **dict(self.counts)}
