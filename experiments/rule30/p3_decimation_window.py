"""Exact singleton witnesses against nonlinear center-window decimation.

This is a bounded validation of three specified collisions, not a new prefix
census. The largest witness time is 4023. Both an independent literal Rule30
truth-table evolution and the maintained integer-row engine recompute it.
The existing cache is read only as an additional provenance control.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from center_column import center_column


def literal_centers(count):
    row = bytes([1])
    answer = bytearray()
    table = tuple((30 >> index) & 1 for index in range(8))
    for t in range(count):
        answer.append(row[t])
        if t+1 < count:
            pad = b"\0\0"+row+b"\0\0"
            row = bytes(table[4*pad[i-1]+2*pad[i]+pad[i+1]]
                        for i in range(1, len(pad)-1))
    return bytes(answer)


def window_query(n, radius, law, base_bits):
    """Conditional construction: evaluate a GIVEN correct decimation law.

    law(b, length(k), k mod4, c[k-radius:k+radius+1]) returns c[2*k+b].
    The routine makes one half-index recursion and retains radius 2*radius.
    It does not discover or verify a purported all-length law.
    """
    threshold = 4*radius+2
    assert len(base_bits) >= threshold+2*radius+1
    calls = 0

    def visit(t):
        nonlocal calls
        calls += 1
        if t <= threshold:
            return [base_bits[j] if j >= 0 else 0
                    for j in range(t-2*radius, t+2*radius+1)]
        half = t//2
        previous = visit(half)
        result = []
        for m in range(t-2*radius, t+2*radius+1):
            k, b = divmod(m, 2)
            start = k-radius-(half-2*radius)
            window = previous[start:start+2*radius+1]
            assert len(window) == 2*radius+1
            result.append(law(b, k.bit_length(), k % 4, window))
        return result

    result = visit(n)
    return result[2*radius], calls


def audit():
    started = time.monotonic()
    count = 4024
    literal = literal_centers(count)
    packed = center_column(count)
    assert literal == packed
    cases = [(4, 200, 244, [0, 1]), (4, 220, 228, [1]),
             (8, 1863, 2011, [0, 1])]
    witnesses = []
    for radius, first, second, failed_branches in cases:
        windows = [literal[n-radius:n+radius+1] for n in (first, second)]
        assert windows[0] == windows[1]
        assert first.bit_length() == second.bit_length()
        assert first % 4 == second % 4
        outputs = [[literal[2*n+b] for b in (0, 1)] for n in (first, second)]
        assert [b for b in (0, 1) if outputs[0][b] != outputs[1][b]] == failed_branches
        witnesses.append({"radius": radius, "half_indices": [first, second],
                          "binary_indices": [format(n, "b") for n in (first, second)],
                          "common_bit_length": first.bit_length(),
                          "common_residue_mod4": first % 4,
                          "common_window": "".join(map(str, windows[0])),
                          "double_index_outputs": outputs,
                          "refuted_branches": failed_branches})
    cache = HERE.parent/"rule30-subword-extended/rule30_center_8388608.bin"
    cached = {"available": cache.exists(), "replacement_generation": False}
    if cache.exists():
        raw = cache.read_bytes()
        decoded = bytes((raw[n//8] >> (n%8)) & 1 for n in range(count))
        assert decoded == literal
        cached.update(path=str(cache.resolve()), sha256=hashlib.sha256(raw).hexdigest(),
                      bit_order="lsb_first", payload_offset=0, compared_bits=count)
    controls = []
    for radius in (0, 1, 4, 8):
        base = bytes(n.bit_count() & 1 for n in range(6*radius+3))
        law = lambda b, length, phase, window: window[radius] ^ b
        for n in (0, 1, 2, 17, 31, 97, 2011, 1000003):
            value, calls = window_query(n, radius, law, base)
            assert value == (n.bit_count() & 1)
            assert calls <= n.bit_length()+1
            controls.append({"radius": radius, "n": n, "answer": value,
                             "one_branch_calls": calls})
    sources = {str(path.relative_to(HERE.parent.parent)):
               hashlib.sha256(path.read_bytes()).hexdigest()
               for path in (Path(__file__), HERE/"center_column.py")}
    return {"schema": "rule30.p3-decimation-window.v1", "sources": sources,
            "scope": "No arbitrary nonlinear law using radius<=8 center windows, index length and index modulo4 can supply either doubling branch on every singleton index. This is not a lower bound for arbitrary summaries or algorithms.",
            "independent_recomputation": {"time_range": [0, count-1],
                                         "engines": ["literal_8_entry_truth_table", "maintained_integer_rows"],
                                         "all_center_bits_agree": True,
                                         "center_bytes_sha256": hashlib.sha256(literal).hexdigest()},
            "witnesses": witnesses, "existing_cache_control": cached,
            "conditional_algorithm_control": {"sequence": "Thue-Morse", "cases": controls},
            "proved_rule30_shortcut": False, "P3_resolved": False,
            "elapsed_seconds": time.monotonic()-started}


if __name__ == "__main__":
    result = audit()
    output = HERE/"p3-decimation-window.json"
    output.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"verified": True, "witnesses": len(result["witnesses"]),
                      "maximum_recomputed_time": 4023,
                      "elapsed_seconds": result["elapsed_seconds"]}))
