"""Verification and audit of the Fixed-Window Recurrence (P2-C) ladder statement.

Tests whether:
  V_(k, j+ell) <= (1-eta) V_(k, j) + C 2^(-j) whenever j+ell <= k/2
holds, degenerates, or is refuted on controls and stored singleton-seed shells (k=1..28).

Universal algebraic identities, exhaustive small-word checks, negative controls
(Rule 90, periodic rows, balanced-run counterexample), and finite seed profiles.
No asymptotic extrapolation.
"""
from __future__ import annotations

from fractions import Fraction
import hashlib
import itertools
import json
import math
from pathlib import Path
import sys

import numpy as np

# Path configuration
HERE = Path(__file__).resolve().parent
EXP_DIR = HERE.parent
ROOT_DIR = EXP_DIR.parent
sys.path.insert(0, str(EXP_DIR))

from center_column import center_column
from p2_coarse_energy_audit import FWD, unchanged_rule90_control


def ordered_levels(z):
    """Compute dyadic block energies E_j and differences D_j for sign word z."""
    blocks = list(map(int, z))
    energies, losses = [], []
    while True:
        energies.append(sum(v * v for v in blocks))
        if len(blocks) == 1:
            return energies, losses
        losses.append(sum((blocks[i] - blocks[i+1]) ** 2 for i in range(0, len(blocks), 2)))
        blocks = [blocks[i] + blocks[i+1] for i in range(0, len(blocks), 2)]


def exhaustive_word_calibration():
    """Verify exact algebraic identities and Cauchy-Schwarz on all small sign words."""
    records = []
    for n in (1, 2, 4, 8, 16):
        count = 0
        for z in itertools.product((-1, 1), repeat=n):
            energies, losses = ordered_levels(z)
            # Check E_(j+1) = 2 E_j - D_j
            for j in range(len(losses)):
                assert energies[j+1] == 2 * energies[j] - losses[j]
                assert 0 <= losses[j] <= 2 * energies[j]

            # Check multi-step loss telescoping: ||(I-P)u||^2 = E_j - 2^(-ell) E_(j+ell)
            for ell in (1, 2, 3, 4):
                for j in range(len(energies) - ell):
                    loss_sum = sum(Fraction(losses[j+s], 1 << (s+1)) for s in range(ell))
                    direct_loss = Fraction(energies[j]) - Fraction(energies[j+ell], 1 << ell)
                    assert loss_sum == direct_loss

            # Check Cauchy-Schwarz prefix bound: M/N <= sqrt(V_j) + (2^j - 1)/N
            # Squared form: max(0, M - (2^j - 1))^2 <= (N / 2^j) * E_j
            prefix = 0
            m_val = 0
            for sign in z:
                prefix += sign
                m_val = max(m_val, abs(prefix))

            for j, e in enumerate(energies):
                length = 1 << j
                rem = max(0, m_val - (length - 1))
                assert rem * rem <= (n // length) * e

            count += 1
        records.append(dict(length=n, checked_words=count))
    return records


def check_rule90_control():
    """Verify Rule 90 lone seed fails the recurrence as a negative control."""
    # In Rule 90, centre column from lone seed is 1 at t=0, and 0 for all t > 0.
    # Therefore every shell k >= 1 has z_t = +1 identically.
    c = bytes([1]) + bytes(8191)
    results = []
    for k in range(1, 13):
        n = 1 << k
        shell = [1 - 2 * b for b in c[n:2*n]]
        energies, losses = ordered_levels(shell)
        # All V_(k,j) = 1, all D_(k,j) = 0
        for j in range(k + 1):
            assert energies[j] == n * (1 << j)
        for j in range(k):
            assert losses[j] == 0

        # For any candidate (ell, eta, C), recurrence requires 1 <= (1-eta) + C 2^(-j)
        # i.e., 2^j <= C / eta. Once 2^j > C / eta, it MUST fail!
        for ell in (1, 2, 4):
            for eta in (Fraction(1, 4), Fraction(1, 2)):
                for C in (Fraction(0), Fraction(1)):
                    # Check at max j in domain: j = k//2 - ell
                    if k // 2 >= ell:
                        j_max = k // 2 - ell
                        v_lhs = Fraction(1)
                        v_rhs = (1 - eta) + Fraction(C, 1 << j_max)
                        holds = (v_lhs <= v_rhs)
                        results.append(dict(k=k, ell=ell, eta=str(eta), C=str(C),
                                            j=j_max, holds=holds))
    # Confirm that with C=0, it ALWAYS fails (holds == False for all cases)
    assert all(not r['holds'] for r in results if r['C'] == '0')
    # And for C=1, eta=1/2, it fails as soon as 2^j > 2, i.e. j >= 2
    for r in results:
        if r['C'] == '1' and r['eta'] == '1/2':
            assert r['holds'] == (r['j'] < 2)
    return dict(evidence='U+C', description='Rule 90 lone seed negative control',
                passed_refutations=len(results))


def check_balanced_runs_counterexample():
    """Verify the artificial balanced-run family satisfies P2 but fails P2-C."""
    # Shells with H = 2^floor(3k/4), cycle +^H -^H repeated N/(2H) times.
    # Total sum is 0, maximum prefix is H = o(N), so M/N -> 0 (P2 holds).
    # But V_j = 1 for all j <= log2(H).
    results = []
    for k in (8, 12, 16, 20):
        n = 1 << k
        h_exp = 3 * k // 4
        h = 1 << h_exp
        cycle = [1] * h + [-1] * h
        z = cycle * (n // (2 * h))
        energies, losses = ordered_levels(z)

        # Confirm V_j = 1 for all j <= h_exp
        for j in range(h_exp + 1):
            length = 1 << j
            assert energies[j] == n * length

        # For any fixed (ell, eta > 0, C < infty), choose j = h_exp - ell
        # Note h_exp = floor(3k/4) > k/2 for k >= 8, so j = k//2 - ell satisfies j+ell <= k/2.
        # Since k//2 <= h_exp, at j = k//2 - ell, V_j = 1 and V_(j+ell) = 1!
        for ell in (1, 2, 4):
            j = k // 2 - ell
            if j >= 0:
                v_j = Fraction(energies[j], n * (1 << j))
                v_j_plus_ell = Fraction(energies[j+ell], n * (1 << (j+ell)))
                assert v_j == 1 and v_j_plus_ell == 1
                # Recurrence requires 1 <= 1 - eta + C * 2^(-j) <=> eta <= C * 2^(-j)
                # As k grows, j -> infty, so C * 2^(-j) -> 0. For fixed eta > 0, C < infty, this MUST fail!
                results.append(dict(k=k, ell=ell, j=j, V_j=str(v_j), V_next=str(v_j_plus_ell),
                                    max_admissible_eta_at_C_1=str(Fraction(1, 1 << j))))
    return dict(evidence='U+C', description='Artificial balanced runs satisfy P2 but refute necessity of P2-C',
                cases=results)


def analyze_seed_shells():
    """Analyze stored singleton-seed shells k=1..28 against (P2-C)."""
    data_path = EXP_DIR / 'p2-cross-science-explore.json'
    assert data_path.exists(), f"Missing required file {data_path}"
    raw = json.loads(data_path.read_text())
    shells = raw['shells']
    assert len(shells) == 28, f"Expected 28 shells, got {len(shells)}"

    # Re-verify zero-loss witnesses
    # Witness 1: k=2, j=0
    s2 = shells[1]
    assert s2['k'] == 2
    assert s2['E'][0] == 4 and s2['D'][0] == 0 and s2['E'][1] == 8
    # Witness 2: k=11, j=10
    s11 = shells[10]
    assert s11['k'] == 11
    assert s11['E'][10] == 8 and s11['D'][10] == 0 and s11['E'][11] == 16

    # Independent cross-check of first 12 shells against center_column
    c = center_column(8192)
    for k in range(1, 13):
        n = 1 << k
        sh = [1 - 2 * b for b in c[n:2*n]]
        e_indep, d_indep = ordered_levels(sh)
        assert shells[k-1]['E'][:k+1] == e_indep
        assert shells[k-1]['D'][:k] == d_indep

    grid_results = {}
    for ell in (1, 2, 3, 4):
        pairs = []
        min_loss_ratio = None
        min_ratio_witness = None

        eta_test = [Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)]
        if ell == 2:
            eta_test.append(Fraction(5, 8))
        if ell == 3:
            eta_test.append(Fraction(1611, 1940))
        if ell == 4:
            eta_test.append(Fraction(3711, 4040))

        worst_C_per_eta = {eta: Fraction(0) for eta in eta_test}
        worst_C_witness = {eta: None for eta in eta_test}
        nontrivial_pairs_per_eta_C = {}

        for s in shells:
            k, n, e = s['k'], s['N'], s['E']
            for j in range(k // 2 - ell + 1):
                # exact loss = e[j] - 2^(-ell) * e[j+ell]
                loss = Fraction(e[j]) - Fraction(e[j+ell], 1 << ell)
                ratio = loss / e[j] if e[j] else Fraction(0)
                pairs.append(dict(k=k, j=j, loss_ratio=str(ratio), E_j=e[j], loss=str(loss)))
                if min_loss_ratio is None or ratio < min_loss_ratio:
                    min_loss_ratio = ratio
                    min_ratio_witness = (k, j)

                for eta in eta_test:
                    # required C = (eta * e[j] - loss) / n
                    req_C = (eta * e[j] - loss) / n
                    if req_C > worst_C_per_eta[eta]:
                        worst_C_per_eta[eta] = req_C
                        worst_C_witness[eta] = (k, j)

        # Test diagnostic trap for each (eta, C):
        # A pair is non-trivial iff eta * E_j > C * N <=> RHS < V_j
        trap_results = []
        for eta in (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)):
            for C in (Fraction(0), Fraction(1, 8), Fraction(1, 4), Fraction(1, 2), Fraction(1)):
                nontrivial_count = 0
                satisfied_count = 0
                for s in shells:
                    k, n, e = s['k'], s['N'], s['E']
                    for j in range(k // 2 - ell + 1):
                        is_nontrivial = (eta * e[j] > C * n)
                        if is_nontrivial:
                            nontrivial_count += 1
                        loss = Fraction(e[j]) - Fraction(e[j+ell], 1 << ell)
                        if loss >= eta * e[j] - C * n:
                            satisfied_count += 1
                trap_results.append(dict(eta=str(eta), C=str(C),
                                         total_pairs=len(pairs),
                                         satisfied_pairs=satisfied_count,
                                         nontrivial_pairs=nontrivial_count,
                                         vacuous_fraction=str(Fraction(len(pairs) - nontrivial_count, len(pairs)))))

        grid_results[ell] = dict(
            total_admissible_pairs=len(pairs),
            min_loss_ratio=str(min_loss_ratio),
            min_loss_ratio_float=float(min_loss_ratio),
            min_ratio_witness=min_ratio_witness,
            pure_contraction_C0_holds=(min_loss_ratio > 0),
            worst_C_required={str(eta): str(worst_C_per_eta[eta]) for eta in eta_test},
            worst_C_witnesses={str(eta): worst_C_witness[eta] for eta in eta_test},
            diagnostic_trap_evaluation=trap_results
        )

    # Shell-by-shell profile of min loss ratio
    shell_profiles = []
    for s in shells:
        k, n, e = s['k'], s['N'], s['E']
        row = dict(k=k, N=n)
        for ell in (1, 2, 4):
            ratios = []
            for j in range(k // 2 - ell + 1):
                loss = Fraction(e[j]) - Fraction(e[j+ell], 1 << ell)
                ratios.append(loss / e[j] if e[j] else Fraction(0))
            if ratios:
                min_r = min(ratios)
                row[f'min_ratio_ell_{ell}'] = str(min_r)
                row[f'min_ratio_ell_{ell}_float'] = float(min_r)
            else:
                row[f'min_ratio_ell_{ell}'] = None
        shell_profiles.append(row)

    return dict(
        evaluated_shells=len(shells),
        grid_results=grid_results,
        shell_profiles=shell_profiles,
        zero_loss_witness_k2_j0=dict(k=2, j=0, E=s2['E'][0], D=s2['D'][0],
                                     bits="1100", center_slice="c_4..c_7"),
        zero_loss_witness_k11_j10=dict(k=11, j=10, E=s11['E'][10], D=s11['D'][10],
                                       interval="[2048, 4096)")
    )


def main():
    print("=== P2 FIXED-WINDOW RECURRENCE VERIFICATION ===")
    print("1. Exhaustive word calibration (lengths 1, 2, 4, 8, 16)...")
    calib = exhaustive_word_calibration()
    print(f"   Checked {sum(c['checked_words'] for c in calib)} sign words across {len(calib)} lengths.")

    print("2. Testing Rule 90 lone seed negative control...")
    r90 = check_rule90_control()
    print(f"   Rule 90 negative control passed ({r90['passed_refutations']} evaluations verified).")

    print("3. Testing artificial balanced runs (non-necessity of P2-C for P2)...")
    bal = check_balanced_runs_counterexample()
    print(f"   Balanced runs counterexample verified across {len(bal['cases'])} cases.")

    print("4. Analyzing stored singleton-seed shells k=1..28...")
    seed = analyze_seed_shells()
    print(f"   Analyzed 28 shells (up to N = 2^28 = 268,435,456).")

    for ell, data in seed['grid_results'].items():
        print(f"   ell={ell}: {data['total_admissible_pairs']} pairs, "
              f"min relative loss = {data['min_loss_ratio']} ({data['min_loss_ratio_float']:.6f}) "
              f"at {data['min_ratio_witness']}")

    results = dict(
        scope="Finite audit of Fixed-Window Recurrence (P2-C) ladder statement on lone seed shells k=1..28 and controls; P2 remains open.",
        ladder_statement="Fixed-window recurrence (target: fixed_window)",
        target_formula="V_(k, j+ell) <= (1-eta) V_(k, j) + C 2^(-j) whenever j+ell <= k/2",
        status="CONJECTURED (finite empirical pass for ell>=2 with C=0; ell=1 pure contraction refuted; necessity refuted; full statement open)",
        exhaustive_calibration=calib,
        rule90_control=r90,
        balanced_runs_counterexample=bal,
        seed_analysis=seed
    )

    out_file = HERE / 'fixed-window-audit.json'
    out_file.write_text(json.dumps(results, indent=2) + '\n')
    print(f"\nSaved machine-checked audit to: {out_file}")


if __name__ == '__main__':
    main()
