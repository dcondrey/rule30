"""Local and symbolic controls for the all-interior-speed written proof."""

from hashlib import sha256
from itertools import product
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
RULE30 = (0, 1, 1, 1, 1, 0, 0, 0)


def delta(p, q, t):
    return (p * (t + 1)) // q - (p * t) // q


def first_reset(p, q, t):
    return next((r for r in range(t, t + q) if delta(p, q, r) != 1), None)


def main():
    inverse_cases = 0
    rule90_cases = 0
    for left, middle, right in product((0, 1), repeat=3):
        output = RULE30[4 * left + 2 * middle + right]
        assert left == output ^ (middle | right)
        inverse_cases += 1
        output90 = left ^ right
        assert left == output90 ^ right
        assert output90 == right ^ left
        rule90_cases += 1

    # Formal XOR sums are sets of variables. These are clock/index controls,
    # not a search over Rule 30 orbits or a certificate for finitely many speeds.
    clock_controls = []
    for p, q in ((-1, 2), (-2, 3), (0, 1), (1, 2), (1, 3), (2, 3), (2, 5), (4, 5)):
        for t in range(q):
            assert sum(delta(p, q, r) for r in range(t, t + q)) == p
            s = first_reset(p, q, t)
            assert s is not None and 0 <= s - t < q
            assert all(delta(p, q, r) == 1 for r in range(t, s))
            assert delta(p, q, s) in (-1, 0)
            shifted = first_reset(p, q, t + q)
            assert shifted == s + q
            terminal = ("Z", -delta(p, q, s), (s + 1) % q)
            expanded = {terminal, ("A", s % q)}
            for r in range(s - 1, t - 1, -1):
                expanded ^= {("A", r % q)}
            predicted = {terminal}
            for r in range(t, s + 1):
                predicted ^= {("A", r % q)}
            assert expanded == predicted
            shifted_expression = {("Z", -delta(p, q, shifted), (shifted + 1) % q)}
            for r in range(t + q, shifted + 1):
                shifted_expression ^= {("A", r % q)}
            assert shifted_expression == expanded
            clock_controls.append({"p": p, "q": q, "phase": t, "reset_delay": s - t})

    # Exact edge gates, including the permanent second left-edge one.
    assert RULE30[1] == 1  # 001: the new left edge.
    assert RULE30[3] == 1  # 011: the second left-edge cell.
    assert RULE30[4] == 1  # 100: the new right edge.
    assert RULE30[0] == 0  # Zero exterior.

    # Omitting the terminal future-time increment is already wrong on 100.
    left, middle, right = 1, 0, 0
    future = RULE30[4 * left + 2 * middle + right]
    assert future ^ (middle | right) == left
    wrong_terminal_time = middle ^ (middle | right)
    assert wrong_terminal_time != left
    assert first_reset(1, 1, 0) is None

    report = HERE / "RESULTS-MOVING-OBSERVERS.md"
    receipt = {
        "status": "pass",
        "inverse_rule30_cases": inverse_cases,
        "inverse_and_reflection_rule90_cases": rule90_cases,
        "symbolic_clock_controls": clock_controls,
        "boundary_gate_controls": ["001->1", "011->1", "100->1", "000->0"],
        "negative_controls": {
            "wrong_terminal_time_on_100": {"correct": left, "wrong": wrong_terminal_time},
            "unit_speed_has_no_reset": True,
        },
        "evidence_scope": "The uniform theorem and Rule 90 control are written proofs. Finite checks validate local gates, symbolic indices, and excluded endpoints; no orbit census is used.",
        "checker_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "report_sha256": sha256(report.read_bytes()).hexdigest(),
    }
    target = HERE / "moving_observers_verification.json"
    target.write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"status": "pass", "inverse_cases": inverse_cases, "clock_phases": len(clock_controls), "receipt": str(target)}))


if __name__ == "__main__":
    main()
