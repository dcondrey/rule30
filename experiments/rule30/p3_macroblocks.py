"""Paid exact Rule30 macroblocks: 4t input bits -> 2t output bits after t steps.

The uniform algorithm rebuilds its exhaustive table for each query. Complexity
claims concern a word RAM with O(log(n+2))-bit words and constant indexed
access, not a Turing machine. Main runs only tiny geometry/correctness checks.
"""
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path


def build_table(t):
    assert t >= 1
    table = []
    gates = 0
    for key in range(1 << (4*t)):
        row = [(key >> i) & 1 for i in range(4*t)]
        for _ in range(t):
            row = [(30 >> (4*a+2*b+c)) & 1 for a, b, c in zip(row, row[1:], row[2:])]
            gates += len(row)
        assert len(row) == 2*t
        table.append(sum(x << i for i, x in enumerate(row)))
    assert gates == (3*t*t-t)*(1 << (4*t))
    return table, gates


@dataclass
class PackedRow:
    first: int
    words: list
    width: int

    def get(self, index):
        offset = index-self.first
        return self.words[offset] if 0 <= offset < len(self.words) else 0

    def bit(self, position):
        index, offset = divmod(position, self.width)
        return (self.get(index) >> offset) & 1


def packed_shrinking(row, width, steps):
    """Independent Boolean rule formula, used for residuals and local controls."""
    for _ in range(steps):
        row = (((row << 1) ^ (row | (row >> 1))) >> 1) & ((1 << (width-2))-1)
        width -= 2
    return row


def lookup_count(n, t):
    q, remainder = divmod(n, t)
    return (q*q)//4+q+(int(remainder != 0)*((q+3)//4))


def evaluate_with_table(n, t, table):
    """Core used by the paid wrapper; tests may reuse one verified microtable."""
    assert n >= 0 and t >= 1 and len(table) == 1 << (4*t)
    width = 2*t
    half_mask = (1 << t)-1
    row = PackedRow(0, [1], width)
    q, remainder = divmod(n, t)
    lookups = 0
    layers = []
    for layer in range(1, q+1):
        time = layer*t
        radius = min(time, n-time)
        first, last = (-radius)//width, radius//width
        following = []
        for j in range(first, last+1):
            key = (row.get(j-1) >> t) | (row.get(j) << t) | ((row.get(j+1) & half_mask) << (3*t))
            value = table[key]
            lo = max(0, -radius-j*width)
            hi = min(width, radius+1-j*width)
            value &= ((1 << (hi-lo))-1) << lo
            following.append(value)
            lookups += 1
        row = PackedRow(first, following, width)
        layers.append({'time': time, 'radius': radius, 'output_blocks': len(following)})
    assert lookups == lookup_count(n, t)
    # At time q*t only [-remainder,remainder] can affect the target.
    # The same extraction works when q=0, using the known singleton row.
    final = sum(row.bit(x) << (x+remainder) for x in range(-remainder, remainder+1))
    answer = packed_shrinking(final, 2*remainder+1, remainder)
    assert answer in (0, 1)
    return answer, {'macro_lookups': lookups, 'residual_steps': remainder,
                    'residual_input_bits': 2*remainder+1, 'layers': layers}


def center(n):
    """Uniform paid algorithm; no persistent table, advice, or prior orbit cache."""
    if not isinstance(n, int) or n < 0:
        raise ValueError('Expected a nonnegative time index')
    if n == 0:
        return 1, {'table_entries': 0, 'table_rule_evaluations': 0, 'macro_lookups': 0}
    t = max(1, (n.bit_length()-1)//4)
    table, gates = build_table(t)
    bit, work = evaluate_with_table(n, t, table)
    work.update(time_step=t, output_width=2*t, table_entries=len(table), table_rule_evaluations=gates)
    return bit, work


def verify():
    tables = {}
    table_checks = construction_gates = 0
    for t in (1, 2, 3):
        table, gates = build_table(t)
        tables[t] = table
        construction_gates += gates
        for key, value in enumerate(table):
            assert packed_shrinking(key, 4*t, t) == value
            table_checks += 1
    times = (0, 1, 2, 3, 5, 7, 8, 9, 11, 12, 15, 16, 17, 23, 31, 47)
    cases = []
    for t, table in tables.items():
        for n in times:
            bit, work = evaluate_with_table(n, t, table)
            expected = packed_shrinking(1 << n, 2*n+1, n)
            assert bit == expected
            cases.append({'n': n, 't': t, 'bit': bit,
                          'macro_lookups': work['macro_lookups'], 'residual_steps': work['residual_steps']})
    # Exercise the paid entry point separately, with no table reused.
    paid = []
    for n in (0, 1, 16, 17, 31):
        bit, work = center(n)
        assert bit == packed_shrinking(1 << n, 2*n+1, n)
        paid.append({'n': n, 'table_entries': work['table_entries'],
                     'table_rule_evaluations': work['table_rule_evaluations'], 'macro_lookups': work['macro_lookups']})
    geometry_checks = 0
    for t in range(1, 9):
        for n in range(129):
            direct = 0
            for time in range(t, n+1, t):
                radius = min(time, n-time)
                direct += radius//(2*t)-((-radius)//(2*t))+1
            assert direct == lookup_count(n, t)
            geometry_checks += 1
    aspect_checks = 0
    for b in range(1, 33):
        for t in range(1, 33):
            assert (b+2*t)**2-8*b*t == (b-2*t)**2 >= 0
            aspect_checks += 1
    return {'complete_microtable_entries_checked': table_checks,
            'microtable_scalar_rule_evaluations': construction_gates,
            'macro_center_controls': cases, 'paid_wrapper_controls': paid,
            'exact_geometry_controls': geometry_checks,
            'aspect_ratio_identity_controls': aspect_checks,
            'largest_control_time': max(times),
            'table_checks_use_independent_rule_forms': 'Literal numbered-rule truth bits versus packed XOR/OR recurrence.',
            'scope': 'Small implementation controls, not an orbit-prefix dataset or empirical complexity fit. Asymptotic statements are proved in the report.'}


def main():
    result = {'verification': verify(),
              'uniform_word_RAM_upper_bound': 'O(n^2/log^2(n+2)) time and O(n) words, including fresh table construction.',
              'exact_table_entries': '2^(4t)', 'exact_scalar_evaluations_per_entry': '3t^2-t',
              'exact_lookup_count': 'floor(q^2/4)+q+1_(delta>0)*ceil(q/4), n=qt+delta, 0<=delta<t',
              'uniform_parameter': 't=max(1,floor(log2(n)/4)), output width b=2t',
              'restricted_model_lower_bound': 'Omega(n^2/log^2 n) only for exhaustive fixed-size macrotable tiling that explicitly materializes every block intersecting each retained cone cut.',
              'not_claimed': ['Turing-machine time improvement', 'sublinear P3 algorithm', 'lower bound for arbitrary algorithms', 'novelty of block-table simulation'],
              'source_sha256': {Path(__file__).name: hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}}
    path = Path(__file__).with_name('p3-macroblocks.json')
    path.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({'table_entries_verified': result['verification']['complete_microtable_entries_checked'],
                      'center_controls': len(result['verification']['macro_center_controls']),
                      'geometry_controls': result['verification']['exact_geometry_controls'],
                      'upper_bound': result['uniform_word_RAM_upper_bound'], 'artifact': str(path)}, indent=2))


if __name__ == '__main__':
    main()
