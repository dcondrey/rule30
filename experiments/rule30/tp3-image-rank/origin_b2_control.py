"""Exact finite counterexample to lifetime at most two on coding origins.

No repository imports or optimizer are used. The generator section
calculation and integer Rule 30 update independently verify the orbit.
"""
from hashlib import sha256
import json
from pathlib import Path

FLIP = (0, 1, 1)
SECTION = ((0, 2), (2, 0), (2, 1))
PREFIX = ((2, 0, 0), (2, 0, 2))


def action(word, value):
    section = []
    for letter in word:
        output = 0
        for bit in range(3):
            old = (value >> bit) & 1
            output |= (old ^ FLIP[letter]) << bit
            letter = SECTION[letter][old]
        value = output
        section.append(letter)
    return value, tuple(section)


def theta(word, branch):
    return PREFIX[branch] + action(word, 7 * branch)[1]


def dual(word):
    choices = []
    for branch in (0, 1):
        output, section = action(word, 7 * branch)
        if output == 0:
            choices.append((branch, PREFIX[branch] + section))
    assert len(choices) <= 1
    return choices[0] if choices else None


def forward_generator(letter, value):
    output = value ^ ((value << 1) | (value << 2))
    return output ^ int(letter != 0) ^ (
        2 * (1 - (value & 1)) if letter == 2 else 0
    )


def signature(core):
    value = 0
    for letter in core:
        value = forward_generator(letter, value)
    return value


def integer_step(value, center):
    return ((value >> 1) ^ (value | (value << 1))
            ^ (center * (1 - (value & 1))))


def main():
    word = ()
    for _ in range(7):
        word = theta(word, 1)
    initial = '202221021200202221021'
    assert word == tuple(map(int, initial))
    assert signature(word[::-1]) == 1910521469111
    history = []
    for index, expected_branch in enumerate((1, 0, 1, None)):
        guards = [action(word, 7 * branch)[0] for branch in (0, 1)]
        following = dual(word)
        value = signature(word[::-1])
        evolved, microsteps = value, 0
        for center, next_center in ((0, 1), (1, 1), (1, 0)):
            if center and (evolved & 1) != (1 ^ next_center):
                break
            evolved = integer_step(evolved, center)
            microsteps += 1
        assert (microsteps == 3) == (following is not None)
        assert (None if following is None else following[0]) == expected_branch
        history.append({'macro_index': index,
                        'word': ''.join(map(str, word)),
                        'signature': value, 'guard_outputs': guards,
                        'accepted_branch': expected_branch,
                        'successful_microsteps': microsteps})
        if following is not None:
            word = following[1]
            assert evolved == signature(word[::-1])
    assert [row['guard_outputs'] for row in history] == [
        [3, 0], [0, 7], [7, 0], [2, 1]]
    assert history[-1]['successful_microsteps'] == 1
    receipt = {
        'status': 'PASS',
        'scope': 'Exact finite counterexample to tau(R(v))<=2 only',
        'origin_branches': '1111111', 'initial_word': initial,
        'exact_macro_lifetime': 3, 'accepted_branches': '101',
        'history': history,
        'checker_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    destination = Path(__file__).with_name('origin_b2_control_verification.json')
    destination.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({key: value for key, value in receipt.items() if key != 'history'}))


if __name__ == '__main__':
    main()
