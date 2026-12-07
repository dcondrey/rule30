"""Extract cores from the 24 existing finite right-cone refutations.

Registration: test literal translated-template sharing, not all-period coverage.
An UNSAT assumption core kills every trace matching its specified samples.
The normalized mask is an EVENTUAL forbidden pattern, after its recorded burn-in:
an occurrence starting at sample j>=b yields this cone with origin j-b, an even
time shift within the alternating drive. Removing the burn-in is NOT valid for
a fresh-onset cone. Different normalized cores kill the identical-selected-
template hypothesis only; MUSes are nonunique. No higher-period enumeration.

Core A is backward support of checked RUP conflict explanations. Core B is a
deletion-minimal set of rho units relative to ALL original transition clauses;
it is not claimed minimum and depends on deletion order. Every single deletion
from B has an actual initial-row witness replayed by frozen numeric_rho.
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import sys
import time
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
RUNG2 = HERE.parent / "ladder-rung2"
TRACE = HERE.parent / "p1-period2-invariant"
sys.path.insert(0, str(TRACE))

from pysat.solvers import Glucose3
from right_trace_forbidden import numeric_rho
from verify_drup import (
    RupDatabase,
    canonical,
    check_proof,
    parse_dimacs,
    parse_proof_line,
)


class ExplainedRup(RupDatabase):
    """Frozen checker's watched-literal method, extended with reason tracing.

    As in the existing checker, deletion lines retain proved lemmas. A returned
    dependency set suffices for this RUP inference, including only clauses
    reached backward from the actual unit-propagation conflict.
    """

    def explain(self, candidate):
        assignment = {}
        reason = {}
        queue = []

        def value(literal):
            current = assignment.get(abs(literal))
            return None if current is None else current == (literal > 0)

        def assign(literal, cid=None):
            variable = abs(literal)
            wanted = literal > 0
            if variable in assignment:
                return assignment[variable] == wanted
            assignment[variable] = wanted
            reason[variable] = cid
            queue.append(literal)
            return True

        def explain_conflict(cid):
            pending = [cid]
            used = set()
            while pending:
                current = pending.pop()
                if current in used:
                    continue
                used.add(current)
                for literal in self.clauses[current]:
                    # In a reason clause, skip its propagated true literal.
                    if value(literal) is False:
                        cause = reason[abs(literal)]
                        if cause is not None:
                            pending.append(cause)
            return used

        for literal in candidate:
            if not assign(-literal):
                return set()
        for cid in self.by_clause.get((), []):
            if self.active[cid]:
                return {cid}
        for cid in sorted(self.units):
            if self.active[cid] and not assign(self.clauses[cid][0], cid):
                return explain_conflict(cid)
        cursor = 0
        while cursor < len(queue):
            made_false = -queue[cursor]
            cursor += 1
            for cid in tuple(self.watchers.get(made_false, ())):
                if not self.active[cid]:
                    continue
                clause = self.clauses[cid]
                positions = self.watched[cid]
                if len(positions) == 1:
                    if value(clause[0]) is False:
                        return explain_conflict(cid)
                    continue
                if clause[positions[0]] == made_false:
                    false_slot, other_slot = 0, 1
                elif clause[positions[1]] == made_false:
                    false_slot, other_slot = 1, 0
                else:
                    continue
                other_pos = positions[other_slot]
                other_lit = clause[other_pos]
                if value(other_lit) is True:
                    continue
                replacement = next((pos for pos, literal in enumerate(clause)
                                    if pos != other_pos and value(literal) is not False), None)
                if replacement is not None:
                    positions[false_slot] = replacement
                    self.watchers[made_false].discard(cid)
                    self.watchers[clause[replacement]].add(cid)
                    continue
                if value(other_lit) is False:
                    return explain_conflict(cid)
                if not assign(other_lit, cid):
                    return explain_conflict(cid)
        return None


def clause_metadata(word, clauses):
    """Recover and verify every source clause's space-time/truth-table label."""
    width = 2 * len(word) - 1
    count = width
    row = list(range(1, width + 1))
    metadata = []
    for t in range(width):
        if t % 2 == 0:
            clause = [row[0] if word[t // 2] == "1" else -row[0]]
            assert canonical(clause) == clauses[len(metadata)]
            metadata.append({"kind": "rho", "sample": t // 2, "t": t, "x": 1})
        following = list(range(count + 1, count + len(row)))
        count += len(following)
        for x, output in enumerate(following):
            inputs = ([row[x - 1]] if x else []) + [row[x], row[x + 1]]
            for bits in itertools.product((0, 1), repeat=len(inputs)):
                left, center, right = bits if x else (t % 2, *bits)
                wanted = left ^ (center | right)
                clause = [-v if b else v for v, b in zip(inputs, bits)]
                clause.append(output if wanted else -output)
                assert canonical(clause) == clauses[len(metadata)]
                metadata.append({"kind": "transition", "t": t, "x": x + 1,
                                 "input": f"{left}{center}{right}", "output": wanted,
                                 "boundary": x == 0,
                                 "or_vs_xor_sensitive": center == right == 1,
                                 "rule30_vs_rule90_sensitive": center == 1 and right == 0})
        row = following
    assert len(metadata) == len(clauses)
    return metadata


def explained_support(clauses, proof_lines):
    database = ExplainedRup(clauses)
    dependencies = {}
    empty_id = None
    checked = deleted = 0
    for line_number, raw in enumerate(proof_lines, 1):
        parsed = parse_proof_line(raw)
        if parsed is None:
            continue
        deletion, clause = parsed
        if deletion:
            deleted += 1
            continue
        support = database.explain(clause)
        assert support is not None, (line_number, clause)
        cid = database.add(clause)
        dependencies[cid] = support
        checked += 1
        if not clause:
            empty_id = cid
    assert empty_id is not None
    needed = {empty_id}
    pending = [empty_id]
    while pending:
        cid = pending.pop()
        for dependency in dependencies.get(cid, ()):
            if dependency not in needed:
                needed.add(dependency)
                pending.append(dependency)
    original = sorted(cid for cid in needed if cid < len(clauses))
    # A second implementation (SAT search) checks the extracted base support.
    with Glucose3(bootstrap_with=[clauses[cid] for cid in original]) as solver:
        assert not solver.solve()
    return {"checked_additions": checked, "retained_deletions": deleted,
            "used_additions": len(needed) - len(original),
            "original_clause_ids_zero_based": original,
            "independently_unsat": True}


def minimal_assumptions(word, clauses, metadata):
    unit_ids = [i for i, info in enumerate(metadata) if info["kind"] == "rho"]
    transitions = [clause for clause in clauses if len(clause) > 1]
    assumptions = [clauses[cid][0] for cid in unit_ids]
    with Glucose3(bootstrap_with=transitions) as solver:
        up_ok, propagated = solver.propagate(assumptions=assumptions)
        assert not solver.solve(assumptions=assumptions)
        core = list(range(len(assumptions)))
        deletion_tests = []
        for index in list(core):
            trial = [i for i in core if i != index]
            sat = solver.solve(assumptions=[assumptions[i] for i in trial])
            deletion_tests.append({"removed": index, "sat": sat})
            if not sat:
                core = trial
        assert not solver.solve(assumptions=[assumptions[i] for i in core])
        witnesses = []
        for index in core:
            trial = [i for i in core if i != index]
            assert solver.solve(assumptions=[assumptions[i] for i in trial])
            positive = {literal for literal in solver.get_model() if literal > 0}
            initial = "".join("1" if variable in positive else "0"
                              for variable in range(1, 2 * len(word)))
            seed = sum(int(bit) << i for i, bit in enumerate(initial))
            observed = numeric_rho(seed, len(word))
            assert all(observed[i] == word[i] for i in trial)
            assert observed[index] != word[index]
            witnesses.append({"removed_sample": index, "initial_row": initial,
                              "observed_rho": observed, "numeric_rho_verified": True})
    mask = "".join(bit if i in core else "?" for i, bit in enumerate(word))
    return {"deletion_order": "ascending original rho sample; full initial set",
            "minimal_not_minimum": True, "sample_indices_zero_based": core,
            "original_clause_ids_zero_based": [unit_ids[i] for i in core],
            "mask": mask, "normalized_mask": mask[min(core):max(core)+1],
            "span": [min(core), max(core)], "span_length": max(core) - min(core) + 1,
            "unit_propagation_alone_unsat": not up_ok,
            "unit_propagated_literals": len(propagated),
            "deletion_tests": deletion_tests,
            "all_single_deletion_witnesses": witnesses,
            "unsat_verified": True, "deletion_minimal_verified": True}


def summarize_support(support, metadata):
    infos = [metadata[i] for i in support["original_clause_ids_zero_based"]]
    transitions = [info for info in infos if info["kind"] == "transition"]
    samples = [info["sample"] for info in infos if info["kind"] == "rho"]
    return {"rho_samples": samples, "transition_clauses": len(transitions),
            "transition_t_span": [min(x["t"] for x in transitions), max(x["t"] for x in transitions)],
            "transition_x_span": [min(x["x"] for x in transitions), max(x["x"] for x in transitions)],
            "boundary_transition_clauses": sum(x["boundary"] for x in transitions),
            "truth_table_input_histogram": dict(sorted(Counter(x["input"] for x in transitions).items())),
            "or_vs_xor_sensitive_clauses": sum(x["or_vs_xor_sensitive"] for x in transitions),
            "rule30_vs_rule90_sensitive_clauses": sum(x["rule30_vs_rule90_sensitive"] for x in transitions)}


def certify_selected_core(record, clauses, minimal):
    selected_units = set(minimal["original_clause_ids_zero_based"])
    selected = [clause for cid, clause in enumerate(clauses)
                if len(clause) > 1 or cid in selected_units]
    with Glucose3(bootstrap_with=selected, with_proof=True) as solver:
        assert not solver.solve()
        proof = solver.get_proof()
    checked = check_proof(selected, proof)
    directory = HERE / "core-certificates"
    directory.mkdir(exist_ok=True)
    stem = f"h{record['h']}-{record['rho']}"
    cnf = directory / f"{stem}.cnf"
    drup = directory / f"{stem}.drup"
    variables = max(abs(lit) for clause in clauses for lit in clause)
    cnf.write_text(f"p cnf {variables} {len(selected)}\n" +
                   "".join(" ".join(map(str, clause)) + " 0\n" for clause in selected))
    drup.write_text("\n".join(proof) + "\n")
    # Round-trip persisted text, and replay it with the frozen proof checker.
    persisted = parse_dimacs(cnf)
    assert persisted == selected
    assert check_proof(persisted, drup.read_text().splitlines()) == checked
    return {"cnf": str(cnf.relative_to(HERE)), "drup": str(drup.relative_to(HERE)),
            "cnf_sha256": hashlib.sha256(cnf.read_bytes()).hexdigest(),
            "drup_sha256": hashlib.sha256(drup.read_bytes()).hexdigest(),
            "variables": variables, "clauses": len(selected),
            "proof_check": checked, "persisted_proof_rechecked": True}


def process(record):
    started = time.monotonic()
    cert = record["certificate"]
    cnf = RUNG2 / cert["cnf"]
    drup = RUNG2 / cert["drup"]
    for path, field in ((cnf, "cnf_sha256"), (drup, "drup_sha256")):
        assert hashlib.sha256(path.read_bytes()).hexdigest() == cert[field]
    word = record["forbidden_prefix"]
    clauses = parse_dimacs(cnf)
    metadata = clause_metadata(word, clauses)
    minimal = minimal_assumptions(word, clauses, metadata)
    minimal_seconds = time.monotonic() - started
    minimal["certificate"] = certify_selected_core(record, clauses, minimal)
    support = explained_support(clauses, drup.read_text().splitlines())
    support.update(summarize_support(support, metadata))
    return {"h": record["h"], "rho": record["rho"], "forbidden_prefix": word,
            "prefix_length": len(word), "source_cnf": str(cnf.relative_to(HERE.parent)),
            "source_drup": str(drup.relative_to(HERE.parent)),
            "cnf_sha256": cert["cnf_sha256"], "drup_sha256": cert["drup_sha256"],
            "minimal_rho_assumptions": minimal, "drup_backward_support": support,
            "timing_seconds": {"assumptions": minimal_seconds,
                               "total": time.monotonic() - started}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rho", help="Pilot: process only this existing necklace")
    parser.add_argument("--output", type=Path, default=HERE / "core-results.json")
    args = parser.parse_args()
    source = RUNG2 / "periodic-neighbor-results.json"
    data = json.loads(source.read_text())
    records = [r for r in data["candidates"] if args.rho is None or r["rho"] == args.rho]
    assert records
    out = {"scope": "Existing 24 certificates only; no higher-period enumeration",
           "index_convention": "All indices zero based; x is actual right column starting at 1",
           "registration": __doc__,
           "source_results_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
           "records": []}
    for record in records:
        result = process(record)
        out["records"].append(result)
        args.output.write_text(json.dumps(out, indent=2) + "\n")
        print(json.dumps({"h": result["h"], "rho": result["rho"],
                          "prefix": result["prefix_length"],
                          "mask": result["minimal_rho_assumptions"]["mask"],
                          "support_clauses": len(result["drup_backward_support"]["original_clause_ids_zero_based"]),
                          "seconds": result["timing_seconds"]}), flush=True)
    out["summary"] = {
        "records": len(out["records"]),
        "distinct_normalized_selected_masks": len({r["minimal_rho_assumptions"]["normalized_mask"] for r in out["records"]}),
        "all_up_insufficient": all(not r["minimal_rho_assumptions"]["unit_propagation_alone_unsat"] for r in out["records"]),
        "all_support_uses_or_vs_xor_sensitive_clause": all(r["drup_backward_support"]["or_vs_xor_sensitive_clauses"] > 0 for r in out["records"]),
        "checked_drup_additions": sum(r["drup_backward_support"]["checked_additions"] for r in out["records"]),
        "all_deletion_witnesses_forward_replayed": all(w["numeric_rho_verified"] for r in out["records"] for w in r["minimal_rho_assumptions"]["all_single_deletion_witnesses"]),
        "selected_core_drup_additions": sum(r["minimal_rho_assumptions"]["certificate"]["proof_check"]["additions"] for r in out["records"]),
        "selected_core_sample_count_range": [min(len(r["minimal_rho_assumptions"]["sample_indices_zero_based"]) for r in out["records"]), max(len(r["minimal_rho_assumptions"]["sample_indices_zero_based"]) for r in out["records"])],
        "selected_core_span_length_range": [min(r["minimal_rho_assumptions"]["span_length"] for r in out["records"]), max(r["minimal_rho_assumptions"]["span_length"] for r in out["records"])],
        "selected_core_burn_in_range": [min(r["minimal_rho_assumptions"]["span"][0] for r in out["records"]), max(r["minimal_rho_assumptions"]["span"][0] for r in out["records"])],
        "normalized_mask_histogram": dict(sorted(Counter(r["minimal_rho_assumptions"]["normalized_mask"] for r in out["records"]).items())),
    }
    out["script_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    args.output.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out["summary"]), flush=True)


if __name__ == "__main__":
    main()
