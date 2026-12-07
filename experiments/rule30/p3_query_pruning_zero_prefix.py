"""Sound zero-tail-specific deletion in the ABC section-expression query.

Leading A generators fix the actual zero input and can be removed. This is
not full-map equality. Construction and every deletion are charged; the
algorithm still performs n-1 zero-section advances for an n-th center query.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from p3_dyadic_sections import SectionSLP, independent_center, word_value


class ZeroPrefixSLP(SectionSLP):
    def __init__(self):
        super().__init__()
        self.leading_a = [0, 1, 0, 0]
        self.first_letter = ['', 'A', 'B', 'C']
        self.cut_cache = {}
        self.cut_requests = 0
        self.cut_misses = 0
        self.removed_letters = 0

    def concat(self, left, right):
        old_count = len(self.nodes)
        answer = super().concat(left, right)
        if len(self.nodes) != old_count:
            assert len(self.nodes) == old_count+1 and answer == old_count
            leading = self.leading_a[left]
            if leading == self.nodes[left][3]:
                leading += self.leading_a[right]
            self.leading_a.append(leading)
            self.first_letter.append(self.first_letter[left] or self.first_letter[right])
        return answer

    def power(self, letter, exponent):
        assert letter in 'ABC' and exponent >= 0
        result, block = self.leaves['I'], self.leaves[letter]
        while exponent:
            if exponent & 1:
                result = self.concat(result, block)
            exponent >>= 1
            if exponent:
                block = self.concat(block, block)
        return result

    def suffix(self, node, drop):
        """Remove an exact number of initial letters without expanding them."""
        self.cut_requests += 1
        length = self.nodes[node][3]
        assert 0 <= drop <= length
        if drop == 0:
            return node
        if drop == length:
            return self.leaves['I']
        key = node, drop
        if key in self.cut_cache:
            return self.cut_cache[key]
        self.cut_misses += 1
        left, right, _, _, letter = self.nodes[node]
        assert letter is None
        split = self.nodes[left][3]
        if drop < split:
            answer = self.concat(self.suffix(left, drop), right)
        else:
            answer = self.suffix(right, drop-split)
        self.cut_cache[key] = answer
        return answer

    def strip_zero_prefix(self, node):
        removed = self.leading_a[node]
        self.removed_letters += removed
        return self.suffix(node, removed), removed

    def center(self, n, record_trace=False):
        assert isinstance(n, int) and n >= 0
        if n == 0:
            return 1, {'n': 0, 'center': 1, 'zero_section_advances': 0,
                       'constructed_grammar_nodes': len(self.nodes), 'deleted_A_letters': 0}
        # A^n|_1 = C^n exactly; build it directly from binary n.
        node = self.power('C', n)
        initial_nodes = len(self.nodes)
        traces = []
        advances = 0
        for j in range(1, n+1):
            expected_length = n-(j-1)//2
            expected_head = 'C' if j % 2 else 'B'
            assert self.nodes[node][3] == expected_length
            assert self.leading_a[node] == 0 and self.first_letter[node] == expected_head
            answer = self.nodes[node][2]
            if record_trace:
                traces.append({'seed_bits_consumed': j, 'canonical_length': expected_length,
                               'head': expected_head, 'current_zero_output_bit': answer})
            if j < n:
                node = self.section(node, 0)
                node, removed = self.strip_zero_prefix(node)
                assert removed == int(j % 2 == 0)
                advances += 1
        assert advances == n-1 and self.removed_letters == (n-1)//2
        result = {'n': n, 'center': answer, 'zero_section_advances': advances,
                  'initial_grammar_nodes': initial_nodes,
                  'constructed_grammar_nodes': len(self.nodes),
                  'distinct_section_subqueries': self.section_misses,
                  'section_requests': self.section_requests,
                  'concat_requests': self.concat_requests,
                  'prefix_cut_requests': self.cut_requests,
                  'distinct_nontrivial_prefix_cuts': self.cut_misses,
                  'deleted_A_letters': self.removed_letters,
                  'final_canonical_length': self.nodes[node][3]}
        if record_trace:
            result['trace'] = traces
        return answer, result


def verify():
    controls = []
    for n in (0, 1, 2, 3, 4, 7, 8, 9, 17, 31, 32, 33):
        arena = ZeroPrefixSLP()
        answer, stats = arena.center(n, record_trace=True)
        assert answer == independent_center(n)
        unpruned = SectionSLP()
        plain_answer, plain_stats = unpruned.center(n)
        assert answer == plain_answer
        stats['unpruned_constructed_grammar_nodes'] = plain_stats['constructed_grammar_nodes']
        stats['unpruned_section_subqueries'] = plain_stats['distinct_section_subqueries']
        controls.append(stats)
    # Inspect actual complete sections only on these tiny directed controls.
    # Continue through the exact all-A terminal section as a theorem control.
    complete_sections = []
    for n in (1, 2, 3, 7):
        arena = SectionSLP()
        node = arena.power_a(n)
        for j in range(1, 2*n+2):
            node = arena.section(node, int(j == 1))
            word = arena.flatten(node)
            q = len(word)-len(word.lstrip('A'))
            assert q == min(n, (j-1)//2)
            if j <= 2*n:
                assert word[q] == ('C' if j % 2 else 'B')
            else:
                assert word == 'A'*n
            assert word_value(word, 0) == word_value(word[q:], 0)
            complete_sections.append({'n': n, 'j': j, 'word': word,
                                      'leading_A': q, 'canonical': word[q:]})
    # A genuinely long grammar prefix is eliminated with its construction paid.
    # No word of exponential length is materialized or iterated.
    arena = ZeroPrefixSLP()
    exponent = (1 << 50)+7
    suffix = arena.leaves['I']
    for letter in 'CBCA':
        suffix = arena.concat(suffix, arena.leaves[letter])
    node = arena.concat(arena.power('A', exponent), suffix)
    before = len(arena.nodes)
    stripped, removed = arena.strip_zero_prefix(node)
    assert removed == exponent and stripped == suffix
    assert arena.flatten(stripped) == 'CBCA'
    long_prefix = {'leading_A_exponent': exponent,
                   'nodes_constructed_before_deletion': before,
                   'nodes_constructed_after_deletion': len(arena.nodes),
                   'prefix_cut_requests': arena.cut_requests,
                   'suffix': 'CBCA',
                   'zero_image': word_value('CBCA', 0),
                   'expanded_prefix_letters': 0}
    # Zero-input equality does not license replacing a chunk after an unknown
    # left context: A(0)=0, but the reachable state B(0)=1 distinguishes A/I.
    assert word_value('BA', 0) == 7
    assert word_value('B', 0) == 1
    assert ((word_value('BA', 0) >> 1) & 1) != ((word_value('B', 0) >> 1) & 1)
    # Actual singleton counterexample to deleting an interior A: at n=4,
    # after the input prefix100, the remaining bit1 query acts on CAC(0).
    arena = SectionSLP()
    node = arena.power_a(4)
    for bit in (1, 0, 0):
        node = arena.section(node, bit)
    assert arena.flatten(node) == 'ACAC'
    assert word_value('ACAC', 0) == word_value('CAC', 0) == 50
    assert word_value('CC', 0) == 12
    assert ((50 >> 1) & 1) == independent_center(4) == 1
    assert ((12 >> 1) & 1) == 0
    # No single interior-A deletion changes a smaller center query. At n=3
    # the canonical final word is CA, but A has zero root toggle there.
    smaller_deletions = []
    for n in (1, 2, 3):
        arena = SectionSLP()
        node = arena.power_a(n)
        for j in range(1, n+1):
            node = arena.section(node, int(j == 1))
            word = arena.flatten(node).lstrip('A')
            for position, letter in enumerate(word):
                if letter == 'A':
                    modified = word[:position]+word[position+1:]
                    remaining = n-j
                    correct = (word_value(word, 0) >> remaining) & 1
                    changed = (word_value(modified, 0) >> remaining) & 1
                    assert correct == changed == independent_center(n)
                    smaller_deletions.append({'n': n, 'j': j, 'word': word,
                                               'position': position, 'remaining_bit': remaining,
                                               'unchanged_answer': correct})
    return {'directed_query_controls': controls,
            'complete_small_seed_sections': complete_sections,
            'large_compressed_prefix_deletion': long_prefix,
            'zero_context_noncongruence_witness': {'words': ['BA', 'B'], 'zero_images': [7, 1],
                                                  'distinguishing_query_bit': 1},
            'first_actual_center_interior_deletion_failure': {
                'n': 4, 'seed_prefix': '100', 'full_section': 'ACAC',
                'safe_canonical': 'CAC', 'unsafe_interior_deletion': 'CC',
                'remaining_query_bit': 1, 'safe_zero_image': 50,
                'unsafe_zero_image': 12, 'correct_center': 1, 'incorrect_center': 0,
                'smaller_queries_exhaustively_checked': [1, 2, 3],
                'smaller_queries_offered_deletions': smaller_deletions},
            'largest_center_control': 33,
            'scope': 'Exact query rewrite and bounded implementation controls. No census or empirical asymptotic fit.'}


def main():
    root = Path(__file__).parent
    result = {'verification': verify(),
              'proved': ['Initial A^q may be deleted under an actual zero input, at all output precisions.',
                         'The actual seed section after j bits has exactly min(n,floor((j-1)/2)) initial As; before termination its next letter is C for odd j and B for even j.',
                         'The pruned evaluator is correct for every n, with all construction and cuts charged.'],
              'cost_scope': 'It still uses n-1 sequential zero-section advances and retains n-floor((n-1)/2) letters at the center. No sublinear bound is established.',
              'source_sha256': {name: hashlib.sha256((root/name).read_bytes()).hexdigest()
                                for name in (Path(__file__).name, 'p3_dyadic_sections.py')}}
    output = root/'p3-query-pruning-zero-prefix.json'
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({'status': 'PASS', 'artifact': str(output),
                      'directed_center_queries': len(result['verification']['directed_query_controls']),
                      'complete_small_seed_sections': len(result['verification']['complete_small_seed_sections']),
                      'largest_center_control': 33,
                      'large_prefix_control': result['verification']['large_compressed_prefix_deletion']}, indent=2))


if __name__ == '__main__':
    main()
