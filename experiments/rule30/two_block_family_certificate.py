"""Close a joint two-block spatial action, then independently check every guard.

The parameters a and b are independent nonnegative integers. A temporal-depth
trial represents all of them only after both spatial closures are complete.
Neither a cap nor surviving final states sets the theorem flag.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def certify(args):
    started = time.monotonic()
    output = args.output.resolve()
    data = output.with_suffix(".data")
    data.mkdir(parents=True, exist_ok=True)
    trials = []
    final_primary = None
    independent = None
    depths = sorted(set(range(4, args.depth + 1, 4)) | {args.depth})
    with tempfile.TemporaryDirectory(prefix="rule30-two-block-") as temporary:
        binary = Path(temporary) / "joint-orbit"
        subprocess.run(["c++", "-O3", "-std=c++17",
                        str(HERE / "two_block_column_orbit.cpp"), "-o", str(binary)],
                       check=True)
        for depth in depths:
            remaining = args.seconds - (time.monotonic() - started)
            if remaining <= 0:
                break
            prefix = data / f"depth-{depth:02d}"
            command = [str(binary), "--depth", str(depth),
                       "--prefix", args.prefix, "--body1", args.body1,
                       "--seam", args.seam, "--body2", args.body2,
                       "--suffix", args.suffix, "--initial-tape", args.initial_tape,
                       "--max-states", str(args.max_states),
                       "--seconds", str(remaining), "--output-prefix", str(prefix)]
            subprocess.run(command, check=True, timeout=remaining + 10,
                           stdout=subprocess.DEVNULL)
            primary_path = prefix.with_suffix(".json")
            primary = json.loads(primary_path.read_text())
            primary["sources"] = {
                str(p.relative_to(HERE)): digest(p) for p in
                (Path(__file__), HERE / "two_block_column_orbit.cpp")
            }
            primary["data_sha256"] = {
                key: digest(primary_path.parent / record["path"])
                for key, record in primary["files"].items()
            }
            primary_path.write_text(json.dumps(primary, indent=2) + "\n")
            trial = {"depth": depth, "primary": str(primary_path.relative_to(HERE)),
                     "primary_sha256": digest(primary_path),
                     "complete": primary["complete"],
                     "stop_reason": primary["stop_reason"],
                     "first_orbit": primary["first_orbit"],
                     "joint": primary["joint"],
                     "evaluation": primary["evaluation"],
                     "uniform_family_mortality_proved": primary["uniform_family_mortality_proved"]}
            trials.append(trial)
            print(json.dumps({"depth": depth, "complete": trial["complete"],
                              "first_states": primary["first_orbit"]["states"],
                              "joint_states": primary["joint"]["states"],
                              "survivors": primary["evaluation"]["survivors"],
                              "stop_reason": primary["stop_reason"]}), flush=True)
            if not primary["complete"]:
                break
            if primary["uniform_family_mortality_proved"]:
                from verify_two_block_family import verify_family
                independent = verify_family(primary_path, verbose=False)
                assert independent["uniform_family_mortality_verified"]
                final_primary = primary_path
                break
    sources = [Path(__file__), HERE / "two_block_column_orbit.cpp",
               HERE / "verify_two_block_family.py", HERE / "panel/cert33.py"]
    result = {
        "schema": "rule30.two-block-family-certificate.v1",
        "family": {"prefix": args.prefix, "body1": args.body1,
                   "seam": args.seam, "body2": args.body2, "suffix": args.suffix,
                   "initial_tape": args.initial_tape,
                   "quantifiers": "Every independent pair of integers a,b>=0"},
        "uniform_family_mortality_proved": independent is not None,
        "trials": trials, "independent": independent,
        "final_primary": str(final_primary.relative_to(HERE)) if final_primary else None,
        "limits": {"depth": args.depth, "max_states": args.max_states,
                   "seconds": args.seconds},
        "source_sha256": {str(p.relative_to(HERE)): digest(p) for p in sources if p.exists()},
        "seconds": time.monotonic() - started,
        "scope": "This exact endpoint family with its supplied initial tape. General auxiliary mortality and period-two exclusion remain open.",
    }
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"output": str(output),
                      "uniform_family_mortality_proved": result["uniform_family_mortality_proved"],
                      "seconds": result["seconds"]}), flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prefix", default="213")
    parser.add_argument("--body1", default="13")
    parser.add_argument("--seam", default="1213")
    parser.add_argument("--body2", default="13")
    parser.add_argument("--suffix", default="03")
    parser.add_argument("--initial-tape", default="00")
    parser.add_argument("--depth", type=int, default=31)
    parser.add_argument("--max-states", type=int, default=2_000_000)
    parser.add_argument("--seconds", type=float, default=120)
    parser.add_argument("--output", type=Path, default=HERE / "capacity18-joint-15.json")
    args = parser.parse_args()
    if not 1 <= args.depth <= 31 or args.max_states < 1 or args.seconds <= 0:
        parser.error("Invalid explicit computation limits")
    if not args.prefix or args.prefix[0] not in "23" or not args.body1 or not args.body2:
        parser.error("A legal prefix and two nonempty repeated blocks are required")
    if any(c not in "0123" for c in args.prefix + args.body1 + args.seam + args.body2 + args.suffix):
        parser.error("Endpoint symbols must be quaternary")
    if not args.initial_tape or any(c not in "01" for c in args.initial_tape):
        parser.error("A nonempty binary initial tape is required")
    certify(args)


if __name__ == "__main__":
    main()
