"""Independent numbered-rule controls for the all-iterate return theorem."""

import hashlib
import json
from collections import deque
from pathlib import Path


HERE = Path(__file__).resolve().parent
SECTIONS = {"A": ("A", "C"), "B": ("A", "C"), "C": ("B", "C")}
ITERATES = (1, 2, 3, 4, 5, 8)
MAX_WIDTH = 8
ARBITRARY_ISLANDS = (((1, 1), 1, 0), ((1, 0, 1), 2, 1), ((0, 1, 1), 3, 2))
ARBITRARY_WIDTH = 4
PAIR_STATE = {(0, 0): "A", (0, 1): "B", (1, 0): "C", (1, 1): "C"}


def numbered_step(row):
    return tuple(
        (30 >> (4 * row[i]
                + 2 * (row[i + 1] if i + 1 < len(row) else 0)
                + (row[i + 2] if i + 2 < len(row) else 0))) & 1
        for i in range(len(row))
    )


def literal_tail_action(tail, steps, width, value):
    row = tuple((value >> j) & 1 for j in reversed(range(width))) + tail
    for _ in range(steps):
        row = numbered_step(row)
    assert row[width:] == tail
    return sum(row[width - j - 1] << j for j in range(width))


def literal_tail_inverse_action(tail, steps, width, value):
    row = tuple((value >> j) & 1 for j in reversed(range(width))) + tail
    for _ in range(steps):
        previous = [0] * (len(row) + 2)
        for i in reversed(range(len(row))):
            candidates = [bit for bit in (0, 1)
                          if ((30 >> (4 * bit + 2 * previous[i + 1]
                                      + previous[i + 2])) & 1) == row[i]]
            assert len(candidates) == 1
            previous[i] = candidates[0]
        row = tuple(previous[:-2])
    assert row[width:] == tail
    return sum(row[width - j - 1] << j for j in range(width))


def literal_tail_return(tail, steps, width):
    output = [literal_tail_action(tail, steps, width, value)
              for value in range(1 << width)]
    assert len(set(output)) == len(output)
    return output


def literal_return(zero_count, steps, width):
    tail = () if zero_count is None else (0,) * zero_count + (1,)
    return literal_tail_return(tail, steps, width)


def mealy(state, value, width):
    out = 0
    for j in range(width):
        bit = (value >> j) & 1
        out |= (bit ^ (state != "A")) << j
        state = SECTIONS[state][bit]
    return out


def word_action(word, value, width):
    for state in reversed(word):
        value = mealy(state, value, width)
    return value


def inverse_word_action(word, value, width):
    for state in word:
        out = 0
        for j in range(width):
            bit = ((value >> j) & 1) ^ (state != "A")
            out |= bit << j
            state = SECTIONS[state][bit]
        value = out
    return value


def word_section(word, prefix):
    output = []
    for bit in prefix:
        sections = []
        for state in reversed(word):
            sections.append(SECTIONS[state][bit])
            bit ^= state != "A"
        output.append(bit)
        word = "".join(reversed(sections))
    return tuple(output), word


def orbit(generators):
    seen = {0}
    pending = deque([0])
    while pending:
        value = pending.popleft()
        for generator in generators:
            image = generator[value]
            if image not in seen:
                seen.add(image)
                pending.append(image)
    return seen


def witness(steps):
    packed = 1
    row = (0,) * (2 * steps) + (1,)
    for t in range(1, steps + 1):
        packed ^= (packed << 1) | (packed << 2)
        row = numbered_step(row)
        assert packed.bit_length() - 1 == 2 * t
        assert row == tuple((packed >> j) & 1 for j in reversed(range(len(row))))
    difference = packed ^ 1
    depth = (difference & -difference).bit_length() - 1
    assert 1 <= depth <= 2 * steps
    assert (packed - 1) & -(packed - 1) == 1 << depth
    return packed, depth


def check_nonzero(steps):
    divisor = 2 if steps % 2 == 0 else 1
    k, q = steps // divisor, 2 // divisor
    u, v, x, y = "CB" * k, "BC" * k, "CA" * k, "AC" * k
    image = literal_tail_action((0, 0, 1), 2 * k, 4 * k, 0)
    assert image == word_action(x, 0, 4 * k)
    assert image.bit_length() - 1 == 4 * k - 3
    image_y = literal_tail_action((1, 1, 1), 2 * k, 4 * k + 2, 0)
    assert image_y == word_action(y, 0, 4 * k + 2)
    assert image_y == image ^ ((image << 1) | (image << 2))
    assert word_section(u, (0,)) == ((0,), x)
    assert word_section(u, (1,)) == ((1,), v)
    assert word_section(v, (0,)) == ((0,), u)
    assert word_section(v, (1,)) == ((1,), y)
    d = (image & -image).bit_length() - 1
    assert (image_y & -image_y).bit_length() - 1 == d
    assert d <= 4 * k - 3
    active_u, active_v = (0,) * (d + 1), (1,) + (0,) * d
    depth = d + 1
    for word, vertex in ((u, active_u), (v, active_v)):
        output, section = word_section(word, vertex)
        assert output == vertex and word_action(section, 0, 1) == 1
    generators, tails = [], []
    for length in range(depth + 1):
        prefix = active_u[:length]
        output, section = word_section(u, prefix)
        assert output == prefix and len(section) == steps * q
        suffix = active_u[length:]
        j = len(suffix)
        suffix_value = sum(bit << i for i, bit in enumerate(suffix))
        for bit in (0, 1):
            assert word_action(section, suffix_value | (bit << j), j + 1) == (
                suffix_value | ((bit ^ 1) << j)
            )
        tail = tuple(reversed(prefix)) + (0, 1)
        row = tail
        for t in range(1, steps * q + 1):
            row = numbered_step(row)
            if t % steps == 0:
                assert (row == tail) == (t == steps * q)
        generators.append(section)
        tails.append(tail)

    for n in range(depth, depth + 5):
        prefix, current = (), u
        for _ in range(n - depth):
            bit = 1 if current == u else 0
            prefix += (bit,)
            current = word_section(current, (bit,))[1]
        vertex = prefix + (active_u if current == u else active_v)
        output, section = word_section(u, vertex)
        assert len(vertex) == n and output == vertex
        assert word_action(section, 0, 1) == 1

    levels = []
    for width in range(1, MAX_WIDTH + 1):
        permutations = []
        assert literal_tail_return((0, 1), steps * q, width) == [
            word_action(u, value, width) for value in range(1 << width)
        ]
        assert literal_tail_return((1, 1), steps * q, width) == [
            word_action(v, value, width) for value in range(1 << width)
        ]
        for tail, section in zip(tails, generators):
            literal = literal_tail_return(tail, steps * q, width)
            assert literal == [word_action(section, value, width)
                               for value in range(1 << width)]
            permutations.append(literal)
        size = len(orbit(permutations))
        assert size == 1 << width
        levels.append({"width": width, "zero_orbit_size": size})
    return {
        "p": steps,
        "k": k,
        "CA_power_at_zero": image,
        "CA_power_at_zero_highest_bit": 4 * k - 3,
        "least_common_G_power_period_q": q,
        "equal_zero_ray_valuations_of_x_y": d,
        "fixed_child_flip_vertex_length_D": depth,
        "active_vertex_u": "".join(map(str, active_u)),
        "active_vertex_v": "".join(map(str, active_v)),
        "nonzero_tail_prefixes_before_zero_suffix": ["".join(map(str, tail)) for tail in tails],
        "generator_words": generators,
        "alternating_padding_child_flip_checks": 5,
        "literal_and_mealy_level_controls": levels,
    }


def check_iterate(steps):
    packed, depth = witness(steps)
    g = "A" * steps
    v = (1,) + (0,) * (depth - 1)
    generators = []
    for k in range(depth + 1):
        prefix = v[:k]
        output, section = word_section(g, prefix)
        assert output == prefix and len(section) == steps
        suffix = v[k:]
        j = len(suffix)
        suffix_value = sum(bit << i for i, bit in enumerate(suffix))
        for bit in (0, 1):
            assert word_action(section, suffix_value | (bit << j), j + 1) == (
                suffix_value | ((bit ^ 1) << j)
            )
        generators.append(section)

    for n in range(depth, depth + 5):
        fixed_vertex = 1 << (n - depth)
        for bit in (0, 1):
            assert word_action(g, fixed_vertex | (bit << n), n + 1) == (
                fixed_vertex | ((bit ^ 1) << n)
            )
    assert word_section(g, (0,) * 5) == ((0,) * 5, g)

    levels = []
    for width in range(1, MAX_WIDTH + 1):
        permutations = []
        for k, section in enumerate(generators):
            literal = literal_return(None if k == 0 else k - 1, steps, width)
            symbolic = [word_action(section, value, width) for value in range(1 << width)]
            assert literal == symbolic
            permutations.append(literal)
        size = len(orbit(permutations))
        assert size == 1 << width
        levels.append({"width": width, "zero_orbit_size": size})

    return {
        "p": steps,
        "A_power_at_one": packed,
        "first_changed_bit_d": depth,
        "upper_bound_2p": 2 * steps,
        "fixed_prefix_nearest_boundary_first": "".join(map(str, v)),
        "single_one_tail_zero_counts": list(range(depth)),
        "zero_tail_included": True,
        "all_G_power_return_times": 1,
        "generator_words_in_increasing_prefix_length": generators,
        "fixed_child_flip_checks": depth + 1,
        "zero_padding_child_flip_checks": 5,
        "literal_and_mealy_level_controls": levels,
    }


def tail_period_and_word(tail, p):
    row, chronological = tail, []
    for q in range(1, (1 << len(tail)) + 1):
        for _ in range(p):
            pair = (row[0] if row else 0, row[1] if len(row) > 1 else 0)
            chronological.append(PAIR_STATE[pair])
            row = numbered_step(row)
        if row == tail:
            return q, "".join(reversed(chronological))
    raise AssertionError("A finite right-zero word must return")


def check_arbitrary_island(tail, p, cutoff):
    q, g = tail_period_and_word(tail, p)
    assert len(g) == p * q and set(g) != {"A"}
    certificates, permutations = [], []
    for r in range(ARBITRARY_WIDTH):
        for k in range(9):
            steps = p * q * (1 << k)
            probe_width = 24
            image = literal_tail_action(tail, steps, probe_width, 0)
            assert image == word_action(g * (1 << k), 0, probe_width)
            assert image != 0
            d = (image & -image).bit_length() - 1
            assert d >= k
            if d >= r + cutoff:
                break
        else:
            raise AssertionError("Selected finite control exceeded its depth budget")
        n = d - r
        value, period = 0, 0
        while True:
            value = word_action(g, value, n)
            period += 1
            if value == 0:
                break
            assert period < 1 << n
        assert (1 << k) % period == 0
        output, generator = word_section(g * period, (0,) * n)
        assert output == (0,) * n
        padded = (0,) * n + tail
        literal_period, literal_word = tail_period_and_word(padded, p)
        assert literal_period == q * period
        assert generator == literal_word
        multiplier = (1 << k) // period
        output, powered_section = word_section(g * (1 << k), (0,) * n)
        assert output == (0,) * n
        assert powered_section == generator * multiplier
        for bit in (0, 1):
            source, target = bit << r, (bit ^ 1) << r
            assert word_action(powered_section, source, r + 1) == target
            assert literal_tail_action(padded, steps, r + 1, source) == target
        literal = literal_tail_return(padded, p * literal_period, ARBITRARY_WIDTH)
        assert literal == [word_action(generator, value, ARBITRARY_WIDTH)
                           for value in range(1 << ARBITRARY_WIDTH)]
        permutations.append(literal)
        certificates.append({
            "parent_depth_r": r,
            "power_exponent_k": k,
            "zero_image_valuation_d_k": d,
            "padding_n": n,
            "prefix_orbit_length_P_n": period,
            "least_padded_H_period": literal_period,
            "least_return_elementary_updates": p * literal_period,
            "power_of_least_return": multiplier,
            "powered_elementary_updates": steps,
        })
    level_sizes = []
    for width in range(1, ARBITRARY_WIDTH + 1):
        mask = (1 << width) - 1
        restrictions = [[image & mask for image in perm[:1 << width]]
                        for perm in permutations]
        size = len(orbit(restrictions))
        assert size == 1 << width
        level_sizes.append({"width": width, "zero_orbit_size": size})
    return {
        "tail_before_zero_suffix": "".join(map(str, tail)),
        "p": p,
        "padding_cutoff_N": cutoff,
        "base_least_H_period_q": q,
        "base_return_word": g,
        "fixed_child_flip_certificates": certificates,
        "literal_and_mealy_level_controls": level_sizes,
    }


def check_correction_depth(k):
    smaller_period, period = 1 << k, 1 << (k + 1)
    earlier_image = literal_tail_action((1,), smaller_period, 2 * smaller_period, 0)
    assert earlier_image == word_action("C" * smaller_period, 0, 2 * smaller_period)
    n = (earlier_image & -earlier_image).bit_length() - 1
    tail, longer_tail = (0,) * n + (1,), (0,) * (n + 1) + (1,)
    q, return_word = tail_period_and_word(tail, 1)
    longer_q, longer_word = tail_period_and_word(longer_tail, 1)
    assert q == smaller_period and longer_q == period
    prefix, powered_word = word_section("C" * period, (0,) * n)
    assert prefix == (0,) * n and powered_word == return_word * 2
    prefix, section_word = word_section("C" * period, (0,) * (n + 1))
    assert prefix == (0,) * (n + 1) and section_word == longer_word
    full_image = literal_tail_action((1,), period, 2 * period, 0)
    assert full_image == word_action("C" * period, 0, 2 * period)
    assert full_image.bit_length() - 1 == 2 * period - 1
    u, v = full_image >> n, full_image >> (n + 1)
    changed_bit = 2 * period - 1 - n
    assert u.bit_length() - 1 == changed_bit
    assert v.bit_length() - 1 == changed_bit - 1
    assert 2 * period - n >= period + 1
    width = 2 * period + 1
    assert literal_tail_action(tail, period, width, 0) == u
    assert literal_tail_action(longer_tail, period, width, 0) == v
    assert word_action(powered_word, 0, width) == u
    assert word_action(section_word, 0, width) == v
    for sentinel in (0, 1 << (2 * period)):
        source, target = u | sentinel, v | sentinel
        literal_preimage = literal_tail_inverse_action(tail, period, width, source)
        symbolic_preimage = inverse_word_action(powered_word, source, width)
        assert literal_preimage == symbolic_preimage
        if sentinel == 0:
            assert literal_preimage == 0
        literal_image = literal_tail_action(longer_tail, period, width, literal_preimage)
        symbolic_image = word_action(section_word, symbolic_preimage, width)
        assert literal_image == symbolic_image == target
        assert ((source ^ target) >> changed_bit) & 1
    return {
        "k": k,
        "padding_n_equals_d_k": n,
        "least_period_P_n": q,
        "least_period_P_n_plus_one": longer_q,
        "correction_input_u_hex": hex(u),
        "correction_output_v_hex": hex(v),
        "changed_bit": changed_bit,
        "finitary_depth_lower_bound": changed_bit + 1,
        "finitary_depth_upper_bound": 2 * period,
        "first_guaranteed_untouched_bit_checked": 2 * period,
        "literal_inverse_and_Mealy_correction_checks": 2,
    }


def check_odd_power(s, word, tail, steps):
    image = literal_tail_action(tail, steps, 2 * steps, 0)
    assert image == word_action(word, 0, 2 * steps) and image > 0
    d = (image & -image).bit_length() - 1
    levels = []
    for width in range(1, MAX_WIDTH + 1):
        a = literal_tail_return((), 1, width)
        a_s = literal_tail_return((), s, width)
        g = literal_tail_return(tail, steps, width)
        assert a_s == [word_action("A" * s, value, width) for value in range(1 << width)]
        assert g == [word_action(word, value, width) for value in range(1 << width)]
        recovered = list(range(1 << width))
        inverse_exponent = pow(s, -1, 1 << width)
        for _ in range(inverse_exponent):
            recovered = [a_s[value] for value in recovered]
        assert recovered == a
        zero_orbit = orbit([a_s, g])
        expected = 1 << max(0, width - d)
        assert len(zero_orbit) == expected
        assert all(value % (1 << min(d, width)) == 0 for value in zero_orbit)
        levels.append({"width": width, "zero_orbit_size": len(zero_orbit),
                       "odd_power_inverse_exponent": inverse_exponent})
    return {"odd_power_s": s, "positive_word_g": word,
            "tail_before_zero_suffix": "".join(map(str, tail)),
            "literal_return_steps": steps, "first_changed_zero_ray_bit_d": d,
            "literal_and_mealy_level_controls": levels}


def check_even_power_group():
    assert word_section("AA", (0, 0)) == ((0, 0), "AA")
    assert word_section("CC", (0, 0)) == ((0, 0), "CA")
    assert word_section("AA", (1, 1)) == ((1, 1), "BC")
    assert word_section("C", (1, 1)) == ((0, 0), "C")
    assert word_section("CBCB", (0, 0)) == ((0, 0), "CCBA")
    assert word_action("CCBA", 0, 1) == 1
    for depth in range(3, MAX_WIDTH):
        vertex = (0,) * (depth - 3) + (1, 0, 0)
        assert word_section("AA", vertex) == (vertex, "CA")
        packed = 1 << (depth - 3)
        for bit in (0, 1):
            assert literal_tail_action((), 2, depth + 1, packed | (bit << depth)) == (
                packed | ((bit ^ 1) << depth)
            )
    levels = []
    for width in range(1, MAX_WIDTH + 1):
        a2 = literal_tail_return((), 2, width)
        c = literal_tail_return((1,), 1, width)
        ca = literal_tail_return((0, 0, 1), 2, width)
        cb = literal_tail_return((0, 1), 2, width)
        for word, literal in (("AA", a2), ("C", c), ("CA", ca), ("CB", cb)):
            assert literal == [word_action(word, value, width) for value in range(1 << width)]
        h_orbit = orbit([a2, c])
        expected = 2 if width == 1 else 1 << (width - 1)
        assert len(h_orbit) == expected
        assert len(orbit([a2, ca, cb])) == 1 << width
        if width >= 2:
            assert all((value & 1) == ((value >> 1) & 1) for value in h_orbit)
            inverse_a2, inverse_c = [0] * (1 << width), [0] * (1 << width)
            for value in range(1 << width):
                inverse_a2[a2[value]] = value
                inverse_c[c[value]] = value
            assert [ca[inverse_a2[value]] for value in range(1 << width)] == [
                4 * (value // 4) + ((value - 1) % 4) for value in range(1 << width)
            ]
            c2 = [c[c[value]] for value in range(1 << width)]
            conjugate = [c[a2[inverse_c[value]]] for value in range(1 << width)]
            mask = (1 << (width - 2)) - 1
            for value in range(1 << (width - 2)):
                for permutation, section in ((a2, a2), (c2, ca), (conjugate, cb)):
                    output = permutation[value << 2]
                    assert output % 4 == 0 and output >> 2 == section[value] & mask
            if width >= 3:
                for bit in (0, 1):
                    assert cb[cb[bit << 2]] & 7 == (bit ^ 1) << 2
        levels.append({"width": width, "H_zero_orbit_size": len(h_orbit),
                       "J_zero_orbit_size": 1 << width})
    return {"H_generators": ["AA", "C"], "J_section_generators": ["AA", "CA", "CB"],
            "stabilizer_section_identities_checked": 3,
            "padded_A_squared_child_flip_depths": list(range(3, MAX_WIDTH)),
            "literal_and_mealy_level_controls": levels}


def numbered_carry_word(word, value, width):
    boundary = {"A": (0, 0), "B": (0, 1), "C": (1, 0)}
    for state in reversed(word):
        near, far = boundary[state]
        output = 0
        for j in range(width):
            bit = (value >> j) & 1
            output |= ((30 >> (4 * bit + 2 * near + far)) & 1) << j
            near, far = bit, near
        value = output
    return value


def check_doubling_certificate(power, word, cap):
    packed, depth = witness(power)
    words = ["A" * power, word]
    permutations = []
    for generator in words:
        literal = [numbered_carry_word(generator, value, cap)
                   for value in range(1 << cap)]
        assert literal == [word_action(generator, value, cap)
                           for value in range(1 << cap)]
        assert set(literal) == set(range(1 << cap))
        permutations.append(literal)
    levels, level_orbits, ratios = [], [], []
    for width in range(cap + 1):
        mask = (1 << width) - 1
        restricted = [[permutation[value] & mask for value in range(1 << width)]
                      for permutation in permutations]
        for permutation, full in zip(restricted, permutations):
            assert set(permutation) == set(range(1 << width))
            assert all((full[value] & mask) == permutation[value & mask]
                       for value in range(1 << cap))
        reached = orbit(restricted)
        for permutation in restricted:
            assert {permutation[value] for value in reached} == reached
        if width:
            parent_mask = (1 << (width - 1)) - 1
            fibers = {parent: 0 for parent in level_orbits[-1]}
            for value in reached:
                fibers[value & parent_mask] += 1
            assert len(set(fibers.values())) == 1
            ratio = next(iter(fibers.values()))
            assert ratio in (1, 2)
            ratios.append(ratio)
        level_orbits.append(reached)
        levels.append({"width": width, "zero_orbit_size": len(reached)})
    starts = [m for m in range(cap - depth + 1)
              if ratios[m:m + depth] == [2] * depth]
    assert starts, (power, word, cap, levels)
    start = starts[0]
    terminal = start + depth
    prefix_orbit = level_orbits[start]
    saturated = {prefix | (suffix << start)
                 for prefix in prefix_orbit for suffix in range(1 << depth)}
    assert level_orbits[terminal] == saturated
    for width in range(terminal, cap + 1):
        assert level_orbits[width] == {
            prefix | (suffix << start)
            for prefix in prefix_orbit for suffix in range(1 << (width - start))
        }
    for width in range(depth, cap + 1):
        vertex = 1 << (width - depth)
        for bit in (0, 1):
            value = vertex | (bit << width)
            assert numbered_carry_word("A" * power, value, width + 1) == (
                vertex | ((bit ^ 1) << width)
            )
    if (power, word) == (2, "C"):
        for width in range(2, cap + 1):
            assert level_orbits[width] == {
                value for value in range(1 << width)
                if (value & 1) == ((value >> 1) & 1)
            }
    if (power, word) == (2, "BA"):
        frozen = (1 << 1) | (1 << 2) | (1 << 5)
        for width in range(cap + 1):
            assert level_orbits[width] == {
                value for value in range(1 << width) if not value & frozen
            }
        assert permutations[1] == [value ^ 1 for value in permutations[0]]
    return {
        "A_power": power,
        "other_generator": word,
        "A_power_at_one": packed,
        "D": depth,
        "enumeration_cap": cap,
        "first_certificate_start_M": start,
        "certificate_terminal_depth": terminal,
        "orbit_at_M": sorted(prefix_orbit),
        "terminal_orbit_size": len(saturated),
        "terminal_orbit_sha256": hashlib.sha256(
            json.dumps(sorted(saturated), separators=(",", ":")).encode()
        ).hexdigest(),
        "complete_permutation_comparisons": 2 * (1 << cap),
        "levels": levels,
        "all_depth_consequence": "Every later orbit is exactly the full preimage of orbit_at_M.",
    }


def check_rule90_doubling_control():
    cap = 10
    literal = []
    for value in range(1 << cap):
        near = far = output = 0
        for j in range(cap):
            bit = (value >> j) & 1
            output |= ((90 >> (4 * bit + 2 * near + far)) & 1) << j
            near, far = bit, near
        literal.append(output)
        assert output == (value ^ (value << 2)) & ((1 << cap) - 1)
    levels, ratios, previous = [], [], 1
    for width in range(cap + 1):
        mask = (1 << width) - 1
        generators = [[literal[value] & mask for value in range(1 << width)],
                      [(value ^ 1) & mask for value in range(1 << width)]]
        assert all(set(generator) == set(range(1 << width))
                   for generator in generators)
        reached = orbit(generators)
        frozen = sum(1 << j for j in range(1, width, 2))
        assert reached == {value for value in range(1 << width) if not value & frozen}
        assert len(reached) == 1 << ((width + 1) // 2)
        if width:
            ratios.append(len(reached) // previous)
        previous = len(reached)
        levels.append({"width": width, "zero_orbit_size": len(reached)})
    assert not any(ratios[j:j + 2] == [2, 2] for j in range(len(ratios) - 1))
    for depth in range(2, cap + 1):
        vertex = 1 << (depth - 2)
        for bit in (0, 1):
            value = vertex | (bit << depth)
            near = far = output = 0
            for j in range(depth + 1):
                input_bit = (value >> j) & 1
                output |= ((90 >> (4 * input_bit + 2 * near + far)) & 1) << j
                near, far = input_bit, near
            assert output == vertex | ((bit ^ 1) << depth)
    return {"generators": ["A90(x)=x XOR (x<<2)", "tau(x)=x XOR 1"],
            "D": 2, "levels": levels,
            "padded_child_flip_depths_checked": list(range(2, cap + 1)),
            "no_two_consecutive_doublings": True,
            "written_all_depth_orbit": "Exactly the words with all odd-index bits zero."}


def main():
    for bit in (0, 1):
        for a in (0, 1):
            for b in (0, 1):
                state = PAIR_STATE[a, b]
                assert ((30 >> (4 * bit + 2 * a + b)) & 1) == bit ^ (state != "A")
                assert SECTIONS[state][bit] == PAIR_STATE[bit, a]

    cases = [check_iterate(p) for p in ITERATES]
    nonzero_cases = [check_nonzero(p) for p in ITERATES]
    arbitrary_cases = [check_arbitrary_island(*case) for case in ARBITRARY_ISLANDS]
    correction_cases = [check_correction_depth(k) for k in range(5)]
    odd_cases = [check_odd_power(*case) for case in
                 ((1, "C", (1,), 1), (3, "CB", (0, 1), 2), (5, "CC", (1,), 2))]
    even_control = check_even_power_group()
    doubling_cases = [check_doubling_certificate(*case) for case in
                      ((2, "C", 5), (2, "BA", 9), (4, "BCB", 12), (8, "BCB", 14))]
    rule90_control = check_rule90_doubling_control()
    assert literal_return(0, 4, 1) == [0, 1]
    assert literal_return(2, 4, 1) == [0, 1]
    receipt = {
        "status": "passed",
        "scope": {
            "uniform_theorem": "Written proofs for every p>=1 and finite binary level, including every nonzero finite island after every padding cutoff; finite-run bootstrap and entropy gap for every subgroup containing A^s.",
            "finite_controls": "Literal numbered Rule 30 versus Mealy sections for the listed p and widths 1 through 8; three arbitrary-island cutoff controls through width 4; correction-depth witnesses k=0 through 4; three odd-power controls and the exact even-power stabilizer control through width 8. Four complete finite orbit certificates, with separate numbered-rule and Mealy implementations, discharge the finite-run theorem for their specified groups; the largest enumeration is depth 14. The Rule90 negative control is checked through depth 10.",
            "support_extension": "The written zero-law permutation and odd-zero-cycle rigidity proofs are not inferred from finite group controls.",
            "open": "Realization in one hidden-vertex class of a prescribed invariant sofic support; P1, P2, P3.",
            "not_claimed": "Finite-index containment, polynomial connecting word lengths, or one finite all-level family in the arbitrary-island theorem.",
        },
        "cases": cases,
        "nonzero_only_cases": nonzero_cases,
        "arbitrary_island_cutoff_cases": arbitrary_cases,
        "unbounded_correction_depth_cases": correction_cases,
        "odd_power_orbit_cases": odd_cases,
        "even_power_orbit_control": even_control,
        "finite_doubling_certificates": doubling_cases,
        "rule90_doubling_control": rule90_control,
        "negative_control": "At p=4 the earlier tails 10^infinity and 0010^infinity both have root-fixing return actions.",
        "sha256": {
            name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
            for name in ("RESULTS-ALL-ITERATE-RETURNS.md", "verify_all_iterate_returns.py")
        },
    }
    (HERE / "all_iterate_returns_verification.json").write_text(
        json.dumps(receipt, indent=2, sort_keys=True) + "\n"
    )
    print(json.dumps({"status": "passed", "iterates": list(ITERATES),
                      "max_width": MAX_WIDTH, "cases": len(cases),
                      "arbitrary_island_cases": len(arbitrary_cases),
                      "correction_depth_cases": len(correction_cases),
                      "odd_power_cases": len(odd_cases), "even_power_control": True,
                      "complete_doubling_certificates": len(doubling_cases),
                      "rule90_doubling_control": True}))


if __name__ == "__main__":
    main()
