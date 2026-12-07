from __future__ import annotations

import hashlib
import json
from pathlib import Path

from left_rank import dual
from signed_refinement import save

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def main():
    original = json.loads((HERE / "free_origin_image.json").read_text())
    controls = []
    for name in ("first_image_refinement.json", "colored_image_rank.json"):
        data = json.loads((HERE / name).read_text())
        models = data.get("colors", [data])
        for model in models:
            for c in model["basis"]:
                u = tuple(c["word"])
                result = dual(u)
                controls.append({"dual": list(u), "following": list(result[1]), "color": u[-1]})
    carry = [[a, 1 ^ int(a != 0), 2] for a in range(3)]
    flush = [[2, 0, 1, 1], [1, 0, 1, 0], [0, 0, 0, 0]]
    data = {"zero_images": [0, 1, 3], "highest_bit_transitions": carry, "zero_flush": flush,
            "signature_width_formula": [[1, 2, -1], [2, 2, 0]],
            "positive_physical_width_increment": 1, "guarded_macro_width_increment": 4,
            "singleton_absolute_width": "t for every t>=1", "onset_color_by_parity": [[1, 1], [0, 2]],
            "canonical_origin_controls": original["origin_controls"], "dual_color_controls": controls,
            "width_identity_all_lengths_proved_by_carry_flush": True,
            "macro_deep_color_invariance_proved_by_width": True,
            "free_histories_are_actual_singleton_histories": False,
            "all_onset_exclusion_proved": False, "representatives_closed": []}
    sources = (Path(__file__), HERE / "left_rank.py", HERE / "free_origin_image.py", HERE / "PREREGISTRATION.md")
    data["source_sha256"] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    save(HERE / "deep_color.json", data)


if __name__ == "__main__":
    main()
