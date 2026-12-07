"""Exact, demand-driven rectangle transport for the D1 selected seam.

No sublinear complexity bound is claimed. All words use one fixed balanced
bracketing; equality of word IDs therefore means exact word equality. Only
actually requested boundary pairs are memoized, not all entering vectors.
The implementation uses explicit stacks, arbitrary-size integers, and no
spatial-width truncation. Dictionary operations are charged in the note.
"""
from __future__ import annotations

from collections import Counter
from typing import Literal

PERM = ((0, 3, 2, 1), (1, 2, 3, 0), (3, 2, 1, 0))
FOLLOW = (0, 1, 2, 2)
Mode = Literal["q", "v", "corner"]
MODES: dict[str, int] = {"q": 0, "v": 1, "corner": 2}


def natural(value: int, name: str) -> None:
    if type(value) is not int or value < 0:
        raise ValueError(f"{name} must be a nonnegative integer")


class WordStore:
    """Canonical binary grammar: a length-n node splits after floor(n/2)."""
    def __init__(self) -> None:
        # length, left, right, last symbol; empty=0, digit d has ID d+1.
        self.nodes = [(0, -1, -1, -1)] + [(1, -1, -1, d) for d in range(4)]
        self.pairs: dict[tuple[int, int], int] = {}
        self.join_requests = 0
        self.periodic_requests = 0

    def join(self, left: int, right: int) -> int:
        self.join_requests += 1
        if left == 0:
            return right
        if right == 0:
            return left
        a, b = self.nodes[left], self.nodes[right]
        length = a[0] + b[0]
        if a[0] != length // 2:
            raise ValueError("Join does not preserve the canonical split")
        key = left, right
        root = self.pairs.get(key)
        if root is None:
            root = len(self.nodes)
            self.pairs[key] = root
            self.nodes.append((length, left, right, b[3]))
        return root

    def periodic(self, pattern: tuple[int, ...], length: int) -> int:
        natural(length, "length")
        if not pattern or any(type(d) is not int or d not in range(4) for d in pattern):
            raise ValueError("Expected a nonempty pattern of base-four symbols")
        result: dict[tuple[int, int], int] = {}
        stack = [(length, 0)]
        period = len(pattern)
        while stack:
            count, phase = stack[-1]
            key = count, phase
            self.periodic_requests += 1
            if key in result:
                stack.pop()
                continue
            if count <= 1:
                result[key] = 0 if count == 0 else pattern[phase] + 1
                stack.pop()
                continue
            first = count // 2, phase
            second = count - count // 2, (phase + count // 2) % period
            if first not in result:
                stack.append(first)
            elif second not in result:
                stack.append(second)
            else:
                result[key] = self.join(result[first], result[second])
                stack.pop()
        return result[length, 0]

    def literal(self, symbols: list[int]) -> int:
        if any(type(d) is not int or d not in range(4) for d in symbols):
            raise ValueError("Expected base-four symbols")
        result: dict[tuple[int, int], int] = {}
        stack = [(0, len(symbols))]
        while stack:
            offset, count = stack[-1]
            key = offset, count
            if count <= 1:
                result[key] = 0 if count == 0 else symbols[offset] + 1
                stack.pop()
                continue
            first = offset, count // 2
            second = offset + count // 2, count - count // 2
            if first not in result:
                stack.append(first)
            elif second not in result:
                stack.append(second)
            else:
                result[key] = self.join(result[first], result[second])
                stack.pop()
        return result[0, len(symbols)]

    def expand(self, root: int) -> list[int]:
        output: list[int] = []
        stack = [root]
        while stack:
            node = stack.pop()
            length, left, right, last = self.nodes[node]
            if length == 1:
                output.append(last)
            elif length:
                stack.extend((right, left))
        return output


class RestrictedRectangle:
    """Memoize an actual boundary pair and only its demanded output fields."""
    def __init__(self) -> None:
        self.words = WordStore()
        self.cache: dict[tuple[int, int], list[int | None]] = {}
        self.counts: Counter[str] = Counter()

    def _entry(self, q: int, v: int) -> list[int | None]:
        self.counts["profile_lookups"] += 1
        key = q, v
        record = self.cache.get(key)
        if record is None:
            record = [None, None, None]
            self.cache[key] = record
        return record

    def _get(self, q: int, v: int, mode: int) -> int | None:
        record = self._entry(q, v)
        if mode == 2 and record[2] is None and record[0] is not None:
            record[2] = self.words.nodes[record[0]][3]
            self.counts["corners_from_existing_boundary"] += 1
        return record[mode]

    def transport(self, q: int, v: int, mode: Mode = "corner") -> int:
        if mode not in MODES:
            raise ValueError("Unknown query mode")
        if not (type(q) is int and type(v) is int and
                0 <= q < len(self.words.nodes) and 0 <= v < len(self.words.nodes)):
            raise ValueError("Unknown word ID")
        requested = MODES[mode]
        if requested == 2 and self.words.nodes[q][0] == 0:
            raise ValueError("An empty vertical boundary has no corner")
        # v is validated at leaves. Public construction uses only 0,1,2 there.
        stack = [(q, v, requested)]
        while stack:
            self.counts["stack_iterations"] += 1
            self.counts["stack_peak"] = max(self.counts["stack_peak"], len(stack))
            a, b, want = stack[-1]
            if self._get(a, b, want) is not None:
                stack.pop()
                continue
            height, qleft, qright, lastq = self.words.nodes[a]
            width, vleft, vright, lastv = self.words.nodes[b]
            record = self._entry(a, b)
            if height == 0 or width == 0:
                record[0], record[1] = a, b
                if height:
                    record[2] = lastq
                stack.pop()
                continue
            if height == width == 1:
                if lastv not in range(3):
                    raise ValueError("An entering generator must be A, B, or C")
                digit = PERM[lastv][lastq]
                record[0], record[1], record[2] = digit + 1, FOLLOW[digit] + 1, digit
                self.counts["local_tiles_computed"] += 1
                stack.pop()
                continue

            vertical = (height >= width and height > 1) or width == 1
            if vertical:
                mid = self._get(qleft, b, 1)
                if mid is None:
                    stack.append((qleft, b, 1))
                    continue
                if want == 0:
                    lower = self._get(qleft, b, 0)
                    if lower is None:
                        stack.append((qleft, b, 0))
                        continue
                    upper = self._get(qright, mid, 0)
                    if upper is None:
                        stack.append((qright, mid, 0))
                        continue
                    value = self.words.join(lower, upper)
                else:
                    value = self._get(qright, mid, want)
                    if value is None:
                        stack.append((qright, mid, want))
                        continue
            else:
                mid = self._get(a, vleft, 0)
                if mid is None:
                    stack.append((a, vleft, 0))
                    continue
                if want == 1:
                    first = self._get(a, vleft, 1)
                    if first is None:
                        stack.append((a, vleft, 1))
                        continue
                    second = self._get(mid, vright, 1)
                    if second is None:
                        stack.append((mid, vright, 1))
                        continue
                    value = self.words.join(first, second)
                else:
                    value = self._get(mid, vright, want)
                    if value is None:
                        stack.append((mid, vright, want))
                        continue
            record[want] = value
            self.counts[("q_fields_computed", "v_fields_computed", "corner_fields_computed")[want]] += 1
            stack.pop()
        answer = self._get(q, v, requested)
        assert answer is not None
        return answer

    def alternating_query(self, height: int, width: int, mode: Mode = "corner") -> int:
        natural(height, "height")
        natural(width, "width")
        q = self.words.periodic((3,), height)
        v = self.words.periodic((0, 2), width)
        return self.transport(q, v, mode)

    def metrics(self) -> dict:
        word_count = len(self.words.nodes)
        profiles = len(self.cache)
        return {"word_records": word_count, "demanded_boundary_pairs": profiles,
                "populated_profile_fields": sum(v is not None for r in self.cache.values() for v in r),
                "join_requests": self.words.join_requests,
                "periodic_source_requests": self.words.periodic_requests,
                **dict(self.counts)}


def selected_center(binary_index: str) -> dict:
    if (not isinstance(binary_index, str) or not binary_index or
            any(bit not in "01" for bit in binary_index) or
            (len(binary_index) > 1 and binary_index[0] == "0")):
        raise ValueError("Expected a canonical nonnegative binary clock")
    n = int(binary_index, 2)
    if n <= 2:
        return {"time": n, "center": int(n != 2), "input_bits": len(binary_index),
                "word_records": 0, "demanded_boundary_pairs": 0}
    depth, bit = (n + 1) // 2, (n - 1) % 2
    height, width = depth - 1, n - depth
    engine = RestrictedRectangle()
    digit = engine.alternating_query(height, width)
    return {"time": n, "center": (digit >> bit) & 1, "selected_pair": digit,
            "height": height, "width": width, "input_bits": len(binary_index),
            **engine.metrics()}


if __name__ == "__main__":
    import argparse
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary_index", help="Canonical binary index of the singleton center")
    parser.add_argument("--stats", action="store_true", help="Also print finite construction counters")
    arguments = parser.parse_args()
    answer = selected_center(arguments.binary_index)
    print(json.dumps(answer, indent=2) if arguments.stats else answer["center"])
