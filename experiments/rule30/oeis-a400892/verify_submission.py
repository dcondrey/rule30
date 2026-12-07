"""Check the portable OEIS attachment against its source and retained record."""

from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL = HERE.parent / "p1-period2-invariant/uc/r1-hardcore/r_exact_sat.py"
GATE_SOURCE = HERE.parent / "p1-period2-invariant/right_trace_forbidden.py"
RECORD = ORIGINAL.with_name("r_exact_language_m60.json")
ATTACHMENT = HERE / "a400892_sat.py.txt"
TINY = HERE / "a400892_tiny.py"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def definitions(path: Path, names: set[str]) -> dict:
    tree = ast.parse(path.read_text())
    nodes = [
        node for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name in names
    ]
    require({node.name for node in nodes} == names, f"Missing definitions in {path.name}")
    namespace = {}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"), namespace)
    return namespace


def canonical_source(path: Path, portable: bool) -> str:
    tree = ast.parse(path.read_text())
    require(
        isinstance(tree.body[0], ast.Expr)
        and isinstance(tree.body[0].value, ast.Constant),
        "Missing source docstring",
    )
    tree.body.pop(0)
    if portable:
        gates = [
            node for node in tree.body
            if isinstance(node, ast.FunctionDef) and node.name == "realized_language"
        ]
        require(len(gates) == 1, "Expected one local exhaustive gate")
        tree.body.remove(gates[0])
    else:
        path_setup = ast.parse(
            'sys.path.insert(0, "/Volumes/A/researchpapers/13-rule30/'
            'experiments/rule30/p1-period2-invariant")'
        ).body[0]
        matching = [node for node in tree.body if ast.dump(node) == ast.dump(path_setup)]
        require(len(matching) == 1, "Original repository-path setup changed")
        tree.body.remove(matching[0])
        imports = [
            node for node in tree.body
            if isinstance(node, ast.ImportFrom) and node.module == "right_trace_forbidden"
        ]
        expected_import = ast.parse(
            "from right_trace_forbidden import realized_language"
        ).body[0]
        require(
            len(imports) == 1 and ast.dump(imports[0]) == ast.dump(expected_import),
            "Original gate import changed",
        )
        tree.body.remove(imports[0])
    out_arguments = [
        node for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "add_argument"
        and node.args
        and isinstance(node.args[0], ast.Constant)
        and node.args[0].value == "--out"
    ]
    require(len(out_arguments) == 1, "Expected one output argument")
    defaults = [item for item in out_arguments[0].keywords if item.arg == "default"]
    expected = "a400892_counts.json" if portable else (
        "/Volumes/A/researchpapers/13-rule30/experiments/rule30/"
        "p1-period2-invariant/uc/r1-hardcore/r_exact_language.json"
    )
    require(
        len(defaults) == 1 and isinstance(defaults[0].value, ast.Constant)
        and defaults[0].value.value == expected,
        "Unexpected output default",
    )
    defaults[0].value = ast.Constant(value="OUTPUT")
    return ast.dump(tree)


def main() -> None:
    require(
        canonical_source(ORIGINAL, False) == canonical_source(ATTACHMENT, True),
        "Original and portable search/encoding differ",
    )
    original_gate = definitions(GATE_SOURCE, {"numeric_rho", "realized_language"})["realized_language"]
    portable_gate = definitions(ATTACHMENT, {"realized_language"})["realized_language"]
    for n in range(1, 8):
        require(original_gate(n) == portable_gate(n), f"Exhaustive gate differs at n={n}")
    retained = json.loads(RECORD.read_text())
    require(
        retained["max_length"] == 60 and len(retained["counts"]) == 60,
        "Expected retained length-60 record",
    )
    words60 = set(retained["words_last_length"])
    require(
        len(words60) == retained["counts"][-1] == 103220
        and all(len(word) == 60 and set(word) <= {"0", "1"} for word in words60),
        "Malformed retained word set",
    )
    require(
        len(retained["forbidden"]) == len(set(retained["forbidden"])) == 4189,
        "Malformed retained forbidden list",
    )
    with tempfile.TemporaryDirectory(prefix="rule30-oeis-review-") as directory:
        outside = Path(directory).resolve()
        require(not outside.is_relative_to(ROOT), "Portability run must be outside repository")
        program = outside / ATTACHMENT.name
        shutil.copyfile(ATTACHMENT, program)
        command = [
            sys.executable, "-I", str(program), "--max-length", "13",
            "--gate", "7", "--workers", "1", "--out", "check.json",
        ]
        result = subprocess.run(
            command, cwd=outside, capture_output=True, text=True,
            timeout=180, check=False,
        )
        (HERE / "reviewer-check.log").write_text(result.stdout + result.stderr)
        require(result.returncode == 0, "Portable run failed; see reviewer-check.log")
        actual = json.loads((outside / "check.json").read_text())
    require(
        actual["max_length"] == 13 and actual["counts"] == retained["counts"][:13],
        "Counts differ through n=13",
    )
    expected13 = {word[:13] for word in words60}
    require(
        set(actual["words_last_length"]) == expected13
        and len(actual["words_last_length"]) == len(expected13),
        "Length-13 word set differs",
    )
    for n in range(1, 14):
        require(
            len({word[:n] for word in actual["words_last_length"]})
            == retained["counts"][n - 1],
            f"Prefix count differs at n={n}",
        )
    expected_forbidden = {word for word in retained["forbidden"] if len(word) <= 13}
    require(
        set(actual["forbidden"]) == expected_forbidden
        and len(actual["forbidden"]) == len(expected_forbidden),
        "Minimal forbidden factors differ through n=13",
    )
    tiny = definitions(TINY, {"A400892"})["A400892"]
    require(
        [tiny(n) for n in range(1, 13)] == retained["counts"][:12],
        "Posted Python differs through n=12",
    )
    receipt = {
        "status": "PASS",
        "scope": (
            "Portable n=13 reproduction; historical n=60 evidence is not rerun. "
            "UNSAT answers are solver-trusted, not proof-checked."
        ),
        "counts": actual["counts"],
        "word_sets_and_minimal_forbidden_factors_match_through": 13,
        "exhaustive_gate_matches_original_through": 7,
        "posted_python_matches_through": 12,
        "original_encoding_and_search_ast_match": True,
        "ran_outside_repository_in_isolated_python": True,
        "sha256": {
            str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in [
                ATTACHMENT, ORIGINAL, GATE_SOURCE, RECORD, TINY,
                Path(__file__).resolve(),
            ]
        },
    }
    (HERE / "reviewer-verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(
        {key: value for key, value in receipt.items() if key != "sha256"},
        separators=(",", ":"),
    ))


if __name__ == "__main__":
    main()
