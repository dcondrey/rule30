"""User-proposed finite probe; neither a unittest nor a global certificate.

This preserves the proposed core-only deletion and virtual-history logic.
Its results do not establish raw-submask survival or claim (219).
"""

import json

from defect_rank import normalize
from post_control_exit_budget import independent, first_exit


def certify_surplus_survival(w_raw: int) -> dict:
    sigma, w_core = normalize(w_raw)
    w_states = independent(w_raw, 100)
    units = [i for i in range(len(w_states) - 1)
             if w_states[i + 1][0] - w_states[i][0] == 1]

    results = []
    for idx in range(len(units) - 1):
        k = units[idx]
        l = units[idx + 1]
        D_k = w_states[k][0]
        D_l = w_states[l][0]
        if D_l < D_k:
            results.append({"k": k, "l": l, "D_k": D_k, "D_l": D_l,
                            "status": "vacuous"})
            continue

        bits = [i for i in range(w_core.bit_length()) if w_core & (1 << i)]
        submasks = [w_core & ~(1 << b) for b in bits]
        survivors = []
        for u_core in submasks:
            if u_core == 0:
                continue
            u_sigma, u_norm = normalize(u_core)
            if u_norm & 3 != 2:
                continue
            u_states = independent(u_core, k + 1)
            u_exit = first_exit(u_states)
            if u_exit is None or u_exit > k:
                survivors.append(u_core)

        results.append({"k": k, "l": l, "D_k": D_k, "D_l": D_l,
                        "status": "tested", "survivors_past_k": len(survivors)})

    return {"row": w_raw, "units": units, "pairs": results}


if __name__ == "__main__":
    witnesses = [9626, 163362, 2434186, 9585922, 262118]
    out = {w: certify_surplus_survival(w) for w in witnesses}
    print(json.dumps({"scope": "user-proposed finite virtual-history probe only",
                      "global_certificate": False, "results": out}, indent=2))
