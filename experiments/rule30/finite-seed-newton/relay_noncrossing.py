"""Produce and check an all-time noncrossing certificate for relay restorations."""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
from tempfile import TemporaryDirectory
import zlib

from defect_rank import inverse_prefix
from survivors import CAP_PATH


HERE = Path(__file__).resolve().parent
STATES = 7 * (1 << 18)
CERTIFICATE = HERE / "relay-noncrossing-certificate.json"
REGIONS = ["-1", "0", "1", "even <= -2", "odd <= -3", "even >= 2", "odd >= 3"]


def compile_program(name: str, destination: Path) -> str:
    compiler = shlex.split(os.environ.get("CC", "cc"))
    if not compiler:
        raise ValueError("CC must name a compiler")
    version = subprocess.run([*compiler, "--version"], check=True, capture_output=True,
                             text=True).stdout.splitlines()[0]
    subprocess.run([*compiler, "-std=c11", "-O3", "-Wall", "-Wextra", "-Werror",
                    str(HERE / name), "-o", str(destination)], check=True, capture_output=True)
    return version


def validate_constants() -> None:
    caps = set(next(item for item in json.loads(CAP_PATH.read_text()) if item["name"] == "X")["states"])
    prefixes = {source >> 7 for source in inverse_prefix(33026, 21, independent=True)
                if source & 127 == 2 and source >> 7 & 127 != 2}
    assert len(prefixes) == 6
    for filename in ("relay_noncrossing.c", "check_relay_noncrossing.c"):
        source = (HERE / filename).read_text()
        for name, expected in (("caps", caps), ("starts", prefixes)):
            match = re.search(r"\b" + name + r"\[\] = \{([^}]+)\};", source)
            assert match is not None
            values = list(map(int, re.findall(r"\d+", match[1])))
            assert len(values) == len(expected) and set(values) == expected


def encode(raw: bytes) -> dict:
    if not raw or len(raw) % 4 or len(raw) > 4 * STATES:
        raise ValueError("invalid certificate byte length")
    return {"version": 1, "prefix_width": 18, "debt_regions": 7,
            "regions": REGIONS,
            "states": len(raw) // 4, "encoding": "u32le+zlib+base64",
            "data": base64.b64encode(zlib.compress(raw, 9)).decode("ascii")}


def decode(certificate: dict) -> bytes:
    if type(certificate) is not dict or any(type(certificate.get(name)) is not int
                                           for name in ("version", "prefix_width", "debt_regions")):
        raise ValueError("invalid certificate metadata types")
    if (certificate.get("version"), certificate.get("prefix_width"),
            certificate.get("debt_regions"), certificate.get("encoding")) != (
                1, 18, 7, "u32le+zlib+base64"):
        raise ValueError("unknown certificate format")
    if certificate.get("regions") != REGIONS:
        raise ValueError("invalid debt region meanings")
    count = certificate.get("states")
    if type(count) is not int or not 6 <= count <= STATES:
        raise ValueError("invalid state count")
    data = certificate.get("data")
    if type(data) is not str or len(data) > 4 * (4 * STATES + 4096) // 3 + 4:
        raise ValueError("invalid compressed certificate length")
    compressed = base64.b64decode(data, validate=True)
    decompressor = zlib.decompressobj()
    raw = decompressor.decompress(compressed, 4 * STATES + 1)
    if (len(raw) != 4 * count or not decompressor.eof or decompressor.unused_data
            or decompressor.unconsumed_tail):
        raise ValueError("invalid certificate payload")
    return raw


def verify(certificate: dict, checker: Path) -> dict:
    raw = decode(certificate)
    with TemporaryDirectory(prefix="rule30-noncrossing-") as directory:
        path = Path(directory) / "states.bin"
        path.write_bytes(raw)
        result = subprocess.run([str(checker), str(path)], capture_output=True, text=True)
    if result.returncode:
        raise AssertionError(f"independent noncrossing checker rejected certificate: {result.returncode}")
    checked = json.loads(result.stdout)
    assert checked["status"] == "passed" and checked["states"] == certificate["states"]
    assert checked["same_level_double_creation_targets"] == 0
    assert checked["checked_zero_debt_targets"] > 0
    return checked


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--produce", action="store_true")
    group.add_argument("--raw", type=Path)
    args = parser.parse_args()
    validate_constants()
    with TemporaryDirectory(prefix="rule30-noncrossing-build-") as directory:
        root = Path(directory)
        if args.produce:
            producer = root / "produce"
            compile_program("relay_noncrossing.c", producer)
            raw = root / "states.bin"
            subprocess.run([str(producer), str(raw)], check=True)
            candidate = encode(raw.read_bytes())
        elif args.raw:
            candidate = encode(args.raw.read_bytes())
        else:
            candidate = json.loads(CERTIFICATE.read_text())
        checker = root / "check"
        compiler = compile_program("check_relay_noncrossing.c", checker)
        checked = verify(candidate, checker)
    if args.produce or args.raw:
        CERTIFICATE.write_text(json.dumps(candidate, separators=(",", ":")) + "\n")
    report = {**checked,
              "scope": "All finite normalized core trajectories: before the first X prefix, positive "
                       "relay-restoration intervals form a laminar family and length-two intervals "
                       "are pairwise disjoint. Equal unit intervals may recur. Within a debt band "
                       "[a,b], at most floor((b-a)/2) length-two restorations occur. "
                       "No global termination conclusion.",
              "compiler": compiler, "certificate": CERTIFICATE.name,
              "certificate_sha256": hashlib.sha256(CERTIFICATE.read_bytes()).hexdigest(),
              "sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                         for name in ("RESULTS.md", "relay_noncrossing.py", "relay_noncrossing.c",
                                      "check_relay_noncrossing.c", "test_relay_noncrossing.py",
                                      "defect_rank.py")},
              "cap_sha256": hashlib.sha256(CAP_PATH.read_bytes()).hexdigest()}
    (HERE / "relay-noncrossing-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
