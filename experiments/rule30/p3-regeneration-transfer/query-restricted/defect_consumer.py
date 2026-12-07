"""Exact singleton consumers with no intermediate row or boundary word.

The linear Rule 150 part is pulled back through dyadic jumps. Its Rule 30
defect remains an explicitly charged recursive consumer, not a free oracle.
This evaluator has a linear descriptor lower bound on dyadic center queries.
"""
from __future__ import annotations

from collections import Counter

from restricted_rectangle import natural

CELL, DEFECT = 0, 1
Key = tuple[int, int, int, int]


class DefectConsumer:
    def __init__(self) -> None:
        self.cache: dict[Key, int] = {}
        self.counts: Counter[str] = Counter()

    def _get(self, key: Key) -> int | None:
        self.counts["directory_reads"] += 1
        return self.cache.get(key)

    def _plan(self, key: Key) -> tuple[int | None, tuple[Key, ...], str]:
        kind, time, width, site = key
        self.counts["descriptor_plans"] += 1
        if kind == CELL:
            if abs(site) >= time:
                self.counts["source_cell_facts"] += 1
                return int(abs(site) == time), (), ""
            jump = 1 << (time.bit_length() - 1)
            start = time - jump
            return None, ((CELL, start, 0, site - jump),
                          (CELL, start, 0, site),
                          (CELL, start, 0, site + jump),
                          (DEFECT, start, jump, site)), "xor"
        end = time + width
        if width == 0 or site <= -end or site >= end - 1:
            self.counts["source_defect_zeros"] += 1
            return 0, (), ""
        if width == 1:
            return None, ((CELL, time, 0, site), (CELL, time, 0, site + 1)), "and"
        second = 1 << ((width - 1).bit_length() - 1)
        first = width - second
        return None, ((DEFECT, time, first, site - second),
                      (DEFECT, time, first, site),
                      (DEFECT, time, first, site + second),
                      (DEFECT, time + first, second, site)), "xor"

    def _evaluate(self, root: Key) -> int:
        existing = self._get(root)
        if existing is not None:
            return existing
        stack = [(root, None, 0)]
        self.counts["stack_frames_created"] += 1
        while stack:
            self.counts["stack_iterations"] += 1
            self.counts["stack_peak"] = max(self.counts["stack_peak"], len(stack))
            key, plan, next_child = stack[-1]
            if plan is None:
                value, children, operation = self._plan(key)
                self.counts["child_links_created"] += len(children)
                if value is not None:
                    self.cache[key] = value
                    self.counts["directory_writes"] += 1
                    stack.pop()
                else:
                    stack[-1] = key, (children, operation), 0
                continue
            children, operation = plan
            if next_child < len(children):
                child = children[next_child]
                if self._get(child) is None:
                    stack.append((child, None, 0))
                    self.counts["stack_frames_created"] += 1
                else:
                    stack[-1] = key, plan, next_child + 1
                continue
            values = [self._get(child) for child in children]
            assert all(value is not None for value in values)
            value = int(values[0] & values[1]) if operation == "and" else sum(values) % 2
            self.cache[key] = value
            self.counts["directory_writes"] += 1
            self.counts["consumer_combinations"] += 1
            stack.pop()
        answer = self._get(root)
        assert answer is not None
        return answer

    def cell(self, time: int, site: int = 0) -> int:
        natural(time, "time")
        if type(site) is not int:
            raise ValueError("site must be an integer")
        return self._evaluate((CELL, time, 0, site))

    def defect(self, start: int, width: int, site: int = 0) -> int:
        natural(start, "start")
        natural(width, "width")
        if type(site) is not int:
            raise ValueError("site must be an integer")
        return self._evaluate((DEFECT, start, width, site))

    def metrics(self) -> dict:
        return {"descriptor_records": len(self.cache),
                "cell_records": sum(key[0] == CELL for key in self.cache),
                "defect_records": sum(key[0] == DEFECT for key in self.cache),
                "adjacent_product_records": sum(key[0] == DEFECT and key[2] == 1 for key in self.cache),
                "intermediate_boundary_words": 0,
                **dict(self.counts)}


def selected_center(binary_index: str) -> dict:
    if (not isinstance(binary_index, str) or not binary_index or
            any(bit not in "01" for bit in binary_index) or
            (len(binary_index) > 1 and binary_index[0] == "0")):
        raise ValueError("Expected a canonical nonnegative binary clock")
    n = int(binary_index, 2)
    engine = DefectConsumer()
    center = engine.cell(n)
    return {"time": n, "center": center, "input_bits": len(binary_index), **engine.metrics()}


if __name__ == "__main__":
    import argparse
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary_index")
    parser.add_argument("--stats", action="store_true")
    args = parser.parse_args()
    answer = selected_center(args.binary_index)
    print(json.dumps(answer, indent=2) if args.stats else answer["center"])
