"""Certify exclusion of the physical 240-class with one shared tail."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory

from defect_rank import assemble, normalize
from relay_debt import debt_orbit
from relay_noncrossing import compile_program
from survivors import macro
from verify import numbered_rows
from zero_change_kernel import cyclic_components
from zero_suffix import DRIVE, cap_prefix_width


HERE = Path(__file__).resolve().parent
CERTIFICATE = HERE / "band-240-shared-tail-certificate.json"
REMOVED = (4195586, 5001474, 20972802)


def outside_branch() -> tuple[int, ...]:
    data = json.loads((HERE / "debt-one-kernel-computation.json").read_text())
    nodes = set(data["four_block_25_components"][0])
    mask = (1 << 25) - 1
    edges = {p: tuple(sorted({macro(p | (tail << 25)) & mask for tail in range(16)} & nodes))
             for p in sorted(nodes)}
    recurrent = cyclic_components(edges)
    assert len(recurrent) == 1 and len(recurrent[0]) == 243
    assert set(REMOVED) <= set(recurrent[0])
    return tuple(sorted(set(recurrent[0]) - set(REMOVED)))


def lifted_graph(parent: tuple[int, ...], width: int) -> dict[int, tuple[int, ...]]:
    observed = width + 4
    mask = (1 << observed) - 1
    nodes = {p | (tail << width) for p in parent for tail in range(16)}
    return {p: tuple(sorted({macro(p | (tail << observed)) & mask
                            for tail in range(16)} & nodes)) for p in sorted(nodes)}


def construct(parent: tuple[int, ...], width: int) -> dict:
    if width > 45:
        raise AssertionError("the registered 49-cell graph has an unexcluded cycle")
    edges = lifted_graph(parent, width)
    components = cyclic_components(edges)
    children = [construct(component, width + 4) for component in components]
    bound = len(edges) - sum(map(len, components)) + sum(c["row_bound"] for c in children)
    return {"parent_width": width, "parent": list(parent), "vertices": len(edges),
            "children": children, "row_bound": bound}


def encode(tree: dict) -> bytes:
    parent = tree["parent"]
    return (struct.pack("<II", tree["parent_width"], len(parent))
            + struct.pack(f"<{len(parent)}Q", *parent)
            + struct.pack("<I", len(tree["children"]))
            + b"".join(encode(child) for child in tree["children"]))


def kill_switches(root: tuple[int, ...]) -> list[dict]:
    members = set(root)
    result = []
    for core, shield, blocks in ((9, 1, 22), (138, 0, 3)):
        initial = assemble(shield, core)
        orbit = debt_orbit(core, blocks)
        rows = tuple(sum(bit << j for j, bit in enumerate(row))
                     for t, row in enumerate(numbered_rows(initial, 4 * blocks, DRIVE))
                     if t % 4 == 0)
        assert all(normalize(row) == (shield + d, v) for row, (d, v) in zip(rows, orbit))
        assert all(shield + d in (0, 1) for d, v in orbit)
        for before, after in zip(rows, rows[1:]):
            for width in range(29, 50, 4):
                cone = before & ((1 << (width + 4)) - 1)
                assert macro(cone) & ((1 << width) - 1) == after & ((1 << width) - 1)
        if core == 9:
            assert [(orbit[k][0], orbit[k + 1][0]) for k in (6, 21)] == [(-1, 0)] * 2
        else:
            assert rows == (138, 2050, 35234, 539146)
            assert tuple(cap_prefix_width(row) for row in rows) == (None, None, None, 14)
        result.append({"core": core, "initial_relays": shield,
                       "initial_physical_prefix": initial & ((1 << 25) - 1),
                       "class_membership_rows": [k for k, row in enumerate(rows)
                                                 if row & ((1 << 25) - 1) in members]})
    return result


def verify(tree: dict, checker: Path, include_three: bool = False) -> dict:
    root = outside_branch()
    if include_three:
        root = tuple(sorted((*root, *REMOVED)))
    assert tree["parent_width"] == 25 and tree["parent"] == list(root)
    run = subprocess.run([str(checker)], input=encode(tree), capture_output=True)
    if run.returncode:
        raise AssertionError(run.stderr.decode().strip())
    checked = json.loads(run.stdout)
    assert checked["row_bound"] == tree["row_bound"]
    if not include_three:
        assert checked["row_bound"] == 38745
    return {**checked, "kill_switches": kill_switches(root),
            "root_words": len(root),
            "scope": f"No infinite complete G history stays in the physical {len(root)}-class. "
                     "Inclusion is actual shared-tail history implies a certified graph path. "
                     "Other band histories and (60) are not discharged."}


def main() -> None:
    tree = construct(outside_branch(), 25)
    with TemporaryDirectory(prefix="rule30-band-240-") as directory:
        checker = Path(directory) / "checker"
        compiler = compile_program("check_band_240_shared_tail.c", checker)
        report = verify(tree, checker)
        expanded = construct(tuple(sorted((*outside_branch(), *REMOVED))), 25)
        expanded_report = verify(expanded, checker, include_three=True)
    CERTIFICATE.write_text(json.dumps(tree, indent=2) + "\n")
    report["compiler"] = compiler
    report["certificate_sha256"] = hashlib.sha256(CERTIFICATE.read_bytes()).hexdigest()
    report["sha256"] = {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                        for name in ("band_240_shared_tail.py", "check_band_240_shared_tail.c",
                                     "debt-one-kernel-computation.json")}
    (HERE / "band-240-shared-tail-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    (HERE / "band-243-shared-tail-certificate.json").write_text(json.dumps(expanded, indent=2) + "\n")
    (HERE / "band-243-shared-tail-verification.json").write_text(json.dumps(expanded_report, indent=2) + "\n")
    print(json.dumps(report))
    print(json.dumps(expanded_report))


if __name__ == "__main__":
    main()
