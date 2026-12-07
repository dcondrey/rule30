"""All-length regular-profile propagation for robust compressed messages.

The candidate profiles were suggested by a finite n32 run. Their propagation
is proved here for every cropped length and, in the stable phases, every
universal-prefix length a>=5. A finite subset-automaton closure replaces any
length sampling. The separate message_wave_seed.py supplies the initial
all-depth profile premise; this file certifies the propagation implication.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
from message_channel_dp import window_step

SOURCE = HERE / "message-channel-dp.json"
OUT = HERE / "regular-message-wave.json"
WALL_SECONDS, PRODUCT_VERTEX_CAP = 30, 10000


def universal_mask(k):
    return (1 << (2*4**k))-1


def extract_profile(masks, k):
    """Propose U^a I T^omega; the subsequent certificate proves propagation."""
    full = universal_mask(k)
    a = 0
    while a < len(masks) and masks[a] == full:
        a += 1
    pins = set(masks[-2:])
    assert len(pins) == 2 and full not in pins
    for cut in range(a, len(masks)-3):
        if (all(x in pins for x in masks[cut:])
                and all(x != y for x, y in zip(masks[cut:], masks[cut+1:]))):
            interface, tail = tuple(masks[a:cut]), tuple(masks[cut:cut+2])
            assert all(masks[i] == (full if i < a else
                                   interface[i-a] if i < cut else tail[(i-cut) % 2])
                       for i in range(len(masks)))
            return a, interface, tail
    raise AssertionError("No proposed alternating-tail profile")


def display_profile(profile):
    a, interface, tail = profile
    return {"universal_prefix": a, "interface_masks": list(map(hex, interface)),
            "alternating_tail_masks": list(map(hex, tail))}


def direct_window(incoming, word):
    """Separate local recurrence check for every generated channel edge."""
    previous, pairs = incoming
    rows = [[pair >> 1, pair & 1] for pair in pairs]
    output = [0, 0, 0, 0]
    for j, symbol in enumerate(word):
        a, b = symbol >> 1, symbol & 1
        following = []
        for x, (old_a, old_b) in enumerate(rows):
            new_b = b ^ (previous | old_b)
            new_a = a ^ (new_b | old_a)
            output[x] |= (2*new_a+new_b) << (2*j)
            following.append([new_a, new_b])
        previous, rows = a, following
    return tuple(output)


def build_context_graph(k, old_a0):
    """Close every matured context, retaining all four common-input branches."""
    initial = {((old_a0, (0, 1, 2, 3)), ())}
    for _ in range(k-1):
        initial = {window_step(c, x, k)[0] for c in initial for x in range(4)}
    states = sorted(initial)
    ids = {state: i for i, state in enumerate(states)}
    edges = []
    for context in states:
        local = []
        for symbol in range(4):
            following, new_windows = window_step(context, symbol, k)
            word = context[1]+(symbol,)
            assert len(word) == k and new_windows == direct_window(context[0], word)
            if following not in ids:
                ids[following] = len(states)
                states.append(following)
            old_window = sum(x << (2*j) for j, x in enumerate(word))
            required = 0
            for branch, new_window in enumerate(new_windows):
                required |= 1 << ((branch >> 1)+2*new_window)
            local.append((ids[following], old_window, required))
        edges.append(local)
    initial_subset = sum(1 << ids[state] for state in initial)
    return {"width": k, "old_A0": old_a0, "states": states, "edges": edges,
            "initial_subset": initial_subset,
            "local_edges_independently_checked": 4*len(states)}


def paired_profile_generator(k, before, after, arbitrary_prefix=False):
    """Every finite path is accepted, including crops within the interface.

    A stable generator emits (U,U)^a with any a>=5, then the paired interface
    and a paired period-two tail. A transient generator fixes its prefix.
    """
    a, interface, tail = before
    b, next_interface, next_tail = after
    delta = b-a
    assert delta >= 0
    if arbitrary_prefix:
        assert a == 5
    full = universal_mask(k)

    def input_mask(i):
        return interface[i] if i < len(interface) else tail[(i-len(interface)) % 2]

    def output_mask(i):
        if i < delta:
            return full
        i -= delta
        return (next_interface[i] if i < len(next_interface)
                else next_tail[(i-len(next_interface)) % 2])

    length = max(len(interface), delta+len(next_interface))
    letters = [(input_mask(i), output_mask(i)) for i in range(length+2)]
    edges = [[] for _ in range(a+length+2)]
    for i in range(a):
        edges[i].append((i+1, full, full))
    if arbitrary_prefix:
        edges[a].append((a, full, full))
    for i in range(length):
        edges[a+i].append((a+i+1, *letters[i]))
    edges[a+length].append((a+length+1, *letters[length]))
    edges[a+length+1].append((a+length, *letters[length+1]))
    return {"edges": edges, "all_states_accepting": True,
            "universal_prefix_minimum": a, "arbitrary_extra_prefix": arbitrary_prefix,
            "output_prefix_increment": delta,
            "before": display_profile(before), "after": display_profile(after)}


def prove_inclusion(context_graph, generator, deadline):
    """Close (generator state, requested-window-marked, reachable context set).

    At a marked position, retain only edges realizing the requested OLD bag
    assignment. The reachable subset remains the exact set of witnesses for
    every processed input-mask prefix. An empty marked subset would refute
    inclusion for the corresponding finite cropped profile.
    """
    k, old_a0 = context_graph["width"], context_graph["old_A0"]
    graph, initial = context_graph["edges"], context_graph["initial_subset"]
    transitions = {}

    def images(subset, mask):
        key = subset, mask
        if key in transitions:
            return transitions[key]
        unrestricted, by_old_window = 0, {}
        remaining = subset
        while remaining:
            bit = remaining & -remaining
            remaining -= bit
            for target, old_window, required in graph[bit.bit_length()-1]:
                if required & mask == required:
                    target_bit = 1 << target
                    unrestricted |= target_bit
                    by_old_window[old_window] = by_old_window.get(old_window, 0) | target_bit
        transitions[key] = unrestricted, by_old_window
        return transitions[key]

    states = [(0, False, initial)]
    ids = {states[0]: 0}
    edge_hash = hashlib.sha256()
    edge_count = 0
    for source_id, (g, marked, subset) in enumerate(states):
        assert time.monotonic() < deadline, "Incomplete: regular-wave wall cap"
        for next_g, input_mask, output_mask in generator["edges"][g]:
            all_images, restricted = images(subset, input_mask)
            choices = [(marked, all_images, -1)]
            if not marked:
                choices.extend((True, restricted.get(z, 0), z) for z in range(4**k)
                               if (output_mask >> (old_a0+2*z)) & 1)
            for next_marked, next_subset, requested in choices:
                assert not next_marked or next_subset, {
                    "failure": "empty marked subset", "width": k, "old_A0": old_a0,
                    "source_state": (g, marked, hex(subset)),
                    "input_mask": hex(input_mask), "output_mask": hex(output_mask),
                    "requested_old_window": requested}
                target = next_g, next_marked, next_subset
                if target not in ids:
                    assert len(states) < PRODUCT_VERTEX_CAP, "Incomplete: regular-wave vertex cap"
                    ids[target] = len(states)
                    states.append(target)
                edge_count += 1
                edge_hash.update(f"{source_id},{ids[target]},{requested};".encode())
    assert len(ids) == len(states)
    assert all(subset for _, marked, subset in states if marked)
    return {"complete_reachable_closure": True, "vertex_count": len(states),
            "labeled_edge_count": edge_count, "transition_sha256": edge_hash.hexdigest(),
            "empty_marked_subsets": 0, "cached_subset_images": len(transitions),
            "reachable_vertices": [[g, marked, hex(subset)] for g, marked, subset in states]}


def main():
    started = time.monotonic()
    deadline = started+WALL_SECONDS
    candidates = json.loads(SOURCE.read_text())
    graphs, widths, cases = {}, [], []
    for run in candidates["robust_probes"]:
        if run["depth"] != 32:
            continue
        k = run["bag_width"]
        records = [run["seed_records"][-1]]+run["universal_records"]
        profiles = [extract_profile([int(x, 16) for x in record["table_support_hex"]], k)
                    for record in records[:11]]
        assert profiles[0][0] == 2 and profiles[5][0] == 5 and profiles[10][0] == 8
        assert profiles[0][1:] == profiles[5][1:] == profiles[10][1:]
        increments = [profiles[i+1][0]-profiles[i][0] for i in range(5, 10)]
        assert sum(increments) == 3
        width_record = {"width": k, "seed_existential_steps": run["seed_existential_steps"],
                        "proposed_profiles_R0_through_R10": list(map(display_profile, profiles)),
                        "stable_prefix_increments": increments,
                        "stable_cycle_length": 5, "stable_cycle_prefix_gain": 3,
                        "initial_profile_validity_checked_elsewhere": "message-wave-seed.json"}
        widths.append(width_record)
        for old_a0 in (0, 1):
            name = f"k{k}_A0_{old_a0}"
            graph = build_context_graph(k, old_a0)
            graphs[name] = {
                "width": k, "old_A0": old_a0, "states": graph["states"],
                "initial_subset_hex": hex(graph["initial_subset"]),
                "edges": [[[target, word, hex(mask)] for target, word, mask in local]
                          for local in graph["edges"]],
                "local_edges_independently_checked": graph["local_edges_independently_checked"],
            }
            for i in range(10):
                before, after = profiles[i], profiles[i+1]
                arbitrary = i >= 5
                if arbitrary:
                    delta = after[0]-before[0]
                    before = 5, before[1], before[2]
                    after = 5+delta, after[1], after[2]
                generator = paired_profile_generator(k, before, after, arbitrary)
                certificate = prove_inclusion(graph, generator, deadline)
                cases.append({"width": k, "old_A0": old_a0, "profile_transition": [i, i+1],
                              "kind": "all_a_ge_5" if arbitrary else "fixed_initial_prefix",
                              "context_graph": name, "generator": generator,
                              "certificate": certificate})
    assert len(cases) == 40 and {row["width"] for row in widths} == {2, 3}
    sources = (Path(__file__), HERE / "message_channel_dp.py", SOURCE)
    result = {
        "schema": "rule30.regular-message-wave.v1", "complete": True,
        "scope": {"all_cropped_lengths_profile_propagation_proved": True,
                  "all_universal_prefix_lengths_a_ge_5_proved": True,
                  "fixed_initial_transients_proved": True,
                  "initial_seed_profile_reproved_here": False,
                  "Rule30_mortality_proved": False, "period_two_excluded": False},
        "operator": "R(f)=C(min_x f(delta(q,x))), where C is the canonical min-of-contiguous-bags majorant",
        "proof": [
            "Each homogeneous context edge reads one shared old temporal pair and records all four transformed window assignments. Its required-mask bits therefore impose every input branch simultaneously.",
            "The matured initial context sets enumerate exactly the unrestricted first k-1 old temporal pairs, separately for the retained old A0 bit.",
            "The regular generator emits every paired input/output profile under consideration. Its universal-prefix loop ranges over every a>=5, and its two-state tail loop ranges over every further length. Every generator state accepts, so crops inside the prefix or interface are included.",
            "A marked product transition requests one old bag assignment allowed by the proposed output mask. The evolving subset consists exactly of all old-column prefixes realizing that request and every processed input-profile constraint on all four transformed branches.",
            "Exhaustive finite closure finds no empty marked subset. At any accepted cropped length every requested output-table entry therefore has a complete common-old-column witness. This proves componentwise table inclusion and hence the pointwise profile inclusion R(input)>=output.",
            "The first five inclusions move the universal prefix from two bags to five. Every subsequent five-phase cycle moves it three bags farther, uniformly for every starting prefix length a>=5. Any fixed finite crop eventually consists entirely of universal bags.",
        ],
        "conditional_wave_time_bound": {
            "number_of_bags": "m=n-k+1",
            "robust_steps_after_initial_profile": "5+5*ceil(max(0,m-5)/3)",
            "premise": "The seed support dominates the recorded R0 profile at the desired temporal depth; see message-wave-seed.json.",
            "conclusion": "At that depth the robust iterate is identically one by this many steps. Combined with the seed certificate, the normalized compressed-message floor is 4^(-B).",
        },
        "widths": widths, "context_graphs": graphs, "inclusion_certificates": cases,
        "exhaustion_statistics": {
            "products_closed": len(cases),
            "total_product_vertices": sum(row["certificate"]["vertex_count"] for row in cases),
            "total_labeled_edges": sum(row["certificate"]["labeled_edge_count"] for row in cases),
            "largest_product_vertices": max(row["certificate"]["vertex_count"] for row in cases),
            "empty_marked_subsets": 0,
        },
        "caps": {"wall_seconds": WALL_SECONDS, "vertices_per_product": PRODUCT_VERTEX_CAP},
        "source_sha256": {str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in sources},
    }
    assert time.monotonic() < deadline
    OUT.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"output": str(OUT), **result["exhaustion_statistics"],
                      "all_length_profile_propagation_proved": True,
                      "initial_seed_profile_reproved_here": False,
                      "seconds": round(time.monotonic()-started, 3)}))


if __name__ == "__main__":
    main()
