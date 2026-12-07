"""Exact consumer fusion on one-tile axes; no growing-diagonal work bound."""
from __future__ import annotations

from restricted_rectangle import FOLLOW, PERM, Mode, RestrictedRectangle, WordStore


class ObserverWords(WordStore):
    def __init__(self) -> None:
        super().__init__()
        self.actions = [tuple(range(4))] + [PERM[FOLLOW[d]] for d in range(4)]
        self.tails = [(None, None, None)] + [tuple(PERM[g][d] for g in range(3)) for d in range(4)]
        self.generators = [True, True, True, True, False]
        self.composed_slots = 0

    def join(self, left: int, right: int) -> int:
        root = super().join(left, right)
        if root == len(self.actions):
            self.actions.append(tuple(self.actions[right][self.actions[left][q]] for q in range(4)))
            self.tails.append(tuple(self.tails[right][FOLLOW[self.tails[left][g]]] for g in range(3)))
            self.generators.append(self.generators[left] and self.generators[right])
            self.composed_slots += 7
        assert len(self.actions) == len(self.nodes)
        return root


class AxisRectangle(RestrictedRectangle):
    def __init__(self) -> None:
        super().__init__()
        self.words = ObserverWords()

    def _get(self, q: int, v: int, mode: int) -> int | None:
        value = super()._get(q, v, mode)
        if value is not None:
            return value
        self.counts["axis_observer_tests"] += 1
        height, _, _, lastq = self.words.nodes[q]
        width, _, _, lastv = self.words.nodes[v]
        if height == 1 and mode in (0, 2):
            digit = self.words.actions[v][lastq]
            value = digit + 1 if mode == 0 else digit
        elif height and width == 1 and mode in (1, 2):
            digit = self.words.tails[q][lastv]
            assert digit is not None
            value = FOLLOW[digit] + 1 if mode == 1 else digit
        else:
            return None
        self._entry(q, v)[mode] = value
        self.counts["axis_fields_computed"] += 1
        return value

    def transport(self, q: int, v: int, mode: Mode = "corner") -> int:
        if type(v) is int and 0 <= v < len(self.words.nodes) and not self.words.generators[v]:
            raise ValueError("An entering word must contain only A, B, or C")
        return super().transport(q, v, mode)

    def metrics(self) -> dict:
        return {**super().metrics(), "observer_metadata_records": len(self.words.actions),
                "observer_initial_slots": 35, "observer_composed_slots": self.words.composed_slots,
                "observer_composition_entry_reads_upper_bound": 19 * (len(self.words.actions) - 5)}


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
    engine = AxisRectangle()
    digit = engine.alternating_query(depth - 1, n - depth)
    return {"time": n, "center": (digit >> bit) & 1, "selected_pair": digit,
            "height": depth - 1, "width": n - depth, "input_bits": len(binary_index),
            **engine.metrics()}


if __name__ == "__main__":
    import argparse
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary_index")
    parser.add_argument("--stats", action="store_true")
    args = parser.parse_args()
    answer = selected_center(args.binary_index)
    print(json.dumps(answer, indent=2) if args.stats else answer["center"])
