#!/usr/bin/env python3
"""Check new vector-weight identities using the frozen encoding witnesses."""

from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from pathlib import Path


def main() -> None:
    here = Path(__file__).parent
    prior = json.loads((here / "encoding_verification.json").read_text())
    assert hashlib.sha256((here / "verify_encoding.py").read_bytes()).hexdigest() == prior["source_sha256"]
    old = {tuple(w["source"]): set(w["result"]) for w in prior["pattern_witnesses"] if w["rule"] == 30}
    single, adjacent = old[(0,)], old[(0, 1)]

    # This separation-two Rule 30 pattern was not part of the prior checker.
    source = {0, 2}
    separated = {
        i for i in range(-1, 4)
        if (30 >> (4 * (i - 1 in source) + 2 * (i in source) + (i + 1 in source))) & 1
    }
    assert separated == {-1, 0, 2, 3}

    def defect(gap: int, paired_output: set[int]) -> dict[int, int]:
        coeff = defaultdict(int)
        for k in single:
            coeff[k] += 1
            coeff[k + gap] += 1
        for k in paired_output:
            coeff[k] -= 1
        return {k: v for k, v in sorted(coeff.items()) if v}

    adjacent_defect = defect(1, adjacent)
    separated_defect = defect(2, separated)
    assert adjacent_defect == {0: 1, 1: 2}
    assert separated_defect == {1: 2}

    # Columns are coefficients of a,b,c. All three forms are >=0 in the
    # written norm argument. Their nonnegative combination is -30*b.
    forms = [(-1, 3, 0), (0, 5, -7), (1, -8, 1)]
    multipliers = (7, 1, 7)
    combined = tuple(sum(m * form[j] for m, form in zip(multipliers, forms)) for j in range(3))
    assert combined == (0, -30, 0)

    path = Path(__file__)
    receipt = {
        "status": "verified_exact_certificate",
        "source": str(path.relative_to(Path.cwd())),
        "source_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "frozen_input_receipt_sha256": hashlib.sha256((here / "encoding_verification.json").read_bytes()).hexdigest(),
        "new_separation_two_output": sorted(separated),
        "adjacent_weight_defect": adjacent_defect,
        "separation_two_weight_defect": separated_defect,
        "nonnegative_forms_abc": forms,
        "nonnegative_multipliers": multipliers,
        "resulting_form_abc": combined,
        "scope": "One new local pattern, two exact vector coefficient identities, and a Farkas certificate. Differentiability, tail vanishing, and the final universal-closure implication are proved in the report, not inferred from numerical samples.",
    }
    path.with_name("vanishing_weights_verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
