"""Singleton-index obstructions to fixed low-class nilpotent digit actions.

No family of initial rows or large index census is used. Literal Rule30
singleton queries at22 and25 are checked by independent set and bit-row
engines. Class-three witnesses use the same independent engines; a class-four
extension is separately marked as supported by existing archives. Universal
group identities use commutators and the lower central series; finite D8
checks are independent concrete controls.
"""
from __future__ import annotations

import hashlib
from itertools import product
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from center_column import center_column


def singleton_bit(n, rule):
    cells = {0}
    for t in range(n):
        following = set()
        for x in range(-t-1, t+2):
            neighborhood = 4*(x-1 in cells)+2*(x in cells)+(x+1 in cells)
            if (rule >> neighborhood) & 1:
                following.add(x)
        cells = following
    return int(0 in cells)


def signature(word):
    counts = {str(bit): word.count(str(bit)) for bit in (0, 1)}
    pairs = {a+b: sum(word[i] == a and word[j] == b
                      for i in range(len(word)) for j in range(i+1, len(word)))
             for a, b in product("01", repeat=2)}
    return {"length": len(word), "letter_counts": counts,
            "scattered_pair_counts": pairs}


def multiply(x, y):
    """D8 element r^i s^j, with r^4=s^2=1 and srs=r^-1."""
    i, j = x
    k, ell = y
    return ((i+(-1 if j else 1)*k) % 4, j ^ ell)


def evaluate(word, zero, one):
    result = (0, 0)
    for digit in word:
        result = multiply(result, one if digit == "1" else zero)
    return result


def positive_words(k):
    first, second = "0", "1"
    for _ in range(k):
        first, second = first+second, second+first
    return first, second


def file_digest(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while block := handle.read(1024*1024):
            digest.update(block)
    return digest.hexdigest()


def cached_class_four():
    """Read the two existing archives only; never generate this long prefix."""
    directory = HERE.parent/"overnight-arms/frontier_attack/a20_deep_simulation"
    archives = [(HERE.parent/"rule30-subword-extended/rule30_center_8388608.bin", 0, "lsb"),
                (directory/"ref/wdr_billion.bin", 239, "msb")]
    if any(not path.exists() for path, _, _ in archives):
        return {"cache_supported_exclusion_available": False,
                "reason": "A required existing archive is unavailable; no replacement generation performed"}
    pair = [int("1"+word, 2) for word in positive_words(4)]
    assert pair == [92566, 104041]
    want = center_column(64)
    records = []
    for path, expected_offset, expected_order in archives:
        with path.open("rb") as handle:
            header = handle.read(700 if expected_offset else 8)
        hits = []
        for offset in range(len(header)-7):
            for order in ("lsb", "msb"):
                got = bytes((header[offset+i//8] >> (i%8 if order == "lsb" else 7-i%8)) & 1
                            for i in range(64))
                if got == want:
                    hits.append((offset, order))
        assert hits == [(expected_offset, expected_order)], (path, hits)
        observations = []
        for n in pair:
            position = expected_offset+n//8
            with path.open("rb") as handle:
                handle.seek(position)
                byte = handle.read(1)[0]
            shift = n%8 if expected_order == "lsb" else 7-n%8
            observations.append({"time": n, "file_byte_offset": position,
                                 "stored_byte": byte, "bit_shift": shift,
                                 "center_bit": (byte >> shift) & 1})
        sha = file_digest(path)
        if expected_offset:
            expected = path.with_suffix(path.suffix+".sha256").read_text().split()[0]
            assert sha == expected, "Official cached container differs from its stored digest"
        assert [row["center_bit"] for row in observations] == [0, 1]
        records.append({"path": str(path.resolve()), "bytes": path.stat().st_size,
                        "sha256": sha, "payload_offset": expected_offset,
                        "bit_order": expected_order, "unique_64_bit_alignment_verified": True,
                        "observations": observations})
    prior = directory/"crosscheck_wdr_final.json"
    prior_record = json.loads(prior.read_text())
    assert prior_record["all_match"] and prior_record["payload_offset"] == 239 and prior_record["payload_order"] == "msb"
    return {"cache_supported_exclusion_available": True, "nilpotency_class": 4,
            "indices": pair, "center_bits": [0, 1], "archives": records,
            "prior_validation": {"path": str(prior.resolve()), "sha256": file_digest(prior),
                                 "comparisons": prior_record["comparisons"]},
            "validation_scope": "Two previously generated archives agree. Container hashes, alignment, and selected bytes checked now; Rule30 evolution through these times was NOT recomputed."}


def audit():
    started = time.monotonic()
    first, second = 22, 25
    w, v = format(first, "b"), format(second, "b")
    assert (w, v) == ("10110", "11001")
    assert signature(w) == signature(v)
    assert signature(w[1:]) == signature(v[1:])
    direct = [singleton_bit(n, 30) for n in (first, second)]
    packed = center_column(second+1)
    assert direct == [packed[first], packed[second]] == [1, 0]
    elements = list(product(range(4), range(2)))
    identity = (0, 0)
    inverses = {}
    for element in elements:
        candidates = [other for other in elements
                      if multiply(element, other) == multiply(other, element) == identity]
        assert len(candidates) == 1
        inverses[element] = candidates[0]
    commutators = set()
    for x, y in product(elements, repeat=2):
        comm = multiply(multiply(multiply(inverses[x], inverses[y]), x), y)
        commutators.add(comm)
        assert all(multiply(comm, z) == multiply(z, comm) for z in elements)
        assert evaluate(w, x, y) == evaluate(v, x, y)
        assert evaluate(w[::-1], x, y) == evaluate(v[::-1], x, y)
        assert evaluate(w[1:], x, y) == evaluate(v[1:], x, y)
    assert commutators == {(0, 0), (2, 0)}
    controls = []
    for rule, expected in ((90, (0, 0)), (150, (1, 1))):
        values = tuple(singleton_bit(n, rule) for n in (first, second))
        assert values == expected
        controls.append({"rule": rule, "values": values,
                         "this_witness_does_not_exclude_its_digit_predictor": True})
    u3, v3 = positive_words(3)
    assert (u3, v3) == ("01101001", "10010110")
    third_pair = [int("10"+word, 2) for word in (u3, v3)]
    assert third_pair == [617, 662]
    third_bits = [singleton_bit(n, 30) for n in third_pair]
    packed_third = center_column(max(third_pair)+1)
    assert third_bits == [packed_third[n] for n in third_pair] == [1, 0]
    failed_pair = [int("1"+word, 2) for word in (u3, v3)]
    assert failed_pair == [361, 406] and [packed_third[n] for n in failed_pair] == [0, 0]
    class_four = cached_class_four()
    source_paths = (Path(__file__), HERE/"center_column.py")
    return {"singleton_queries": [{"time": n, "binary_index": format(n, "b"),
                                     "center_bit": b}
                                    for n, b in zip((first, second), direct)],
            "common_full_index_signature": signature(w),
            "common_signature_after_fixed_leading_one": signature(w[1:]),
            "generic_word_identity": "A B^2 A = B A^2 B whenever [B,A] is central",
            "collection_normal_form_of_both_full_words": "A^2 B^3 [B,A]^4, with BA=AB[B,A]",
            "class_scope": "Two fixed invertible digit actions with central commutator, on any finite or infinite state set; arbitrary initial state and decoder depending on binary length are allowed. The decoder may not reread the full index.",
            "D8_checks": {"ordered_generator_pairs": 64,
                          "full_forward_reverse_and_leading_digit_removed_identities": 192,
                          "central_commutators": sorted(commutators)},
            "linear_rule_controls": controls,
            "all_k_positive_word_identity": {"recursion": "u0=0,v0=1; u_(k+1)=u_kv_k, v_(k+1)=v_ku_k",
                                              "proved_group_identity": "u_k v_k^-1 belongs to gamma_(k+1) of the group generated by the digit actions",
                                              "induction_step": "For d=u_kv_k^-1, u_(k+1)v_(k+1)^-1=d v_k d^-1 v_k^-1, lying in [gamma_(k+1),G]",
                                              "consequence": "u_k=v_k in every nilpotent group of class<=k; common index prefixes/suffixes preserve equality",
                                              "finite_word_controls": [{"k": k, "u": positive_words(k)[0], "v": positive_words(k)[1]} for k in range(5)]},
            "class_three_independently_recomputed": {"indices": third_pair, "center_bits": third_bits,
                                                      "common_binary_prefix": "10", "u3": u3, "v3": v3,
                                                      "literal_set_and_bitrow_engines_agree": True,
                                                      "first_tested_common_prefix_1_did_not_separate": {"indices": failed_pair, "center_bits": [0, 0]}},
            "class_four_cache_supported": class_four,
            "proved_with_recomputed_singleton_witnesses": "No fixed digit-action predictor whose generated group is nilpotent of class<=3 computes every singleton Rule30 center query.",
            "not_proved": "No all-k Rule30 separation, unrestricted runtime, space, circuit, automaticity, or period-two lower bound. Class4 uses existing cached data rather than a fresh evolution certificate.",
            "source_sha256": {str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest()
                              for p in source_paths}, "seconds": time.monotonic()-started}


if __name__ == "__main__":
    result = audit()
    (HERE/"p3-digit-action-obstruction.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"queries": result["singleton_queries"],
                      "nilpotency_class_excluded_with_recomputed_witnesses": 3,
                      "class_four_cache_supported": result["class_four_cache_supported"]["cache_supported_exclusion_available"],
                      "D8_generator_pairs": 64, "seconds": result["seconds"]}), flush=True)
