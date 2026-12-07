"""Directed canonical-tree discriminator for the exact P3 cone rewrite.

Every nonleaf of expanded length L has left length the largest power of two
strictly below L. Memoized concatenation and splitting preserve exact words
without flattening. Only the requested n=8,17,32 query controls are run.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from p3_dyadic_sections import SectionSLP, independent_center
from p3_observable_rewrite_pairs import PairNormalizer
from p3_query_cone_rewrite import center_query


def canonical_cut(length):
    assert length >= 2
    return 1 << ((length-1).bit_length()-1)


class BalancedSLP(SectionSLP):
    """The inherited node tuple format, parity and section method are unchanged."""
    def __init__(self):
        super().__init__()
        self.canonical_concats = {}
        self.splits = {}
        self.canonical_concat_misses = 0
        self.split_requests = 0
        self.split_misses = 0
        self.intern_requests = 0

    def _intern(self, left, right):
        self.intern_requests += 1
        length = self.nodes[left][3]+self.nodes[right][3]
        assert self.nodes[left][3] == canonical_cut(length)
        assert self.nodes[right][3] > 0
        key = left, right
        if key not in self.lookup:
            self.lookup[key] = len(self.nodes)
            self.nodes.append((left, right, self.nodes[left][2] ^ self.nodes[right][2],
                               length, None))
        return self.lookup[key]

    def concat(self, left, right):
        self.concat_requests += 1
        if self.nodes[left][3] == 0:
            return right
        if self.nodes[right][3] == 0:
            return left
        key = left, right
        if key in self.canonical_concats:
            return self.canonical_concats[key]
        self.canonical_concat_misses += 1
        left_length = self.nodes[left][3]
        cut = canonical_cut(left_length+self.nodes[right][3])
        if left_length == cut:
            answer = self._intern(left, right)
        elif left_length > cut:
            first, middle = self.split(left, cut)
            answer = self._intern(first, self.concat(middle, right))
        else:
            middle, last = self.split(right, cut-left_length)
            answer = self._intern(self.concat(left, middle), last)
        self.canonical_concats[key] = answer
        return answer

    def split(self, node, cut):
        self.split_requests += 1
        length = self.nodes[node][3]
        assert 0 <= cut <= length
        identity = self.leaves['I']
        if cut == 0:
            return identity, node
        if cut == length:
            return node, identity
        key = node, cut
        if key in self.splits:
            return self.splits[key]
        self.split_misses += 1
        left, right, _, _, letter = self.nodes[node]
        assert letter is None
        boundary = self.nodes[left][3]
        if cut == boundary:
            result = left, right
        elif cut < boundary:
            first, middle = self.split(left, cut)
            result = first, self.concat(middle, right)
        else:
            middle, last = self.split(right, cut-boundary)
            result = self.concat(left, middle), last
        self.splits[key] = result
        return result

    def flatten(self, node):
        raise AssertionError('This discriminator never expands a query word')

    def letter_at(self, node, position):
        """Used only on fixed small string controls; not by query construction."""
        assert 0 <= position < self.nodes[node][3]
        while self.nodes[node][4] is None:
            left, right = self.nodes[node][:2]
            if position < self.nodes[left][3]:
                node = left
            else:
                position -= self.nodes[left][3]
                node = right
        return self.nodes[node][4]

    def verify_invariants(self):
        for node, (left, right, parity, length, letter) in enumerate(self.nodes):
            if letter is None:
                assert left < node and right < node
                assert self.nodes[left][3] == canonical_cut(length)
                assert self.nodes[right][3] == length-canonical_cut(length)
                assert parity == self.nodes[left][2] ^ self.nodes[right][2]

    def extra_statistics(self):
        return {'canonical_concat_requests': self.concat_requests,
                'distinct_canonical_concat_subqueries': self.canonical_concat_misses,
                'canonical_split_requests': self.split_requests,
                'distinct_canonical_split_subqueries': self.split_misses,
                'canonical_intern_requests': self.intern_requests}


def small_structure_controls():
    arena = BalancedSLP()
    cases = []
    for word in ('A', 'ABC', 'ABCABCBAACBBCC', 'CCCCCCCCCA', 'BACAABBCCABACBA'):
        left_fold = arena.leaves['I']
        for letter in word:
            left_fold = arena.concat(left_fold, arena.leaves[letter])
        right_fold = arena.leaves['I']
        for letter in reversed(word):
            right_fold = arena.concat(arena.leaves[letter], right_fold)
        assert left_fold == right_fold
        for cut in range(len(word)+1):
            first, last = arena.split(left_fold, cut)
            assert arena.concat(first, last) == left_fold
            assert arena.nodes[first][3] == cut
            assert arena.nodes[last][3] == len(word)-cut
            for position, letter in enumerate(word):
                assert arena.letter_at(left_fold, position) == letter
        cases.append({'word': word, 'all_splits': len(word)+1,
                      'opposite_parenthesizations_have_identical_node': True})
    arena.verify_invariants()
    return {'fixed_word_controls': cases, 'all_grammar_nodes_checked': len(arena.nodes),
            **arena.extra_statistics()}


def run_variant(n, mode, balanced, pair_rewrite):
    arena = BalancedSLP() if balanced else SectionSLP()
    normalizer = PairNormalizer(arena) if pair_rewrite else None
    if mode == 'original':
        assert not pair_rewrite
        answer, stats = arena.center(n)
    else:
        answer, stats = center_query(n, arena=arena,
                                     normalizer=normalizer.normalize if normalizer else None)
    assert answer == independent_center(n)
    stats.update(mode=mode, canonical_balancing=balanced, contextual_pair_rewrite=pair_rewrite)
    if balanced:
        arena.verify_invariants()
        stats['balancing'] = arena.extra_statistics()
    if normalizer:
        stats['pair_normalizer'] = normalizer.statistics()
    # An explicitly defined bookkeeping count, not wall time or an asymptotic
    # runtime theorem: count all recursive requests and intern attempts.
    stats['recorded_operation_requests'] = (arena.section_requests+arena.concat_requests
        +(arena.split_requests+arena.intern_requests if balanced else 0)
        +(normalizer.requests if normalizer else 0)
        +stats.get('drop_first_node_visits', 0))
    return stats


def main():
    variants = [('original', False, False), ('original', True, False),
                ('cone', False, False), ('cone', True, False),
                ('cone', False, True), ('cone', True, True)]
    controls = [{'n': n, 'variants': [run_variant(n, *variant) for variant in variants]}
                for n in (8, 17, 32)]
    here = Path(__file__).resolve()
    sources = [here, here.with_name('p3_dyadic_sections.py'),
               here.with_name('p3_query_cone_rewrite.py'),
               here.with_name('p3_observable_rewrite_pairs.py')]
    result = {'schema': 'rule30.p3-query-balanced-slp.v1',
              'canonical_shape': 'At length L>=2, left child length is the largest power of2 strictly below L.',
              'structure_controls': small_structure_controls(),
              'directed_queries': controls,
              'scope': 'Three fixed implementation discriminators; no larger census, asymptotic fit, or new query identity. Canonical concatenation/splitting preserve the exact generator word.',
              'proof': 'Induct on word length. A canonical root split is unique. The concat/split cases divide only into shorter words, preserve chronological order, and intern precisely that unique split. Thus all parenthesizations of an equal generator word return the same node. The inherited exact section identities and contextual normalizer remain valid.',
              'source_sha256': {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in sources}}
    output = here.with_name('p3-query-balanced-slp.json')
    output.write_text(json.dumps(result, indent=2)+'\n')
    table = [{'n': row['n'], 'cases': [{'mode': v['mode'], 'balanced': v['canonical_balancing'],
                                       'pairs': v['contextual_pair_rewrite'],
                                       'nodes': v['constructed_grammar_nodes'],
                                       'requests': v['recorded_operation_requests']}
                                      for v in row['variants']]} for row in controls]
    print(json.dumps({'status': 'PASS', 'artifact': str(output), 'comparisons': table}, indent=2))


if __name__ == '__main__':
    main()
