"""Deduplicate the manuscript's retained word lists; no SAT or proof replay.

The bundled snapshot supports standalone ancillary checks. To compare it with
the original receipts and compressed traces, pass --check-sources REPOSITORY.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
SNAPSHOT = HERE / "exclusion-census.json"
THRESHOLDS = {1: 11, 2: 10, 3: 21, 4: 10, 5: 19, 6: 19, 7: 21, 8: 19}


def canonical(word: str) -> str:
    if not isinstance(word, str) or set(word) != {"0", "1"}:
        raise ValueError("a word must contain both binary symbols")
    for length in range(1, len(word) + 1):
        if len(word) % length == 0 and word[:length] * (len(word) // length) == word:
            word = word[:length]
            break
    return min(word[k:] + word[:k] for k in range(len(word)))


def single_run(a: int, b: int) -> str:
    return canonical("1" * a + "0" * b)


def baseline_groups() -> dict[str, list[str]]:
    exact = {(2, b) for b in range(8, 22)} | {(1, b) for b in range(10, 16)} | {(4, 12), (8, 16)}
    refuted = ({(1, 7)} | {(1, b) for b in range(16, 22)}
               | {(3, 16)} | {(3, b) for b in range(18, 22)}
               | {(4, 7), (4, 9), (4, 10), (4, 11)} | {(4, b) for b in range(13, 22)}
               | {(5, b) for b in range(12, 22)}
               | {(6, b) for b in range(14, 22)}
               | {(7, 12), (7, 13)} | {(7, b) for b in range(15, 22)}
               | {(8, 2)} | {(8, b) for b in range(17, 22)})
    return {
        "exact_one_zero": [canonical("01111111")],
        "exact_single_run": sorted(single_run(a, b) for a, b in exact),
        "rup_single_run": sorted(single_run(a, b) for a, b in refuted),
        "rup_necklaces_to_12": sorted(["00000011", "00000001011", "01011111111",
                                       "000000000101", "010111111111"]),
    }


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def summary(groups: dict[str, list[str]]) -> dict:
    exact = set(groups["exact_one_zero"]) | set(groups["exact_single_run"])
    union = set().union(*(set(words) for words in groups.values()))
    threshold = {(a, b) for a in range(1, 9) for b in range(1, 21) if b >= THRESHOLDS[a]}
    exact_pairs = {(a, b) for a in range(1, 9) for b in range(1, 21)
                   if single_run(a, b) in exact} - threshold
    refuted_pairs = {(a, b) for a in range(1, 9) for b in range(1, 21)
                     if single_run(a, b) in union} - threshold - exact_pairs
    residual = sorted({(a, b) for a in range(1, 9) for b in range(1, 21)}
                      - threshold - exact_pairs - refuted_pairs)
    old_union = set().union(*(set(v) for k, v in groups.items() if not k.startswith("period_")))
    return {
        "group_sizes": {key: len(words) for key, words in groups.items()},
        "unique_explicit_words": len(union),
        "unique_explicit_words_before_period_13": len(old_union),
        "additional_unique_words_period_13_to_17": len(union - old_union),
        "single_run_domain": {"a": [1, 8], "b": [1, 20], "total": 160},
        "single_run_threshold": len(threshold),
        "single_run_exact_additional": len(exact_pairs),
        "single_run_refuted_additional": len(refuted_pairs),
        "single_run_open": len(residual),
        "single_run_open_pairs": [list(pair) for pair in residual],
    }


def validate_snapshot(data: dict) -> None:
    groups = data["groups"]
    expected = set(baseline_groups()) | {"rup_tails"} | {f"period_{period}" for period in range(13, 18)}
    if set(groups) != expected:
        raise ValueError("missing or unexpected census group")
    for key, words in baseline_groups().items():
        if groups[key] != words:
            raise ValueError(f"historical word list changed: {key}")
    for key, words in groups.items():
        if words != sorted(set(words)) or any(canonical(word) != word for word in words):
            raise ValueError(f"noncanonical or duplicate word: {key}")
    if data["summary"] != summary(groups):
        raise ValueError("census summary disagrees with the exact word union")
    if data["scope"] != "receipt and artifact consistency; no new SAT or RUP replay":
        raise ValueError("unexpected evidence scope")
    receipts = {item["period"]: item for item in data["source_receipts"] if "period" in item}
    if set(receipts) != set(range(13, 18)):
        raise ValueError("missing completed-period receipt")
    for period, item in receipts.items():
        if item["words"] != len(groups[f"period_{period}"]):
            raise ValueError("receipt word count disagrees with census")
    traces = data["compressed_trace_manifest"]
    if len(traces) != sum(item["residue_certificates"] for item in receipts.values()):
        raise ValueError("trace manifest count disagrees with receipts")
    if len({item["path"] for item in traces}) != len(traces):
        raise ValueError("duplicate compressed trace")
    for item in traces + data["source_receipts"]:
        if len(item["sha256"]) != 64 or set(item["sha256"]) - set("0123456789abcdef"):
            raise ValueError("malformed artifact hash")


def load_snapshot() -> dict:
    data = json.loads(SNAPSHOT.read_text())
    validate_snapshot(data)
    return data


def build_snapshot(repo: Path) -> dict:
    groups = baseline_groups()
    receipts = []
    tail_path = "experiments/rule30/tail-capture-families/new-necklaces.json"
    tail = json.loads((repo / tail_path).read_text())
    groups["rup_tails"] = sorted({canonical("1" * length + suffix)
                                  for suffix, lengths in tail["families"].items()
                                  for length in lengths})
    if len(groups["rup_tails"]) != tail["new_necklaces"]:
        raise ValueError("tail-family count disagrees with its word list")
    receipts.append({"path": tail_path, "sha256": sha(repo / tail_path),
                     "words": len(groups["rup_tails"])})
    old_sources = [
        "experiments/rule30/driven-halfline-settling/cone-sat-stage-b.json",
        "experiments/rule30/two-sided-pin-sieve/cones.json",
        "experiments/rule30/tail-capture-families/tails.jsonl",
    ]
    stage_b = json.loads((repo / old_sources[0]).read_text())["stage_b"]
    single_words = {canonical(item["rotation"]) for item in stage_b.values()
                    if item["verdict"] == "CLOSED"}
    cones = json.loads((repo / old_sources[1]).read_text())
    necklace_words = {canonical(word) for word in cones["summary"]["fully_forced"]}
    tail_words = {canonical(item["w"]) for line in (repo / old_sources[2]).read_text().splitlines()
                  if (item := json.loads(line))["closed"]}
    if single_words != set(groups["rup_single_run"]) or necklace_words != set(groups["rup_necklaces_to_12"]):
        raise ValueError("historical finite word lists disagree with their source sweeps")
    if not set(groups["rup_tails"]) <= tail_words:
        raise ValueError("a listed tail word lacks a closed source record")
    for relative in old_sources:
        receipts.append({"path": relative, "sha256": sha(repo / relative)})
    old_check = "experiments/rule30/solver-closure-certificates/verification.json"
    old_receipt = json.loads((repo / old_check).read_text())
    if old_receipt["status"] != "pass" or not all(item["rejected"] for item in old_receipt["negative_controls"]):
        raise ValueError("original replay receipt does not pass")
    for relative, key in [
        ("experiments/rule30/long-zero-basin-entry/verify_entry.py", "checker_sha256"),
        ("experiments/rule30/solver-closure-certificates/verify.py", "verify_sha256"),
    ]:
        if sha(repo / relative) != old_receipt[key]:
            raise ValueError(f"original replay checker changed: {relative}")
    receipts.append({"path": old_check, "sha256": sha(repo / old_check),
                     "recorded_words": old_receipt["words"],
                     "recorded_residue_certificates": old_receipt["residue_certificates"]})
    trace_manifest = []
    for period in range(13, 18):
        directory = "necklace-period13" if period == 13 else "necklace-periods-14-16"
        filename = "certify.json" if period == 13 else f"certify-{period}.json"
        relative = f"experiments/rule30/{directory}/{filename}"
        receipt = json.loads((repo / relative).read_text())
        if receipt["status"] != "pass" or set(receipt["excluded"]) != set(receipt["words"]):
            raise ValueError(f"incomplete receipt: {relative}")
        residues = 0
        for word, item in receipt["words"].items():
            if canonical(word) != word or len(word) != period:
                raise ValueError(f"unexpected period or phase in {relative}")
            zeros = {str(i) for i, bit in enumerate(word) if bit == "0"}
            if set(item["certificates"]) != zeros or set(item["replayed_RUP_additions"]) != zeros:
                raise ValueError(f"incomplete residue coverage: {word}")
            if not item["route_b"]["ok"]:
                raise ValueError(f"failed recorded left-column control: {word}")
            controls = item["negative_controls"]
            if {control["control"] for control in controls} != {"rule 90", "flipped value", "empty clause removed"}:
                raise ValueError(f"missing negative control: {word}")
            if not all(control["rejected"] for control in controls):
                raise ValueError(f"accepted negative control: {word}")
            for residue, (depth, value) in item["certificates"].items():
                if type(depth) is not int or depth < 0 or depth % period != int(residue) or type(value) is not int or value not in (0, 1):
                    raise ValueError(f"bad forced-depth descriptor: {word}/{residue}")
                if type(item["replayed_RUP_additions"][residue]) is not int or item["replayed_RUP_additions"][residue] < 1:
                    raise ValueError(f"missing recorded replay: {word}/{residue}")
                trace = f"experiments/rule30/{directory}/certificates/{word}/r{residue}.drup.gz"
                trace_manifest.append({"path": trace, "sha256": sha(repo / trace)})
            residues += len(zeros)
        groups[f"period_{period}"] = sorted(receipt["words"])
        receipts.append({"path": relative, "sha256": sha(repo / relative),
                         "period": period, "words": len(receipt["words"]),
                         "residue_certificates": residues,
                         "producer_reported_new": len(receipt["new_exclusions"]),
                         "recorded_RUP_additions": sum(sum(item["replayed_RUP_additions"].values()) for item in receipt["words"].values())})
    data = {"date": "2026-10-18", "scope": "receipt and artifact consistency; no new SAT or RUP replay",
            "groups": groups, "summary": summary(groups), "source_receipts": receipts,
            "compressed_trace_manifest": trace_manifest}
    validate_snapshot(data)
    return data


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", type=Path, metavar="REPOSITORY")
    parser.add_argument("--check-sources", type=Path, metavar="REPOSITORY")
    args = parser.parse_args()
    if args.refresh and args.check_sources:
        parser.error("choose refresh or check-sources")
    if args.refresh:
        data = build_snapshot(args.refresh.resolve())
        SNAPSHOT.write_text(json.dumps(data, indent=2) + "\n")
    else:
        data = load_snapshot()
        if args.check_sources and build_snapshot(args.check_sources.resolve()) != data:
            raise ValueError("bundled census differs from the original receipts or traces")
    print(json.dumps(data["summary"], indent=2))


if __name__ == "__main__":
    main()
