"""Check entry coverage and shared-tail termination in the debt band {0,1}."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess
from tempfile import TemporaryDirectory

from band_240_shared_tail import construct, encode
from debt_one_kernel import band_graph, physical_lift
from quiet_returns import ranks
from relay_noncrossing import compile_program
from zero_change_kernel import ZERO_CHANGE_BOUND, cyclic_components
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent
ENTRY = HERE / "band-one-entry-certificate.json"
TAIL = HERE / "band-one-shared-tail-certificate.json"


def quotient_table(edges: dict[int, tuple[int, ...]],
                   components: tuple[tuple[int, ...], ...]) -> list[list[int]]:
    bags = {p: i + 1 for i, component in enumerate(components) for p in component}
    group = {p: (bags[p], -1) if p in bags else (0, p) for p in edges}
    quotient = {g: set() for g in group.values()}
    for p, successors in edges.items():
        quotient[group[p]].update(group[q] for q in successors if group[q] != group[p])
    height = ranks(quotient)
    return [[p, bags.get(p, 0), height[group[p]]] for p in sorted(edges)]


def pack_entry(certificate: dict, root: list[int]) -> bytes:
    result = bytearray()
    for name in ("normalized", "physical"):
        table = certificate[name]
        result.extend(struct.pack("<I", len(table)))
        for row in table:
            result.extend(struct.pack("<III", *row))
    result.extend(struct.pack("<I", len(root)))
    result.extend(struct.pack(f"<{len(root)}I", *root))
    return bytes(result)


def verify(certificate: dict, tree: dict, entry_checker: Path, tail_checker: Path) -> dict:
    source = (HERE / "check_band_one_entry.c").read_text()
    declared = re.search(r"caps\[\]\s*=\s*\{([^}]+)\}", source)
    assert declared is not None
    assert set(map(int, re.findall(r"\d+", declared[1]))) == cap_states()
    run = subprocess.run([str(entry_checker)], input=pack_entry(certificate, tree["parent"]),
                         capture_output=True)
    if run.returncode:
        raise AssertionError(run.stderr.decode().strip())
    entry = json.loads(run.stdout)
    run = subprocess.run([str(tail_checker), "21"], input=encode(tree), capture_output=True)
    if run.returncode:
        raise AssertionError(run.stderr.decode().strip())
    tail = json.loads(run.stdout)
    assert tree["parent_width"] == 21 and tail["row_bound"] == tree["row_bound"] == 47234
    mixed_rows = 1583 - 209 + tail["row_bound"]
    bound = 20194 - (2 + 2 + 6 + 7 + 440) + 4 * (ZERO_CHANGE_BOUND + 1) + mixed_rows
    return {"status": "passed", "entry": entry, "shared_tail": tail,
            "zero_change_bound": ZERO_CHANGE_BOUND, "admissible_row_bound": bound,
            "scope": "No infinite X-free complete finite-core history stays in debt {0,1}. "
                     "This does not imply eventual debt at least two without excluding returns."}


def main() -> None:
    base = band_graph()
    components = cyclic_components(base)
    assert tuple(map(len, components)) == (2, 2, 6, 7, 440)
    assert all(p >> 14 == 0 for c in components[:4] for p in c)
    physical = physical_lift(components[-1])
    recurrent = cyclic_components(physical)
    assert len(physical) == 1583 and tuple(map(len, recurrent)) == (209,)
    certificate = {"normalized": quotient_table(base, components),
                   "physical": quotient_table(physical, recurrent)}
    tree = construct(recurrent[0], 21)
    with TemporaryDirectory(prefix="rule30-band-one-") as directory:
        entry_checker, tail_checker = Path(directory) / "entry", Path(directory) / "tail"
        compile_program("check_band_one_entry.c", entry_checker)
        compile_program("check_band_240_shared_tail.c", tail_checker)
        report = verify(certificate, tree, entry_checker, tail_checker)
    ENTRY.write_text(json.dumps(certificate, separators=(",", ":")) + "\n")
    TAIL.write_text(json.dumps(tree, indent=2) + "\n")
    report["sha256"] = {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                        for name in (ENTRY.name, TAIL.name, "band_one_termination.py",
                                     "check_band_one_entry.c", "check_band_240_shared_tail.c")}
    (HERE / "band-one-termination-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
