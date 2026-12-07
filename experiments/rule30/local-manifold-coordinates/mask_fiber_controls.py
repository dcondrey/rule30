"""Exact two-step control for the scope of finite-left mask reconstruction."""
import json


def left_step(ones):
    # The center and all cells to its right are externally held at zero.
    candidates = {j+d for j in ones for d in (-1, 0, 1) if j+d < 0}
    return {i for i in candidates if ((i-1 in ones) ^ ((i in ones) or (i+1 in ones)))}


def check():
    controls = []
    for site, expected in ((-1, '110'), (-2, '010')):
        row = {site}
        prefix = []
        for t in range(3):
            prefix.append(int(-1 in row))
            if t < 2:
                row = left_step(row)
        word = ''.join(map(str, prefix))
        assert word == expected
        assert prefix[1] == 1 and prefix[2] == 0
        controls.append(dict(initial_left_one=site, alpha_prefix=word,
                             violates_zero_drive_right_monotonicity=True))
    return dict(controls=controls, scope='Explicit excluded formal-left masks, not admissible LE counterexamples; no census.')


if __name__ == '__main__':
    print(json.dumps(check(), indent=2))
