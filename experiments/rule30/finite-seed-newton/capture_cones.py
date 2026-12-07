"""Certify smaller cap cones by propagating a known prefix against an unknown tail."""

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

from relay_noncrossing import compile_program
import sparse_core
from sparse_core import CoreCapture, positions, validate_witness
from supports import nonnegative
from survivors import CAP_PATH
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent
CERTIFICATE = HERE / "capture-cone-certificate.json"


def known_prefix(row: int, width: int, microsteps: int) -> tuple[int, int]:
    nonnegative(row, "row")
    nonnegative(width, "width")
    nonnegative(microsteps, "microsteps")
    if row.bit_length() > width:
        raise ValueError("the known prefix must contain the row")
    for time in range(microsteps):
        if not width:
            break
        width -= 1 - (row >> (width - 1) & 1)
        row = (((row << 1) | int(time % 4 >= 2)) ^ (row | (row >> 1))) & ((1 << width) - 1)
    return row, width


def forces_capture(witness: CoreCapture, radius: int) -> bool:
    nonnegative(radius, "radius")
    shield = witness.block + 1
    initial_width = 7 * shield + radius
    relays = 2 * ((1 << (7 * shield)) - 1) // 127
    row = relays | ((witness.seed & ((1 << radius) - 1)) << (7 * shield))
    row, width = known_prefix(row, initial_width, 4 * witness.block)
    offset = 7 * (shield + witness.debt)
    if width < offset or row & ((1 << offset) - 1) != 2 * ((1 << offset) - 1) // 127:
        return False
    fixed = min(14, width - offset)
    if 1 << (14 - fixed) > len(cap_states()):
        return False
    prefix = row >> offset & ((1 << fixed) - 1)
    return all(prefix | (tail << fixed) in cap_states() for tail in range(1 << (14 - fixed)))


def certified_radius(witness: CoreCapture) -> int:
    validate_witness(witness, witness.seed.bit_count())
    low, high = 0, witness.cone_width
    if not forces_capture(witness, high):
        raise AssertionError("the full geometric cap cone must certify capture")
    while low < high:
        middle = (low + high) // 2
        if forces_capture(witness, middle):
            high = middle
        else:
            low = middle + 1
    return low


@dataclass(frozen=True)
class ConeCapture:
    witness: CoreCapture
    radius: int

    def children(self) -> tuple[int, ...]:
        return tuple(self.witness.seed | (1 << (site - 1))
                     for site in range(self.witness.seed.bit_length() + 1, self.radius + 1))


def build_tree() -> tuple[tuple[ConeCapture, ...], ...]:
    source = sparse_core.decode(json.loads(sparse_core.CERTIFICATE.read_text()))
    expected = {0}
    result = []
    for ones, level in enumerate(source):
        selected = tuple(ConeCapture(witness, certified_radius(witness))
                         for witness in level if witness.seed in expected)
        assert len(selected) == len(expected)
        result.append(selected)
        if ones + 1 < len(source):
            assert sum(max(0, node.radius - node.witness.seed.bit_length())
                       for node in selected) <= len(source[ones + 1])
            expected = {seed for node in selected for seed in node.children()}
    return tuple(result)


def encode(tree: tuple[tuple[ConeCapture, ...], ...]) -> dict:
    result = sparse_core.encode(tuple(tuple(node.witness for node in level) for level in tree))
    for level, nodes in zip(result["levels"], tree):
        for record, node in zip(level, nodes):
            record.append(node.radius)
    return result


def decode(certificate: dict) -> tuple[tuple[ConeCapture, ...], ...]:
    if (type(certificate) is not dict or type(certificate.get("levels")) is not list
            or not 1 <= len(certificate["levels"]) <= sparse_core.MAX_ONES + 1):
        raise ValueError("invalid cone certificate")
    count = 0
    stripped = []
    for level in certificate["levels"]:
        if type(level) is not list or len(level) > sparse_core.MAX_RECORDS - count:
            raise ValueError("invalid cone level")
        count += len(level)
        if any(type(record) is not list or len(record) != 6 for record in level):
            raise ValueError("invalid cone record")
        stripped.append([record[:5] for record in level])
    witnesses = sparse_core.decode({**certificate, "levels": stripped})
    result = []
    for level, records in zip(witnesses, certificate["levels"]):
        nodes = []
        for witness, record in zip(level, records):
            radius = record[5]
            if type(radius) is not int or not 0 <= radius <= witness.cone_width:
                raise ValueError("invalid certified radius")
            nodes.append(ConeCapture(witness, radius))
        result.append(tuple(nodes))
    return tuple(result)


def verify(tree: tuple[tuple[ConeCapture, ...], ...], full_checker: Path, cone_checker: Path) -> dict:
    count = sum(len(level) for level in tree)
    if not 1 <= len(tree) <= sparse_core.MAX_ONES + 1 or not 1 <= count <= sparse_core.MAX_RECORDS:
        raise ValueError("invalid cone tree size")
    full_payload = bytearray(struct.pack("<I", count))
    cone_payload = bytearray(full_payload)
    expected = {0}
    summaries = []
    horizon = 0
    for ones, level in enumerate(tree):
        assert level and len({node.witness.seed for node in level}) == len(level)
        assert {node.witness.seed for node in level} == expected
        for node in level:
            witness = node.witness
            validate_witness(witness, ones)
            if type(node.radius) is not int or not 0 <= node.radius <= witness.cone_width:
                raise ValueError("invalid certified radius")
            sites = positions(witness.seed)
            record = struct.pack("<I" + "I" * ones + "IiiI", ones, *sites, witness.block,
                                 witness.debt, witness.minimum_debt, witness.cap)
            full_payload.extend(record)
            cone_payload.extend(record)
            cone_payload.extend(struct.pack("<I", node.radius))
        horizon = max(horizon, max(node.witness.block for node in level))
        summaries.append({"initial_ones": ones, "nodes": len(level), "all_width_bound": horizon,
                          "maximum_certified_radius": max(node.radius for node in level),
                          "maximum_geometric_cone": max(node.witness.cone_width for node in level),
                          "maximum_node_width": max(node.witness.seed.bit_length() for node in level)})
        if ones + 1 < len(tree):
            assert sum(max(0, node.radius - node.witness.seed.bit_length())
                       for node in level) == len(tree[ones + 1])
            expected = {seed for node in level for seed in node.children()}
    for filename in ("check_sparse_core.c", "check_capture_cones.c"):
        match = re.search(r"\bcaps\[\] = \{([^}]+)\};", (HERE / filename).read_text())
        assert match is not None
        caps = list(map(int, re.findall(r"\d+", match[1])))
        assert len(caps) == len(cap_states()) and set(caps) == cap_states()
    checked = []
    with TemporaryDirectory(prefix="rule30-cone-check-") as directory:
        for index, (checker, payload) in enumerate(((full_checker, full_payload),
                                                    (cone_checker, cone_payload))):
            path = Path(directory) / f"witnesses-{index}.bin"
            path.write_bytes(payload)
            result = subprocess.run([str(checker), str(path)], capture_output=True, text=True)
            if result.returncode:
                raise AssertionError(f"cone certificate checker {index} rejected: {result.stderr.strip()}")
            statistics = json.loads(result.stdout)
            assert statistics["status"] == "passed" and statistics["finite_histories"] == count
            checked.append(statistics)
    return {**checked[0], "unknown_tail_check": checked[1], "levels": summaries}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--produce", action="store_true")
    args = parser.parse_args()
    candidate = encode(build_tree()) if args.produce else json.loads(CERTIFICATE.read_text())
    tree = decode(candidate)
    assert len(tree) == sparse_core.MAX_ONES + 1
    with TemporaryDirectory(prefix="rule30-cone-build-") as directory:
        full_checker, cone_checker = Path(directory) / "full", Path(directory) / "cone"
        compile_program("check_sparse_core.c", full_checker)
        compiler = compile_program("check_capture_cones.c", cone_checker)
        checked = verify(tree, full_checker, cone_checker)
    if args.produce:
        CERTIFICATE.write_text(json.dumps(candidate, separators=(",", ":")) + "\n")
    report = {**checked, "compiler": compiler,
              "scope": "Sound unknown-tail propagation refines any existing cap witness. "
                       "The reduced complete tree proves the same all-width bounds 2,47,127,136 "
                       "through three initial core ones. The radii are minimal for this prefix "
                       "abstraction, not necessarily for the actual correlated tail. "
                       "No arbitrary-depth capture-witness existence theorem.",
              "certificate": CERTIFICATE.name,
              "certificate_sha256": hashlib.sha256(CERTIFICATE.read_bytes()).hexdigest(),
              "sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                         for name in ("RESULTS.md", "capture_cones.py", "check_capture_cones.c",
                                      "test_capture_cones.py", "sparse_core.py", "check_sparse_core.c",
                                      "defect_rank.py", "relay_noncrossing.py", "supports.py",
                                      "survivors.py", "verify.py", "zero_suffix.py")},
              "source_certificate": sparse_core.CERTIFICATE.name,
              "source_certificate_sha256": hashlib.sha256(sparse_core.CERTIFICATE.read_bytes()).hexdigest(),
              "cap_sha256": hashlib.sha256(CAP_PATH.read_bytes()).hexdigest()}
    (HERE / "capture-cone-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
