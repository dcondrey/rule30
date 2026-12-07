"""Independently check the full outer rank and exact head-pair table."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory

from relay_noncrossing import compile_program
from zero_change_kernel import ZERO_CHANGE_BOUND
from zero_double_pairs import CERTIFICATE, verify_local
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent
LIMIT = 1 << 18


def pack_outer(certificate: dict) -> bytes:
    component = certificate["positive_component"]
    assert len(component) == len(set(component)) == 8
    assert all(type(p) is int and 0 <= p < LIMIT for p in component)
    values = certificate["outer_rank"]
    assert len(values) == 63248
    assert [p for p, _ in values] == sorted({p for p, _ in values})
    table = [0] * LIMIT
    for p, value in values:
        assert type(p) is int and 0 <= p < LIMIT
        assert type(value) is int and 1 <= value <= 63248
        table[p] = value
    return (struct.pack("<15I", *sorted(cap_states()))
            + struct.pack("<8I", *component)
            + struct.pack(f"<{LIMIT}I", *table))


def verify(certificate: dict | None = None, checker: Path | None = None) -> dict:
    if certificate is None:
        certificate = json.loads(CERTIFICATE.read_text())
    local = verify_local(certificate)
    assert local["positive_pair_components"] == 0
    payload = pack_outer(certificate)
    if checker is None:
        with TemporaryDirectory(prefix="rule30-zero-double-check-") as directory:
            executable = Path(directory) / "checker"
            compile_program("check_zero_double_outer.c", executable)
            run = subprocess.run([str(executable)], input=payload, capture_output=True)
    else:
        run = subprocess.run([str(checker)], input=payload, capture_output=True)
    if run.returncode:
        raise AssertionError(run.stderr.decode().strip())
    outer = json.loads(run.stdout)
    assert outer["status"] == "passed"
    assert outer["maximum_outer_rank"] == certificate["maximum_outer_rank"]
    maximum_pair = certificate["maximum_pair_rank"]
    maximum_head = ((maximum_pair + 2) * outer["maximum_outer_rank"]
                    + maximum_pair + 1)
    return {"substance": "certified finite computation", "pair": local, "outer": outer,
            "maximum_pair_rank": maximum_pair, "maximum_head_potential": maximum_head,
            "zero_change_bound": ZERO_CHANGE_BOUND,
            "unit_wait_addend": 3 * maximum_head + 1,
            "certificate_sha256": hashlib.sha256(CERTIFICATE.read_bytes()).hexdigest()}


if __name__ == "__main__":
    report = verify()
    (HERE / "zero-double-termination-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))
