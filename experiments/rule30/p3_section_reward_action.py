"""Exact demanded-section parity as a weighted low-prefix action.

The action composes on an existing SLP without expanding generator words.
At output bit m its explicit table has 2^m contexts; those contexts and all
composition entries are charged. Only fixed precisions2/3 are exercised.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from p3_dyadic_sections import SectionSLP, state_value, word_value
from p3_query_cone_rewrite import literal_core, power


def generator_action(letter, precision):
    assert precision >= 2 and letter in 'IABC'
    size = 1 << precision
    if letter == 'I':
        return tuple(range(size)), (0,)*size
    mask = size-1
    permutation = tuple(state_value(letter, state) & mask for state in range(size))
    reward = tuple(((state >> (precision-1)) | (state >> (precision-2))) & 1
                   for state in range(size))
    return permutation, reward


def compose(earlier, later):
    """Chronological earlier-then-later composition, retaining each input state."""
    p, r = earlier
    q, s = later
    assert len(p) == len(q)
    return (tuple(q[p[x]] for x in range(len(p))),
            tuple(r[x] ^ s[p[x]] for x in range(len(p))))


class RewardCompiler:
    def __init__(self, arena, precision):
        assert isinstance(precision, int) and precision >= 2
        self.arena = arena
        self.precision = precision
        self.contexts = 1 << precision
        self.cache = {arena.leaves[letter]: generator_action(letter, precision) for letter in 'IABC'}
        self.requests = 0
        self.internal_misses = 0
        self.generator_context_records = 3*self.contexts
        self.identity_context_records = self.contexts
        self.composition_context_records = 0

    def action(self, node):
        self.requests += 1
        if node in self.cache:
            return self.cache[node]
        left, right, _, _, letter = self.arena.nodes[node]
        assert letter is None
        earlier = self.action(left)
        later = self.action(right)
        value = compose(earlier, later)
        self.cache[node] = value
        self.internal_misses += 1
        self.composition_context_records += self.contexts
        return value

    def statistics(self):
        return {'precision': self.precision, 'contexts_per_action': self.contexts,
                'recursive_action_requests': self.requests,
                'distinct_internal_action_queries': self.internal_misses,
                'generator_context_records_constructed': self.generator_context_records,
                'identity_context_records_constructed': self.identity_context_records,
                'composition_context_records_processed': self.composition_context_records,
                'total_stored_context_records': len(self.cache)*self.contexts,
                'raw_context_payload_bits': len(self.cache)*self.contexts*(self.precision+1)}


def build_word(arena, word):
    node = arena.leaves['I']
    for letter in word:
        node = arena.concat(node, arena.leaves[letter])
    return node


def raw_word(word, value, width):
    """Independent bit-serial memory implementation at a fixed precision."""
    for letter in word:
        previous, previous2 = {'A': (0, 0), 'B': (0, 1), 'C': (1, 0)}[letter]
        following = 0
        for j in range(width):
            bit = (value >> j) & 1
            following |= (bit ^ (previous | previous2)) << j
            previous2, previous = previous, bit
        value = following
    return value


def verify():
    controls = []
    literal_cases = section_cases = 0
    words = ('', 'A', 'B', 'C', 'ACAC', 'CACA', 'CACACACAC')
    for precision in (2, 3):
        arena = SectionSLP()
        compiler = RewardCompiler(arena, precision)
        size = 1 << precision
        for word in words:
            node = build_word(arena, word)
            permutation, reward = compiler.action(node)
            assert sorted(permutation) == list(range(size))
            for state in range(size):
                # Check the root toggle directly through the independent
                # original one-bit section recursion.
                section = node
                for j in range(precision):
                    section = arena.section(section, (state >> j) & 1)
                assert arena.nodes[section][2] == reward[state]
                section_cases += 1
                for entering_query_bit in (0, 1):
                    for higher_tail in (0, 3):
                        x = state+(entering_query_bit << precision)+(higher_tail << (precision+1))
                        y = raw_word(word, x, precision+3)
                        assert y & (size-1) == permutation[state]
                        assert ((y >> precision) & 1) == entering_query_bit ^ reward[state]
                        literal_cases += 1
            controls.append({'precision': precision, 'word': word,
                             'permutation': permutation, 'reward': reward})
    # Actual one-step core and its two compiler subword contexts.
    core = literal_core('C'*9, True)
    assert core == 'CACACACAC'
    arena = SectionSLP()
    compiler = RewardCompiler(arena, 2)
    witness = []
    for start in (3, 4):
        prefix, word = core[:start], core[start:start+4]
        incoming_integer = word_value(prefix, 0)
        incoming = incoming_integer & 3
        permutation, reward = compiler.action(build_word(arena, word))
        outgoing = permutation[incoming]
        assert outgoing == word_value(word, incoming_integer) & 3
        witness.append({'start': start, 'word': word, 'counts': {g: word.count(g) for g in 'ABC'},
                        'actual_prefix': prefix, 'actual_incoming_integer': incoming_integer,
                        'incoming_low2': incoming, 'outgoing_low2': outgoing,
                        'complete_low2_permutation': permutation, 'complete_reward': reward,
                        'demanded_section_root_toggle': reward[incoming]})
    assert [row['word'] for row in witness] == ['ACAC', 'CACA']
    assert [row['actual_incoming_integer'] for row in witness] == [50, 222]
    assert witness[0]['counts'] == witness[1]['counts'] == {'A': 2, 'B': 0, 'C': 2}
    assert witness[0]['complete_low2_permutation'] == witness[1]['complete_low2_permutation'] == (2, 3, 0, 1)
    assert [row['complete_reward'] for row in witness] == [(0, 0, 0, 0), (1, 0, 1, 0)]
    assert all((row['incoming_low2'], row['outgoing_low2']) == (2, 0) for row in witness)
    assert [row['demanded_section_root_toggle'] for row in witness] == [0, 1]
    # The two A self-loops forbid a letter-charge plus endpoint-potential law.
    a_permutation, a_reward = generator_action('A', 2)
    assert a_permutation[0] == 0 and a_permutation[2] == 2
    assert (a_reward[0], a_reward[2]) == (0, 1)

    # Real compressed execution at fixed precision. No exponent-sized word or
    # boundary integer is constructed; comparison needs only three literal Cs.
    exponent = (1 << 40)+3
    arena = SectionSLP()
    node = power(arena, 'C', exponent)
    compiler = RewardCompiler(arena, 2)
    action = compiler.action(node)
    reference = generator_action('I', 2)
    for _ in range(exponent % 4):
        reference = compose(reference, generator_action('C', 2))
    fourth = generator_action('I', 2)
    for _ in range(4):
        fourth = compose(fourth, generator_action('C', 2))
    assert fourth == generator_action('I', 2)
    assert action == reference
    assert action[1][0] == 1
    compressed = {'word': 'C^((2^40)+3)', 'exponent': exponent,
                  'constructed_grammar_nodes': len(arena.nodes),
                  'grammar_concat_requests': arena.concat_requests,
                  'reward_at_zero': action[1][0], 'expanded_generator_letters': 0,
                  **compiler.statistics()}
    return {'fixed_word_actions': controls,
            'independent_bit_serial_controls': literal_cases,
            'original_section_root_controls': section_cases,
            'actual_core': core, 'actual_core_step': 'Q(C^9)',
            'actual_ordered_chunk_witness': witness,
            'coboundary_obstruction': {'letter': 'A', 'fixed_states': [0, 2],
                                     'rewards': [0, 1]},
            'fixed_precision_compressed_control': compressed,
            'largest_literal_core_width': 9, 'literal_core_steps': 1}


def main():
    here = Path(__file__).resolve()
    result = {'schema': 'rule30.p3-section-reward-action.v1',
              'verification': verify(),
              'all_length_identity': '(pi_UV,rho_UV)(s)=(pi_V(pi_U(s)),rho_U(s) XOR rho_V(pi_U(s))) for chronological U thenV; rho_U(s) is the demanded root toggle after reading the m-bit prefix s.',
              'explicit_context_cost': 'At precision m>=2, every stored action has2^m records of m+1payload bits; each internal composition processes2^m records. SLP construction is charged separately.',
              'scope': 'Exact word-direction reward aggregation, distinct from temporal affine block summaries. Fixed precision compiles compressed words; growing-precision tables remain explicit and exponential. No sublinear singleton algorithm.',
              'source_sha256': {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in (here, here.with_name('p3_dyadic_sections.py'),
                                          here.with_name('p3_query_cone_rewrite.py'))}}
    output = here.with_name('p3-section-reward-action.json')
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({'status': 'PASS', 'artifact': str(output),
                      'independent_bit_serial_controls': result['verification']['independent_bit_serial_controls'],
                      'original_section_root_controls': result['verification']['original_section_root_controls'],
                      'compressed_control': result['verification']['fixed_precision_compressed_control']}, indent=2))


if __name__ == '__main__':
    main()
