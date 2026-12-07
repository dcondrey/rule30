"""Exact, history-preserving composition of variable-length zero-cost episodes.

The prefix evolves forward. A prescribed terminal-scalar tape evolves the
suffix backwards from the terminal condition. A two-bit seam guard joins them.
No frozen engine is modified. Formal rejected transports are never realizations.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "image-dfa"))
from image_dfa import trans_step


def forward(word):
    """Autonomous bulk prefix map B and its complete exit memory."""
    memory = 0
    out = []
    for symbol in word:
        emitted, memory = trans_step(memory, symbol)
        out.append(emitted)
    return tuple(out), memory


def reverse_suffix(word, scalar):
    """Total terminal-driven map R_s, including the new terminal symbol.

    For a nonempty suffix its last pre-append output is (s,s). Reverse
    substitution constructs every other suffix output without prefix data.
    Compatibility with a particular prefix remains a separate obligation.
    """
    if scalar not in (0, 1):
        raise ValueError("The terminal scalar must be a bit")
    if not word:
        return (3 - scalar,)
    u = v = scalar
    out = [0] * len(word)
    out[-1] = 3 * scalar
    for i in range(len(word) - 1, 0, -1):
        # Both right-hand sides use the same current (u,v), before assignment.
        left_u = u ^ (v | (word[i] >> 1))
        left_v = v ^ ((word[i - 1] >> 1) | (word[i] & 1))
        u, v = left_u, left_v
        out[i - 1] = 2 * u + v
    return tuple(out) + (3 - scalar,)


def step_parts(prefix, suffix, scalar):
    """Return both formal outputs and the exact compatibility guard."""
    if not prefix or prefix[0] not in (2, 3):
        raise ValueError("The retained prefix must contain the legal origin")
    next_prefix, memory = forward(prefix)
    next_suffix = reverse_suffix(suffix, scalar)
    if suffix:
        emitted, _ = trans_step(memory, suffix[0])
        guard = emitted == next_suffix[0]
    else:
        guard = (memory >> 1) == 3 * scalar
    return next_prefix, next_suffix, guard


@dataclass(frozen=True)
class Transport:
    prefix: tuple[int, ...]
    suffix: tuple[int, ...]
    guards: tuple[bool, ...]

    @property
    def accepted(self):
        return all(self.guards)

    @property
    def word(self):
        return self.prefix + self.suffix


def transport(prefix, suffix, scalars):
    """Formal suffix action plus every guard, including after a failed guard.

    Keeping the complete mask lets the composition law be checked even on
    rejected words. Acceptance ALWAYS means all intermediate guards passed.
    """
    prefix, suffix = tuple(prefix), tuple(suffix)
    guards = []
    for scalar in scalars:
        prefix, suffix, guard = step_parts(prefix, suffix, scalar)
        guards.append(guard)
    return Transport(prefix, suffix, tuple(guards))


def next_scalar(prefix, suffix):
    choices = [s for s in (0, 1) if step_parts(prefix, suffix, s)[2]]
    if len(choices) > 1:
        raise AssertionError("A deterministic frontier has two accepted scalars")
    return choices[0] if choices else None


def episode(prefix, suffix):
    """A maximal constant-scalar episode, stopping BEFORE the switch update.

    The phase-specific theorem gives length <= onset_length-1+scalar.
    The lookahead at a switch is not consumed or duplicated by composition.
    """
    prefix, suffix = tuple(prefix), tuple(suffix)
    onset = len(prefix) + len(suffix)
    scalar = next_scalar(prefix, suffix)
    if scalar is None:
        return {
            "scalar": None,
            "length": 0,
            "onset_length": onset,
            "reason": "death",
            "prefix": prefix,
            "suffix": suffix,
        }
    count = 0
    limit = onset - 1 + scalar
    while True:
        following = next_scalar(prefix, suffix)
        if following is None or following != scalar:
            return {
                "scalar": scalar,
                "length": count,
                "onset_length": onset,
                "reason": "death" if following is None else "switch",
                "prefix": prefix,
                "suffix": suffix,
            }
        if count >= limit:
            raise AssertionError("Phase-specific constant-episode bound violated")
        prefix, suffix, guard = step_parts(prefix, suffix, scalar)
        assert guard
        count += 1


def itinerary(word, cut=None, episode_cap=128):
    """Iterate exact maximal episodes, preserving both pieces at every seam."""
    word = tuple(word)
    cut = len(word) if cut is None else cut
    if not 1 <= cut <= len(word):
        raise ValueError("The spatial cut must retain a nonempty prefix")
    prefix, suffix = word[:cut], word[cut:]
    rows = []
    for _ in range(episode_cap):
        row = episode(prefix, suffix)
        rows.append(row)
        prefix, suffix = row["prefix"], row["suffix"]
        if row["reason"] == "death":
            return rows
    raise RuntimeError("Episode cap reached; no mortality verdict")
