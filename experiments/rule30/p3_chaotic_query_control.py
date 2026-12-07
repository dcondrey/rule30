"""Known positive control: exact indexed binary Champernowne digits.

Digits are zero-indexed in bin(1) bin(2) bin(3) ... . No real approximation,
saved prefix, or constant-time unbounded arithmetic is assumed. This is an
expanding-map control, not a Rule30 query algorithm or a new theorem.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import time


def through_block(k: int) -> int:
    """Digits contributed by all positive integers of at most k bits."""
    if k < 0:
        raise ValueError("block length must be nonnegative")
    return (k-1)*(1 << k)+1


def query(n: int) -> dict:
    """Return digit n and its exact integer/block address, with all work paid."""
    if n < 0:
        raise ValueError("digit index must be nonnegative")
    k = 1
    end = through_block(k)
    while n >= end:
        k += 1
        end = through_block(k)
    start = through_block(k-1)
    integer_offset, digit_offset = divmod(n-start, k)
    integer = (1 << (k-1))+integer_offset
    bit = (integer >> (k-1-digit_offset)) & 1
    assert integer.bit_length() == k
    assert 0 <= digit_offset < k
    assert start+integer_offset*k+digit_offset == n
    assert k <= n.bit_length()+1
    assert end.bit_length() <= n.bit_length()+3
    return {"digit": bit, "integer": integer, "integer_bit_length": k,
            "digit_offset_from_left": digit_offset, "loop_iterations": k}


def audit() -> dict:
    started = time.monotonic()
    literal = "".join(format(integer, "b") for integer in range(1, 1024))
    assert len(literal) == through_block(10)
    assert literal[:17] == "11011100101110111"
    for n, expected in enumerate(literal):
        got = query(n)
        assert got["digit"] == int(expected)
        assert format(got["integer"], "b")[got["digit_offset_from_left"]] == expected
    running = 0
    for k in range(33):
        if k:
            running += k*(1 << (k-1))
        assert running == through_block(k)
    boundaries = []
    for k in (1, 2, 3, 7, 16, 64, 257, 1024, 4096):
        # S(k)-1 is the final bit of 2**k-1. S(k) begins bin(2**k).
        checks = [("S(k)-1", through_block(k)-1, 1, (1 << k)-1, k-1),
                  ("S(k)", through_block(k), 1, 1 << k, 0),
                  ("S(k)+1", through_block(k)+1, 0, 1 << k, 1),
                  ("S(k)+k", through_block(k)+k, 0, 1 << k, k),
                  ("S(k)+k+1", through_block(k)+k+1, 1, (1 << k)+1, 0)]
        for expression, n, expected, integer, offset in checks:
            result = query(n)
            assert result["digit"] == expected
            assert result["integer"] == integer
            assert result["digit_offset_from_left"] == offset
            boundaries.append({"k": k, "index_expression": expression,
                               "index_bit_length": n.bit_length(),
                               "index_hex_sha256": hashlib.sha256(format(n, "x").encode()).hexdigest(),
                               "digit": expected,
                               "located_integer_bit_length": result["integer_bit_length"],
                               "digit_offset_from_left": offset,
                               "loop_iterations": result["loop_iterations"]})
    try:
        query(-1)
    except ValueError:
        pass
    else:
        raise AssertionError("negative index accepted")
    return {"schema": "p3.binary-champernowne-query-control.v1",
            "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "status": "Known exact positive control; not a Rule30 result or a new theorem",
            "index_convention": "Zero-indexed in bin(1) bin(2) bin(3) ...",
            "block_end_formula": "S(k)=(k-1)*2^k+1, including S(0)=0",
            "literal_concatenation_checks": len(literal),
            "literal_last_integer": 1023,
            "block_sum_identity_checks": 33,
            "large_boundary_checks": boundaries,
            "invalid_index_checks": 1,
            "bit_complexity_bound": "O(log^3(n+2)) using conservative schoolbook bit arithmetic; all block location and division work included",
            "real_precision_required": "None; only O(log(n+2))-bit integers",
            "normality_used": False, "Rule30_query_algorithm": False,
            "elapsed_seconds": time.monotonic()-started}


if __name__ == "__main__":
    result = audit()
    destination = Path(__file__).with_name("p3-chaotic-query-control.json")
    destination.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"verified": True,
                      "literal_checks": result["literal_concatenation_checks"],
                      "large_boundary_checks": len(result["large_boundary_checks"]),
                      "elapsed_seconds": result["elapsed_seconds"]}))
