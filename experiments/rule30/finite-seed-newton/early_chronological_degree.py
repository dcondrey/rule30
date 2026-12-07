"""Decide every early chronological-degree phase in the registered window."""

from __future__ import annotations

from functools import cache
import hashlib
import json

from pysat.card import CardEnc
from pysat.solvers import Cadical153

from defect_rank import assemble, normalize
from normalized_plateau import certify_static
from one_buffer_head import first_hall_failure
from plateau_unit_row import ENDPOINT, HERE, SHIELD, PlateauEncoding
from raw_parent_reduction import raw_orbit
from support_stop_cylinders import audit_witness
from unit_deletion_signature import analyze, independent
from verify import numbered_rows
from zero_suffix import DRIVE, cap_states, stopping_witness


PREFIX = "early-chronological-degree"
INPUT_WIDTH = 431
LAST_ENDPOINT = 21
LAST_COLUMN = 412
FIXTURES = (33674, 4454, 4386, 138, 518, 546, 3814)


class EarlyDegreeEncoding(PlateauEncoding):
    def __init__(self) -> None:
        self.input_width = INPUT_WIDTH
        self.variables = 0
        self.clauses = []
        self.initial = [self.new() for _ in range(INPUT_WIDTH)]
        self.active = [True] + [self.new() for _ in range(LAST_ENDPOINT)] + [False]
        self.clause(self.active[1])
        for k in range(1, LAST_ENDPOINT + 1):
            self.clause(self.neg(self.active[k]), self.active[k - 1])
        self.selected = [self.conjunction([self.active[k + 1], self.neg(self.active[k + 2])])
                         for k in range(LAST_ENDPOINT)]
        self.clause(self.neg(self.initial[0]))
        self.clause(self.initial[1])
        self.clause(self.neg(self.relay(self.initial, 0)))
        self.world_order = []
        self.fixture_rows = {}
        self.world_units = {}
        self.world_all_units = {}
        self.add_world(None)
        self.active_units = [self.conjunction([self.active[k + 1], unit])
                             for k, unit in enumerate(self.world_all_units[None])]
        for selected, unit in zip(self.selected, self.world_all_units[None]):
            self.clause(self.neg(selected), unit)
        self.add_world(1)

    def add_world(self, removed: int | None, enforce_unit: bool = False) -> None:
        assert removed not in self.world_order and not enforce_unit
        self.world_order.append(removed)
        row = [j % 7 == 1 for j in range(7 * SHIELD)]
        row += [False if j == removed else literal for j, literal in enumerate(self.initial)]
        if removed in (None, 1):
            self.fixture_rows[removed] = [tuple(row)]
        exacts = []
        for time in range(4 * ENDPOINT + 1):
            if time % 4 == 0:
                k = time // 4
                maximum = (len(row) + 5) // 7
                prefixes = [True]
                for layer in range(maximum):
                    prefixes.append(self.conjunction([prefixes[-1], self.relay(row, 7 * layer)]))
                prefixes.append(False)
                exact = [self.conjunction([prefixes[layer], self.neg(prefixes[layer + 1])])
                         for layer in range(maximum + 1)]
                exacts.append(exact)
                if removed is None:
                    self.clause(self.neg(self.active[k]), prefixes[SHIELD])
                    for layer in range(SHIELD, maximum + 1):
                        for cap in sorted(cap_states()):
                            mismatch = [self.neg(self.at(row, 7 * layer + j))
                                        if cap >> j & 1 else self.at(row, 7 * layer + j)
                                        for j in range(14)]
                            self.clause(self.neg(self.active[k]), self.neg(exact[layer]), *mismatch)
            if time == 4 * ENDPOINT:
                break
            successor = []
            for j in range(len(row) + 1):
                inputs = [bool(DRIVE[time % 4]) if j == 0 else row[j - 1],
                          self.at(row, j), self.at(row, j + 1)]
                output = self.new()
                successor.append(output)
                for assignment in range(8):
                    bits = (assignment >> 2, assignment >> 1 & 1, assignment & 1)
                    clause = [self.neg(variable) if bit else variable
                              for variable, bit in zip(inputs, bits)]
                    clause.append(output if 30 >> assignment & 1 else -output)
                    self.clause(*clause)
            row = successor
            if removed in (None, 1):
                self.fixture_rows[removed].append(tuple(row))
        assert len(row) == INPUT_WIDTH + 7 * SHIELD + 4 * ENDPOINT == 680
        units = []
        for k in range(LAST_ENDPOINT):
            before, after = exacts[k:k + 2]
            pairs = [self.conjunction([literal, after[layer + 1]])
                     for layer, literal in enumerate(before) if layer + 1 < len(after)]
            units.append(self.neg(self.conjunction([self.neg(pair) for pair in pairs])))
        self.world_all_units[removed] = units
        pairs = [self.conjunction([selected, unit]) for selected, unit in zip(self.selected, units)]
        self.world_units[removed] = self.neg(self.conjunction([self.neg(pair) for pair in pairs]))


def truth(literal: int | bool, model: set[int]) -> bool:
    return literal if type(literal) is bool else literal in model


def check_fixture(encoding: EarlyDegreeEncoding) -> list[dict]:
    reports = []
    caps = cap_states()
    with Cadical153(bootstrap_with=encoding.clauses) as solver:
        for seed in FIXTURES:
            states = {None: independent(seed, ENDPOINT), 1: independent(seed ^ 2, ENDPOINT)}
            original = states[None]
            for source in range(LAST_ENDPOINT):
                endpoint = source + 1
                if original[endpoint][0] - original[source][0] != 1 or not all(
                        d >= 0 and core & 16383 not in caps for d, core in original[:endpoint + 1]):
                    continue
                assumptions = [literal if seed >> bit & 1 else -literal
                               for bit, literal in enumerate(encoding.initial)]
                assumptions.extend(literal if k <= endpoint else -literal
                                   for k, literal in enumerate(encoding.active)
                                   if type(literal) is int)
                assert solver.solve(assumptions=assumptions), (seed, endpoint)
                model = set(solver.get_model())
                assert [k for k, literal in enumerate(encoding.selected) if truth(literal, model)] == [source]
                compared = {}
                for removed, actual in states.items():
                    expected_units = [actual[k + 1][0] - actual[k][0] == 1
                                      for k in range(LAST_ENDPOINT)]
                    assert expected_units == [truth(literal, model)
                                              for literal in encoding.world_all_units[removed]]
                    assert truth(encoding.world_units[removed], model) == expected_units[source]
                    row = seed if removed is None else seed ^ 2
                    sigma, core = normalize(row)
                    count = 0
                    for time, cells in enumerate(numbered_rows(assemble(SHIELD + sigma, core),
                                                               4 * ENDPOINT, DRIVE)):
                        encoded = sum(int(truth(literal, model)) << j
                                      for j, literal in enumerate(encoding.fixture_rows[removed][time]))
                        expected = sum(bit << j for j, bit in enumerate(cells))
                        assert encoded == expected, (seed, endpoint, removed, time)
                        count += len(cells)
                    compared[str(removed)] = count
                count = sum(original[k + 1][0] - original[k][0] == 1 for k in range(endpoint))
                assert count == sum(truth(literal, model) for literal in encoding.active_units)
                reports.append({"seed": seed, "selected_endpoint": endpoint, "unit_count": count,
                                "numbered_cells_compared": compared})
    assert (138, 1) in {(row["seed"], row["selected_endpoint"]) for row in reports}
    assert (4386, 15) in {(row["seed"], row["selected_endpoint"]) for row in reports}
    return reports


def add_bound(encoding: EarlyDegreeEncoding, edges: list[int]) -> None:
    literals = edges + [encoding.neg(unit) for unit in encoding.active_units]
    assert all(type(literal) is int for literal in literals)
    counter = CardEnc.atmost(literals, bound=LAST_ENDPOINT - 1, top_id=encoding.variables)
    encoding.variables = max(encoding.variables, counter.nv)
    for clause in counter.clauses:
        encoding.clause(*clause)


@cache
def degree_row(seed: int, source: int) -> tuple | None:
    if seed & 3 != 2 or normalize(seed)[0]:
        return None
    states = raw_orbit(seed, source + 1)
    if not all(d >= 0 and core & 16383 not in cap_states() for d, core in states):
        return None
    if states[-1][0] - states[-2][0] != 1:
        return None
    neighbors = []
    for bit in range(seed.bit_length()):
        if seed >> bit & 1:
            altered = raw_orbit(seed ^ (1 << bit), source + 1)
            if altered[-1][0] - altered[-2][0] != 1:
                neighbors.append(bit)
    count = sum(after[0] - before[0] == 1 for before, after in zip(states, states[1:]))
    return count, tuple(neighbors)


def predicate(seed: int, source: int) -> bool:
    row = degree_row(seed, source)
    return row is not None and len(row[1]) < row[0]


def checked_witness(seed: int, source: int, producer: int) -> dict:
    assert predicate(seed, source)
    original = independent(seed, source + 1)
    sources = [k for k in range(source + 1) if original[k + 1][0] - original[k][0] == 1]
    graph = {k: [] for k in sources}
    probes = []
    guard = max(seed.bit_length(), 7,
                *[14 + 7 * d + 4 * k for k, (d, _) in enumerate(original)],
                *[18 + 7 * d + 4 * k for k, (d, _) in enumerate(original[:-1])])
    for bit in range(seed.bit_length()):
        if not seed >> bit & 1:
            continue
        row = seed ^ (1 << bit)
        altered = independent(row, source + 1)
        sigma = normalize(row)[0]
        assert sigma <= 5
        guard = max(guard, 7 * sigma + 7,
                    *[18 + 7 * d + 4 * k for k, (d, _) in enumerate(altered[:-1])])
        for k in sources:
            if altered[k + 1][0] - altered[k][0] != 1:
                graph[k].append(bit)
        probes.append({"removed_bit": bit, "initial_sigma": sigma,
                       "states": [[d, str(core)] for d, core in altered]})
        if bit != 1:
            assert not predicate(row, source)
    failed = next(k for count, k in enumerate(sources, 1) if len(graph[k]) < count)
    full = analyze(seed, 100)
    exit_at = full["first_game_exit"]
    replay = independent(seed, 100 if exit_at is None else exit_at)
    stop = None if exit_at is None else audit_witness(stopping_witness(seed, 100))
    if stop is not None:
        guard = max(guard, stop["initial_guard"])
    return {"substance": "certified finite helper counter; not an infinite escape",
            "producer_seed": str(producer), "minimized_seed": str(seed), "source": source,
            "first_violated_source": failed, "first_violated_inequality": [len(graph[failed]), sources.index(failed) + 1],
            "original_states": [[d, str(core)] for d, core in original],
            "deletion_worlds": probes, "full_neighbor_graph": graph,
            "hall_failure": first_hall_failure(graph), "first_game_exit": exit_at,
            "physical_stop": stop, "historical_guard": guard,
            "states_through_exit_or100": [[d, str(core)] for d, core in replay],
            "minimality": "no normalized head01 nonhead one deletion retains the fixed-source degree violation"}


def main() -> None:
    encoding = EarlyDegreeEncoding()
    fixtures = check_fixture(encoding)
    (HERE / f"{PREFIX}-fixture-verification.json").write_text(json.dumps(fixtures, indent=2) + "\n")
    print(json.dumps({"fixture_count": len(fixtures), "status": "deciding"}), flush=True)
    edges = [encoding.conjunction([encoding.initial[1], encoding.neg(encoding.world_units[1])])]
    add_bound(encoding, edges)
    iteration = 0
    while True:
        iteration += 1
        print(json.dumps({"status": "solving", "iteration": iteration, "worlds": encoding.world_order,
                          "variables": encoding.variables, "clauses": len(encoding.clauses)}), flush=True)
        with Cadical153(bootstrap_with=encoding.clauses) as solver:
            sat = solver.solve()
            model = set(solver.get_model()) if sat else set()
        if not sat:
            formula, proof = HERE / f"{PREFIX}-formula.cnf", HERE / f"{PREFIX}-proof.drat"
            encoding.write_cnf(formula)
            print(json.dumps({"status": "certifying-static", "worlds": encoding.world_order}), flush=True)
            proof.write_text("\n".join(certify_static(encoding)) + "\n")
            result = {"substance": "producer finite UNSAT; independent verification pending",
                      "satisfiable": False, "input_width": INPUT_WIDTH, "horizon": ENDPOINT,
                      "last_selected_endpoint": LAST_ENDPOINT, "world_order": encoding.world_order,
                      "iterations": iteration, "variables": encoding.variables, "clauses": len(encoding.clauses),
                      "formula_sha256": hashlib.sha256(formula.read_bytes()).hexdigest(),
                      "proof_sha256": hashlib.sha256(proof.read_bytes()).hexdigest()}
            (HERE / f"{PREFIX}-decision.json").write_text(json.dumps(result, indent=2) + "\n")
            print(json.dumps(result), flush=True)
            return
        seed = sum(1 << bit for bit, literal in enumerate(encoding.initial) if literal in model)
        selected = [k for k, literal in enumerate(encoding.selected) if truth(literal, model)]
        assert len(selected) == 1
        source = selected[0]
        row = degree_row(seed, source)
        assert row is not None
        for removed in encoding.world_order:
            actual = raw_orbit(seed if removed is None else seed & ~(1 << removed), ENDPOINT)
            beta = [actual[k + 1][0] - actual[k][0] == 1 for k in range(LAST_ENDPOINT)]
            assert beta == [truth(literal, model) for literal in encoding.world_all_units[removed]]
            assert beta[source] == truth(encoding.world_units[removed], model)
        units, neighbors = row
        assert units == sum(truth(literal, model) for literal in encoding.active_units)
        print(json.dumps({"iteration": iteration, "source": source, "candidate_ones": seed.bit_count(),
                          "unit_count": units, "degree": len(neighbors)}), flush=True)
        if len(neighbors) < units:
            producer = seed
            (HERE / f"{PREFIX}-candidate.json").write_text(json.dumps({
                "producer_seed": str(seed), "source": source,
                "substance": "packed degree violation; independent minimization pending"}, indent=2) + "\n")
            while True:
                for bit in range(seed.bit_length() - 1, 1, -1):
                    if seed >> bit & 1 and predicate(seed ^ (1 << bit), source):
                        seed ^= 1 << bit
                        break
                else:
                    break
            result = checked_witness(seed, source, producer)
            (HERE / f"{PREFIX}-verification.json").write_text(json.dumps(result, indent=2) + "\n")
            print(json.dumps({key: result[key] for key in (
                "minimized_seed", "source", "first_violated_source", "first_violated_inequality",
                "hall_failure", "first_game_exit")}), flush=True)
            return
        column = min(bit for bit in neighbors if bit not in encoding.world_order)
        assert column <= LAST_COLUMN
        encoding.add_world(column)
        edges.append(encoding.conjunction([encoding.initial[column], encoding.neg(encoding.world_units[column])]))
        add_bound(encoding, edges)


if __name__ == "__main__":
    main()
