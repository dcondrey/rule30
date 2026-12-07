"""Certify debt-free capture by induction on initial core ones, with unrestricted gaps."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess
from tempfile import TemporaryDirectory

from defect_rank import core_step, normalize
from relay_noncrossing import compile_program
from supports import nonnegative
from survivors import CAP_PATH
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent
CERTIFICATE = HERE / "sparse-core-certificate.json"
MAX_ONES = 3
MAX_POSITION = 16384
MAX_BLOCKS = 10000
MAX_RECORDS = 1000000


@dataclass(frozen=True)
class CoreCapture:
    seed: int
    block: int
    debt: int
    minimum_debt: int
    cap: int

    @property
    def cone_width(self) -> int:
        return 14 + 7 * self.debt + 4 * self.block


def capture_witness(seed: int, block_limit: int = 1000) -> CoreCapture:
    nonnegative(seed, "seed")
    nonnegative(block_limit, "block_limit")
    debt, core = normalize(seed)
    minimum = debt
    for block in range(block_limit + 1):
        if core & 16383 in cap_states():
            return CoreCapture(seed, block, debt, minimum, core & 16383)
        if block < block_limit:
            change, core = core_step(core)
            debt += change
            minimum = min(minimum, debt)
    raise RuntimeError(f"raw core {seed} has no X witness through block {block_limit}")


def children(witness: CoreCapture) -> tuple[int, ...]:
    return tuple(witness.seed | (1 << (position - 1))
                 for position in range(witness.seed.bit_length() + 1, witness.cone_width + 1))


def build_tree(max_ones: int = MAX_ONES, block_limit: int = 1000
               ) -> tuple[tuple[CoreCapture, ...], ...]:
    nonnegative(max_ones, "max_ones")
    nonnegative(block_limit, "block_limit")
    if max_ones > MAX_ONES:
        raise ValueError("the supported certificate depth is at most three initial ones")
    seeds = (0,)
    result = []
    for ones in range(max_ones + 1):
        level = tuple(capture_witness(seed, block_limit) for seed in seeds)
        result.append(level)
        if ones < max_ones:
            seeds = tuple(sorted(child for witness in level for child in children(witness)))
    return tuple(result)


def positions(seed: int) -> tuple[int, ...]:
    return tuple(index + 1 for index in range(seed.bit_length()) if seed >> index & 1)


def validate_witness(witness: CoreCapture, ones: int) -> None:
    values = (witness.seed, witness.block, witness.debt, witness.minimum_debt, witness.cap)
    if any(type(value) is not int for value in values):
        raise ValueError("witness fields must be integers")
    if not 0 <= witness.seed < 1 << MAX_POSITION or witness.seed.bit_count() != ones:
        raise ValueError("invalid initial core or one count")
    if not 0 <= witness.block <= MAX_BLOCKS:
        raise ValueError("invalid witness block")
    initial_debt, _ = normalize(witness.seed)
    if (not -witness.block <= witness.minimum_debt <= min(initial_debt, witness.debt)
            or not -witness.block <= witness.debt <= initial_debt + 2 * witness.block
            or witness.cap not in cap_states() or not 1 <= witness.cone_width <= MAX_POSITION):
        raise ValueError("invalid witness debt, cone, or cap")


def encode(tree: tuple[tuple[CoreCapture, ...], ...]) -> dict:
    return {"version": 1, "max_initial_ones": len(tree) - 1,
            "levels": [[[list(positions(w.seed)), w.block, w.debt, w.minimum_debt, w.cap]
                        for w in level] for level in tree]}


def decode(certificate: dict) -> tuple[tuple[CoreCapture, ...], ...]:
    if type(certificate) is not dict or type(certificate.get("version")) is not int:
        raise ValueError("invalid certificate metadata")
    depth = certificate.get("max_initial_ones")
    levels = certificate.get("levels")
    if (certificate["version"] != 1 or type(depth) is not int or not 0 <= depth <= MAX_ONES
            or type(levels) is not list or len(levels) != depth + 1):
        raise ValueError("invalid certificate depth or format")
    result = []
    count = 0
    for ones, level in enumerate(levels):
        if type(level) is not list or not level or len(level) > MAX_RECORDS - count:
            raise ValueError("invalid certificate level size")
        count += len(level)
        decoded = []
        for record in level:
            if type(record) is not list or len(record) != 5 or type(record[0]) is not list:
                raise ValueError("invalid witness record")
            sites = record[0]
            if (len(sites) != ones or any(type(site) is not int or not 1 <= site <= MAX_POSITION
                                          for site in sites) or sites != sorted(set(sites))):
                raise ValueError("invalid initial one positions")
            witness = CoreCapture(sum(1 << (site - 1) for site in sites), *record[1:])
            validate_witness(witness, ones)
            decoded.append(witness)
        result.append(tuple(decoded))
    return tuple(result)


def verify_tree(tree: tuple[tuple[CoreCapture, ...], ...], checker: Path) -> dict:
    if not tree or len(tree) > MAX_ONES + 1:
        raise ValueError("invalid tree depth")
    count = sum(len(level) for level in tree)
    if not 1 <= count <= MAX_RECORDS:
        raise ValueError("invalid total witness count")
    expected = {0}
    payload = bytearray(struct.pack("<I", count))
    summaries = []
    horizon = 0
    for ones, level in enumerate(tree):
        assert level and len(level) == len({w.seed for w in level})
        assert {w.seed for w in level} == expected
        for witness in level:
            validate_witness(witness, ones)
            sites = positions(witness.seed)
            payload.extend(struct.pack("<I", ones))
            payload.extend(struct.pack("<" + "I" * ones, *sites))
            payload.extend(struct.pack("<IiiI", witness.block, witness.debt,
                                       witness.minimum_debt, witness.cap))
        maximum = max(w.block for w in level)
        horizon = max(horizon, maximum)
        summaries.append({"initial_ones": ones, "nodes": len(level),
                          "maximum_first_X_block": maximum, "all_width_bound": horizon,
                          "maximum_initial_cone": max(w.cone_width for w in level),
                          "maximum_node_width": max(w.seed.bit_length() for w in level),
                          "sharp_seeds": [str(w.seed) for w in level if w.block == maximum]})
        if ones + 1 < len(tree):
            assert sum(max(0, w.cone_width - w.seed.bit_length()) for w in level) == len(tree[ones + 1])
            expected = {child for witness in level for child in children(witness)}
    source = (HERE / "check_sparse_core.c").read_text()
    match = re.search(r"\bcaps\[\] = \{([^}]+)\};", source)
    assert match is not None
    caps = list(map(int, re.findall(r"\d+", match[1])))
    assert len(caps) == len(cap_states()) and set(caps) == cap_states()
    with TemporaryDirectory(prefix="rule30-sparse-core-check-") as directory:
        path = Path(directory) / "witnesses.bin"
        path.write_bytes(payload)
        checked = subprocess.run([str(checker), str(path)], capture_output=True, text=True)
    if checked.returncode:
        raise AssertionError(f"independent sparse-core checker rejected witnesses: {checked.returncode}")
    statistics = json.loads(checked.stdout)
    assert statistics["status"] == "passed" and statistics["finite_histories"] == count
    return {**statistics, "levels": summaries}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--produce", action="store_true")
    args = parser.parse_args()
    candidate = encode(build_tree()) if args.produce else json.loads(CERTIFICATE.read_text())
    tree = decode(candidate)
    assert len(tree) == MAX_ONES + 1
    with TemporaryDirectory(prefix="rule30-sparse-core-build-") as directory:
        checker = Path(directory) / "checker"
        compiler = compile_program("check_sparse_core.c", checker)
        checked = verify_tree(tree, checker)
    if args.produce:
        CERTIFICATE.write_text(json.dumps(candidate, separators=(",", ":")) + "\n")
    report = {**checked, "compiler": compiler,
              "scope": "Every normalized finite core with at most three initial ones reaches X "
                       "under T by block 136, for arbitrary initial bit positions. Every initially-01 "
                       "row with such a core rises or captures by that block, for every initial "
                       "relay count. Raw-prefix induction includes non-normalized truncations. "
                       "No unrestricted termination theorem.",
              "certificate": CERTIFICATE.name,
              "certificate_sha256": hashlib.sha256(CERTIFICATE.read_bytes()).hexdigest(),
              "sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                         for name in ("RESULTS.md", "sparse_core.py", "check_sparse_core.c",
                                      "test_sparse_core.py", "defect_rank.py", "zero_suffix.py",
                                      "relay_noncrossing.py", "supports.py", "survivors.py", "verify.py")},
              "cap_sha256": hashlib.sha256(CAP_PATH.read_bytes()).hexdigest()}
    (HERE / "sparse-core-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
