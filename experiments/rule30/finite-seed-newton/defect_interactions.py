"""Falsify simple composition laws for separated defects with a zero exterior."""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path

from defect_rank import assemble, core_step, normalize
from supports import nonnegative
from zero_suffix import cap_prefix_width


HERE = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Capture:
    block: int | None
    initial_front: int
    minimum_front: int
    minimum_debt: int
    final_debt: int
    final_core: int
    first_reuse: tuple[int, int, int] | None
    first_crossing: tuple[int, int, int, int] | None

    @property
    def excursion(self) -> int:
        return self.initial_front - self.minimum_front


def first_difference(core: int) -> int:
    difference = (core & 127) ^ 2
    if not difference:
        raise ValueError("core must be relay-normalized")
    return (difference & -difference).bit_length()


def capture(core: int, block_limit: int) -> Capture:
    nonnegative(core, "core")
    nonnegative(block_limit, "block_limit")
    _, core = normalize(core)
    initial = first_difference(core)
    minimum_front = initial
    debt = minimum_debt = 0
    restored: set[tuple[int, int]] = set()
    first_reuse = first_crossing = None
    for block in range(block_limit + 1):
        minimum_front = min(minimum_front, 7 * debt + first_difference(core))
        if cap_prefix_width(core) is not None:
            return Capture(block, initial, minimum_front, minimum_debt, debt, core,
                           first_reuse, first_crossing)
        if block == block_limit:
            break
        change, core = core_step(core)
        if change > 0:
            interval = debt, debt + change
            if interval in restored and first_reuse is None:
                first_reuse = block, *interval
            for left, right in restored:
                a, b = interval
                if (left < a < right < b or a < left < b < right) and first_crossing is None:
                    first_crossing = left, right, a, b
            restored.add(interval)
        debt += change
        minimum_debt = min(minimum_debt, debt)
    return Capture(None, initial, minimum_front, minimum_debt, debt, core,
                   first_reuse, first_crossing)


def pair_seed(left: int, right: int, gap: int, buffer: int) -> int:
    for value, name in ((left, "left"), (right, "right"), (gap, "gap"), (buffer, "buffer")):
        nonnegative(value, name)
    if not 1 <= left < 128 or not 1 <= right < 128:
        raise ValueError("packets must be nonempty seven-bit differences")
    periods = gap + buffer + 2
    return assemble(periods, 0) ^ left ^ (right << (7 * (gap + 1)))


def run_shard(gap: int, buffer: int, block_limit: int) -> dict:
    left_cache = {packet: capture(assemble(gap + buffer + 2, 0) ^ packet, block_limit)
                  for packet in range(1, 128)}
    right_cache = {packet: capture(assemble(buffer + 1, 0) ^ packet, block_limit)
                   for packet in range(1, 128)}
    counts = {name: 0 for name in ("pairs", "initial_01", "initially_captured", "unresolved",
                                  "parallel_failures", "serial_failures", "excursion_failures",
                                  "reused_relay_intervals", "crossing_relay_intervals")}
    examples = {}
    worst_ratio = (0, 1)
    worst_excursion = 0
    maximum_block = 0
    for left in range(1, 128):
        for right in range(1, 128):
            seed = pair_seed(left, right, gap, buffer)
            result = capture(seed, block_limit)
            a, b = left_cache[left], right_cache[right]
            counts["pairs"] += 1
            counts["initial_01"] += int(seed & 3 == 2)
            counts["initially_captured"] += int(result.block == 0)
            record = {"left": left, "right": right, "gap": gap, "buffer": buffer,
                      "seed": str(seed), "pair": asdict(result),
                      "left_alone": asdict(a), "right_alone": asdict(b)}

            def keep(name: str) -> None:
                previous = examples.get(name)
                key = seed.bit_length(), seed
                if previous is None or key < (int(previous["seed"]).bit_length(), int(previous["seed"])):
                    examples[name] = record

            if result.block is None or a.block is None or b.block is None:
                counts["unresolved"] += 1
                keep("unresolved")
                continue
            maximum_block = max(maximum_block, result.block)
            failures = {
                "parallel": result.block > max(a.block, b.block),
                "serial": result.block > a.block + b.block,
                "excursion": result.excursion > a.excursion + b.excursion,
            }
            for name, failed in failures.items():
                if failed:
                    counts[name + "_failures"] += 1
                    keep(name)
                    if seed & 3 == 2 and result.minimum_debt >= 0:
                        keep(name + "_nonnegative_01")
            for name, value in (("reused_relay_intervals", result.first_reuse),
                                ("crossing_relay_intervals", result.first_crossing)):
                if value is not None:
                    counts[name] += 1
                    keep(name)
                    if seed & 3 == 2 and result.minimum_debt >= 0:
                        keep(name + "_nonnegative_01")
            total = a.block + b.block
            if total and result.block * worst_ratio[1] > worst_ratio[0] * total:
                worst_ratio = result.block, total
                examples["worst_serial_ratio"] = record
            excess = result.excursion - a.excursion - b.excursion
            if excess > worst_excursion:
                worst_excursion = excess
                examples["worst_excursion_excess"] = record
    return {"gap": gap, "buffer": buffer, "block_limit": block_limit, "counts": counts,
            "maximum_first_cap_block": maximum_block, "maximum_serial_ratio": worst_ratio,
            "maximum_excursion_excess": worst_excursion, "examples": examples}


def _job(args: tuple[int, int, int]) -> dict:
    return run_shard(*args)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gaps", type=int, nargs="+", default=[0, 1, 2, 4, 8, 16, 32])
    parser.add_argument("--buffers", type=int, nargs="+", default=[0, 1, 4])
    parser.add_argument("--block-limit", type=int, default=500)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    for value in (*args.gaps, *args.buffers, args.block_limit):
        nonnegative(value, "search bound")
    if not 1 <= args.workers <= 22:
        parser.error("workers must be between one and 22")
    args.output.mkdir(parents=True, exist_ok=True)
    jobs = [(gap, buffer, args.block_limit) for gap in sorted(set(args.gaps))
            for buffer in sorted(set(args.buffers))]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for result in pool.map(_job, jobs):
            name = f"gap-{result['gap']:02d}-buffer-{result['buffer']:02d}.json"
            artifact = json.dumps(result, indent=2) + "\n"
            (args.output / name).write_text(artifact)
            print(json.dumps({key: result[key] for key in result if key != "examples"}), flush=True)
    manifest = {
        "jobs": jobs, "workers": args.workers,
        "scope": "Finite two-packet falsification of absorption-time and front-excursion composition "
                 "bounds with an exact zero exterior; coarse physical relay-interval reuse and crossing. "
                 "No universal termination or initial-dependency nonreuse claim.",
        "sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                   for name in ("defect_interactions.py", "defect_rank.py", "zero_suffix.py",
                                "survivors.py", "supports.py")},
    }
    (args.output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
