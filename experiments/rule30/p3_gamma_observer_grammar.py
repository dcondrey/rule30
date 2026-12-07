"""Exact Gamma observer cancellation and charged digit-grammar implementations.

The observer is the high output of one extra B or C action. Optional
one-action pullbacks use three actual entering K states per digit-grammar
node. Repeated generator actions retain the required intermediate digit
grammars; a four-digit even-input witness refutes dropping those grammars.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from p3_itinerary_repeat_transduction import RepeatSLP, step, literal, state_orbit, orbit_at
from p3_quaternary_section_query import QuaternarySLP
from p3_dyadic_sections import independent_center


EMPTY = (0, None, 0)


def digit_summary(digit):
    return (1, 0 if digit & 1 else None, digit >> 1)


def merge(left, right):
    n, last, parity = left
    m, final, suffix = right
    if final is not None:
        return n+m, n+final, suffix
    return n+m, last, parity ^ suffix


def repeat_summary(summary, count):
    assert count >= 0
    if not count:
        return EMPTY
    length, last, parity = summary
    if last is not None:
        return length*count, length*(count-1)+last, parity
    return length*count, None, parity*(count & 1)


def observe(summary, initial):
    _, last, parity = summary
    return parity ^ (initial if last is None else 1)


def literal_summary(word):
    result = EMPTY
    for digit in word:
        result = merge(result, digit_summary(digit))
    return result


def literal_observer(word, initial):
    value = initial
    for digit in word:
        value = (digit >> 1) ^ (value | (digit & 1))
    return value


class GrammarObserver:
    def __init__(self, arena):
        self.arena = arena
        self.summaries, self.profiles = {}, {}
        self.summary_requests = self.profile_requests = 0
        self.merges = self.repeats = self.profile_state_visits = 0
        self.maximum_integer_bits = 1

    def mark(self, *values):
        self.maximum_integer_bits = max(self.maximum_integer_bits,
                                        *(max(1, value.bit_length()) for value in values))

    def join(self, left, right):
        self.merges += 1
        answer = merge(left, right)
        self.mark(answer[0])
        return answer

    def power(self, summary, count):
        self.repeats += 1
        answer = repeat_summary(summary, count)
        self.mark(count, answer[0])
        return answer

    def summary(self, node):
        self.summary_requests += 1
        if node in self.summaries:
            return self.summaries[node]
        kind, *args = self.arena.nodes[node]['key']
        if kind == 'empty':
            answer = EMPTY
        elif kind == 'digit':
            answer = digit_summary(args[0])
        elif kind == 'concat':
            answer = self.join(self.summary(args[0]), self.summary(args[1]))
        else:
            assert kind == 'repeat'
            answer = self.power(self.summary(args[0]), args[1])
        self.summaries[node] = answer
        return answer

    def profile(self, node):
        """For each entering state, retain its successor and output summary."""
        self.profile_requests += 1
        if node in self.profiles:
            return self.profiles[node]
        kind, *args = self.arena.nodes[node]['key']
        if kind == 'empty':
            answer = tuple((state, EMPTY) for state in range(3))
        elif kind == 'digit':
            answer = []
            for state in range(3):
                emitted, following = step(state, args[0])
                answer.append((following, digit_summary(emitted)))
            answer = tuple(answer)
        elif kind == 'concat':
            left, right = self.profile(args[0]), self.profile(args[1])
            answer = tuple((right[left[state][0]][0],
                            self.join(left[state][1], right[left[state][0]][1]))
                           for state in range(3))
        else:
            assert kind == 'repeat'
            child, count = self.profile(args[0]), args[1]
            mapping = tuple(entry[0] for entry in child)
            answer = []
            for initial in range(3):
                states, mu, period = state_orbit(mapping, initial)
                assert mu <= 1 and period <= 2
                self.profile_state_visits += len(states)
                prefix = min(count, mu)
                accumulated = EMPTY
                for state in states[:prefix]:
                    accumulated = self.join(accumulated, child[state][1])
                remaining = count-prefix
                if remaining:
                    full, tail = divmod(remaining, period)
                    pieces = [child[state][1] for state in states[mu:mu+period]]
                    cycle = EMPTY
                    for piece in pieces:
                        cycle = self.join(cycle, piece)
                    accumulated = self.join(accumulated, self.power(cycle, full))
                    for piece in pieces[:tail]:
                        accumulated = self.join(accumulated, piece)
                answer.append((orbit_at(states, mu, period, count), accumulated))
            answer = tuple(answer)
        assert all(item[1][0] == self.arena.nodes[node]['length'] for item in answer)
        assert tuple(item[0] for item in answer) == self.arena.nodes[node]['mapping']
        self.profiles[node] = answer
        return answer

    def signature(self, node):
        return self.summary(node), self.profile(node)

    def stats(self):
        return {'summary_nodes': len(self.summaries), 'three_state_profile_nodes': len(self.profiles),
                'summary_requests': self.summary_requests, 'profile_requests': self.profile_requests,
                'summary_merges': self.merges, 'summary_repeat_operations': self.repeats,
                'repeat_profile_state_visits': self.profile_state_visits,
                'maximum_observer_integer_bits': self.maximum_integer_bits}


class ExpressionObserver:
    """Apply an existing generator SLP with actual input grammars as context."""
    def __init__(self, generators, digits):
        self.generators, self.digits = generators, digits
        self.observer = GrammarObserver(digits)
        self.applied, self.observed = {}, {}
        self.apply_requests = self.observe_requests = self.generator_leaf_applications = 0

    def apply(self, expression, incoming):
        self.apply_requests += 1
        key = expression, incoming
        if key in self.applied:
            return self.applied[key]
        left, right, _, _, letter = self.generators.nodes[expression]
        if letter is not None:
            if letter == 'I':
                answer = incoming
            else:
                self.generator_leaf_applications += 1
                answer, _ = self.digits.transduce(incoming, 'ABC'.index(letter))
        else:
            answer = self.apply(right, self.apply(left, incoming))
        self.applied[key] = answer
        return answer

    def summary(self, expression, incoming):
        self.observe_requests += 1
        key = expression, incoming
        if key in self.observed:
            return self.observed[key]
        left, right, _, _, letter = self.generators.nodes[expression]
        if letter is not None:
            answer = (self.observer.summary(incoming) if letter == 'I' else
                      self.observer.profile(incoming)['ABC'.index(letter)][1])
        else:
            answer = self.summary(right, self.apply(left, incoming))
        self.observed[key] = answer
        return answer

    def stats(self):
        return {'generator_grammar_nodes': len(self.generators.nodes),
                'generator_concat_requests': self.generators.concat_requests,
                'generator_permutation_entries': self.generators.permutation_entries,
                'maximum_generator_length_bits': max(1, *(node[3].bit_length() for node in self.generators.nodes)),
                'digit_grammar_nodes_constructed': len(self.digits.nodes),
                'digit_grammar_intern_requests': self.digits.intern_requests,
                'maximum_digit_length_bits': max(1, *(node['length'].bit_length() for node in self.digits.nodes)),
                'digit_transduction_requests': self.digits.requests,
                'distinct_digit_transduction_contexts': self.digits.misses,
                'generator_input_contexts': len(self.applied),
                'generator_apply_requests': self.apply_requests,
                'generator_leaf_applications': self.generator_leaf_applications,
                'terminal_observer_contexts': len(self.observed),
                'terminal_observer_requests': self.observe_requests,
                **self.observer.stats()}


def b_power_observer(exponent, prefix_digits, initial):
    assert exponent >= 0 and prefix_digits >= 0 and initial in (0, 1)
    generators, digits = QuaternarySLP(), RepeatSLP()
    expression = generators.power('B', exponent)
    incoming = digits.repeat(digits.leaves[0], prefix_digits)
    evaluator = ExpressionObserver(generators, digits)
    summary = evaluator.summary(expression, incoming)
    return observe(summary, initial), {'B_exponent': exponent, 'prefix_digits': prefix_digits,
                                      'entering_observer_bit': initial, 'summary': summary,
                                      **evaluator.stats()}


def odd_singleton(n):
    assert n > 0 and n % 2 == 1
    h = n//2
    if not h:
        return 1, {'B_exponent': 2, 'prefix_digits': 0, 'query_is_empty_boundary': True}
    return b_power_high_query(h+2, h-1)


def b_power_high_query(exponent, index):
    """An ordinary marked query; each zero-digit section remains charged."""
    assert exponent >= 0 and index >= 0
    arena = QuaternarySLP()
    node = arena.power('B', exponent)
    for _ in range(index):
        node = arena.section(node, 0)
    value = (arena.nodes[node][2][0] >> 1) & 1
    return value, {'B_exponent': exponent, 'digit_index': index, 'zero_sections': index,
                   'generator_grammar_nodes': len(arena.nodes),
                   'generator_concat_requests': arena.concat_requests,
                   'generator_permutation_entries': arena.permutation_entries,
                   'section_requests': arena.section_requests,
                   'distinct_section_contexts': len(arena.sections)}


def verify():
    local_factor = []
    for state in range(3):
        previous_high = int(state == 2)
        for digit in range(4):
            emitted, following = step(state, digit)
            updated = (digit >> 1) ^ (previous_high | (digit & 1))
            assert emitted >> 1 == updated == int(following == 2)
            local_factor.append({'state': state, 'digit': digit, 'previous_high': previous_high,
                                 'emitted_digit': emitted, 'following_state': following,
                                 'observer_output': updated})
    factor_controls = 0
    for value in range(16):
        word = [value & 3, value >> 2]
        for initial in (0, 1):
            output, _ = literal(word, 1 if initial == 0 else 2)
            assert literal_observer(word, initial) == output[-1] >> 1
            factor_controls += 1
    direct = []
    for word in ([0], [1, 2], [3, 0, 2], [0, 1, 0], [1, 1, 0]):
        for count in (0, 1, 2, 5):
            arena = RepeatSLP()
            node = arena.repeat(arena.word(word), count)
            observer = GrammarObserver(arena)
            expanded = word*count
            summary = observer.summary(node)
            assert summary == literal_summary(expanded)
            for initial in (0, 1):
                assert observe(summary, initial) == literal_observer(expanded, initial)
            profile = observer.profile(node)
            for state in range(3):
                output, following = literal(expanded, state)
                assert profile[state] == (following, literal_summary(output))
            direct.append({'word': word, 'repeat_count': count, 'summary': summary,
                           'profile': profile})
    arena = RepeatSLP()
    observer = GrammarObserver(arena)
    x, y = [0, 0, 1, 0], [0, 1, 1, 0]
    nx, ny = arena.word(x), arena.word(y)
    signature = observer.signature(nx)
    assert signature == observer.signature(ny)
    outputs = []
    for word in (x, y):
        once, _ = literal(word, 1)
        twice, _ = literal(once, 1)
        outputs.append({'input_digits': word, 'after_B': once, 'after_B_squared': twice,
                        'final_summary': literal_summary(twice),
                        'Gamma_inverse_last_lowbit': literal_observer(twice, 0)})
    assert outputs[0]['Gamma_inverse_last_lowbit'] == 1
    assert outputs[1]['Gamma_inverse_last_lowbit'] == 0
    cached_path = Path(__file__).with_name('p3-itinerary-return-classes.json')
    cached = json.loads(cached_path.read_text())['verification']['gamma_power_readout_controls']
    actual = []
    for record in cached:
        k = record['exponent']
        for index in range(3):
            value, stats = b_power_observer(2*k, index+1, 0)
            assert value == (record['CA_zero_mod256'] >> (2*index)) & 1
            via_extra_B, marked_stats = b_power_high_query(2*k+1, index)
            assert value == via_extra_B
            actual.append({'CA_exponent': k, 'CA_digit_index': index,
                           'low_bit': value, 'optional_grammar_fold': stats,
                           'extra_B_marked_query': marked_stats})
    odd = []
    for n in (1, 3, 17):
        value, stats = odd_singleton(n)
        assert value == independent_center(n)
        h = n//2
        folded, fold_stats = b_power_observer(h+1, h, (h+1) % 2)
        assert value == folded
        odd.append({'n': n, 'center': value, 'extra_B_marked_query': stats,
                    'optional_observer_fold': fold_stats})
    huge_length = (1 << 40)+7
    value, huge = b_power_observer(2, huge_length, 0)
    assert value == huge_length % 2
    assert huge['summary'] == (huge_length, None, huge_length % 2)
    assert huge['generator_leaf_applications'] == 1
    return {'complete_high_output_factor_cases': local_factor,
            'two_digit_observer_factor_controls': factor_controls,
            'direct_grammar_controls': direct,
            'even_input_iteration_obstruction': {'common_signature': signature, 'witnesses': outputs,
                                                  'actual_seed_ancestry_asserted': False},
            'cached_actual_CA_readouts': actual,
            'actual_odd_singleton_controls': odd,
            'huge_fixed_B_squared_control': {'observer_output': value, **huge}}


def main():
    here = Path(__file__).resolve()
    result = {'schema': 'rule30.p3-gamma-observer-grammar.v1',
              'verification': verify(),
              'scope': 'The Gamma observer is exactly one extra B/C high-output query; no obligatory inverse-prefix scan remains. Optional three-state pullbacks fold paid digit grammars. General repeated applications retain paid intermediate output grammars; no uniform shrinking-index algorithm is claimed.',
              'source_sha256': {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                                for path in (here, here.with_name('p3_itinerary_repeat_transduction.py'),
                                             here.with_name('p3_quaternary_section_query.py'),
                                             here.with_name('p3_dyadic_sections.py'),
                                             here.with_name('p3-itinerary-return-classes.json'))}}
    here.with_name('p3-gamma-observer-grammar.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({'status': 'PASS', 'grammar_controls': 20,
                      'cached_actual_readouts': 12, 'odd_center_controls': 3,
                      'huge_control': result['verification']['huge_fixed_B_squared_control']}, indent=2))


if __name__ == '__main__':
    main()
