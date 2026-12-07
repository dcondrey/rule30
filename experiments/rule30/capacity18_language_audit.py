"""All-length cap18 language equality, independently from temporal orbits.

Filter the saved cap32 grammar and close its complete labeled product with
the cap18 inverse count automaton. No frontier census is performed.
"""
import hashlib
import json
from collections import Counter
from pathlib import Path

from capacity_language_decomposition import verify_language
from canonical_ancestry_certificate import column

HERE = Path(__file__).resolve().parent


def explicit_original_fiber():
    """Finite section identities plus count18 prove an exact fiber for all k."""
    prefixes = ('30011', '30030', '30031', '31011', '31030', '31031')
    suffixes = ('1102', '3002', '3102')
    base = (0, 0, 0, 1, 0)

    def scan(q, word):
        emitted = ''
        for x in map(int, word):
            q, y = column(q, x)
            emitted += str(y)
        return q, emitted

    for prefix in prefixes:
        assert scan((0, 0, 0, 0, 0), prefix) == (base, '30322')
    assert column(base, 0) == (base, 2)
    for suffix in suffixes:
        assert scan(base, suffix) == ((1, 0, 0, 0, 0), '1210')
    return {'original_prefix_choices': prefixes, 'original_suffix_choices': suffixes,
            'original_word_form': 'P 0^k S', 'all_nonnegative_k': True,
            'second_bulk': '30322 (2)^k 1210', 'full_second_endpoint_birth_suffix': '32',
            'first_two_scalars': '01', 'original_length': 'k+9',
            'prefix_terminal_column': base, 'original_zero_fixes_column_and_emits': 2,
            'suffix_terminal_column': (1, 0, 0, 0, 0),
            'local_column_transitions_checked': 6*5+1+3*4,
            'exact_fiber_size': 18,
            'exhaustion_reason': 'The 18 distinct words satisfy both guards and the exact endpoint; the complete cap18 language labels this fiber18 for every k.'}


def main():
    source = HERE / 'capacity-32-language.json'
    saved = json.loads(source.read_text())
    for name, digest in saved['source_sha256'].items():
        assert hashlib.sha256((HERE/name).read_bytes()).hexdigest() == digest
    old = json.loads((HERE/'capacity-17-language.json').read_text())
    patterns = [dict(p, cap32_pattern_index=i) for i, p in enumerate(saved['patterns'])
                if p['capacity'] <= 18]
    canonical = lambda p: json.dumps({k: p[k] for k in
                                    ('parts', 'scalars', 'capacity', 'birth_suffix')}, sort_keys=True)
    assert {canonical(p) for p in patterns if p['capacity'] <= 17} == {
        canonical(p) for p in old['patterns']}
    new = [p for p in patterns if p['capacity'] == 18]
    stars = Counter(sum(isinstance(x, dict) for x in p['parts']) for p in new)
    assert len(patterns) == 32 and len(new) == 19 and stars == {0: 2, 1: 10, 2: 7}
    verification = verify_language(18, patterns)
    result = {
        'capacity_cap': 18,
        'patterns': patterns,
        'new_capacity18_patterns': new,
        'number_of_patterns': len(patterns),
        'number_of_new_patterns': len(new),
        'new_pattern_counts_by_independent_stars': dict(sorted(stars.items())),
        'capacities_present': sorted({p['capacity'] for p in patterns}),
        'previous_capacity17_language_is_exact_sublanguage': True,
        'verification': verification,
        'explicit_original_fiber': explicit_original_fiber(),
        'source_sha256': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in
                          (Path(__file__), source, HERE/'capacity-17-language.json',
                           HERE/'capacity_language_decomposition.py', HERE/'bounded_capacity_language.py',
                           HERE/'canonical_ancestry_certificate.py')},
        'scope': 'Every nonempty second bulk word, every original length, both original guards and both scalars. Exact full second endpoints are obtained by appending the listed birth suffix. This proves complete fiber-language classification, not mortality.'}
    (HERE/'capacity18-language-audit.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({k: v for k, v in result.items()
                      if k not in ('patterns', 'new_capacity18_patterns', 'source_sha256')}, indent=2))


if __name__ == '__main__':
    main()
