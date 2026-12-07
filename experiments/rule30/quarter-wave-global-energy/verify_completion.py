from pathlib import Path
import argparse
import hashlib
import json


ROOT = Path(__file__).resolve().parent
WORD = "110011011000"


def periodic_step(bits):
    n = len(bits)
    return [bits[j] ^ (bits[(j - 1) % n] | bits[(j - 2) % n])
            for j in range(n)]


def right_step(bits):
    return [value ^ ((bits[j - 1] if j else 0)
                     | (bits[j - 2] if j > 1 else 0))
            for j, value in enumerate(bits)]


def inverse_step(bits):
    out = []
    for value in bits:
        out.append(value ^ ((out[-1] if out else 0)
                            | (out[-2] if len(out) > 1 else 0)))
    return out


def physical_step(ones):
    candidates = {j + d for j in ones for d in (-1, 0, 1)}
    return {j for j in candidates
            if ((j - 1 in ones) ^ ((j in ones) or (j + 1 in ones)))}


def packed_right_step(row, mask):
    return (row ^ ((row << 1) | (row << 2))) & mask


def census(n):
    mask = (1 << n) - 1

    def step(row):
        one = ((row << 1) | (row >> (n - 1))) & mask
        two = ((row << 2) | (row >> (n - 2))) & mask
        return row ^ (one | two)

    known = {0: 0}
    hits = []
    for odds in range(1 << (n // 2)):
        row = sum(1 << j for j in range(0, n, 4))
        row += sum(((odds >> (j // 2)) & 1) << j for j in range(1, n, 2))
        initial = row
        history = []
        visited = set()
        while row not in known and row not in visited:
            visited.add(row)
            history.append(row)
            row = step(row)
        depth = known.get(row, -1)
        for past in reversed(history):
            depth = depth + 1 if depth >= 0 else -1
            known[past] = depth
        if known[initial] >= 0:
            hits.append({"word": format(initial, f"0{n}b")[::-1],
                         "zero_time": known[initial]})
    return {"period": n, "coherent_words": 1 << (n // 2), "hits": hits}


def rectangle_controls():
    """Small independent controls; the uniform quantifier is proved in §7."""
    m = 1
    depth = 4 * m + 1
    time = 1 << depth
    center = time - 2 * m - 1
    snapshots = {}
    ones = {0}
    for t in range(time + m + 1):
        if t in (time - 1, time, time + 1):
            snapshots[t] = ones.copy()
        # Independent numbered-rule lookup, in physical coordinates.
        ones = {j for j in range(-t - 1, t + 2)
                if (30 >> ((int(j - 1 in ones) << 2)
                           | (int(j in ones) << 1)
                           | int(j + 1 in ones))) & 1}
    initial_interval = list(range(center - 2 * m, center + 2 * m + 1))
    columns = list(range(center - m, center + m + 1))
    assert initial_interval == list(range(27, 32))
    assert not any(j in snapshots[time] for j in initial_interval)
    rectangle = [[int(j in snapshots[t]) for j in columns]
                 for t in range(time, time + m + 1)]
    assert rectangle == [[0, 0, 0], [0, 0, 0]]
    wrong_onset = [int(j in snapshots[time - 1]) for j in initial_interval]
    assert wrong_onset == [1] * 5
    for t in range(time, time + m + 1):
        for j in columns:
            assert 0 < j < t
            assert m + 1 <= t - j <= 4 * m + 1

    # Finite integer arrays test the spatial-face orientation independently.
    a, b = columns[0], columns[-1]
    u = {(j, t): j * j + 2 * j * t - 3 * t
         for j in columns for t in range(time, time + m + 2)}
    v = {(j, t): j * t * t - 2 * j + 5
         for j in range(a, b + 2) for t in range(time, time + m + 1)}
    bulk = sum(u[j, t + 1] - u[j, t] + v[j + 1, t] - v[j, t]
               for j in columns for t in range(time, time + m + 1))
    temporal_faces = sum(u[j, time + m + 1] - u[j, time] for j in columns)
    spatial_faces = sum(v[b + 1, t] - v[a, t]
                        for t in range(time, time + m + 1))
    assert bulk == temporal_faces + spatial_faces
    assert spatial_faces != 0
    assert bulk != temporal_faces - spatial_faces
    assert len(u) == 9 and len(v) == 8
    return {
        "status": "verified",
        "proof_scope": "All m>=1 follows from prefix-period and radius-one proofs in RESULTS section 7; this checks only m=1 and the finite summation convention.",
        "m": m, "return_depth": depth, "time": time, "center": center,
        "initial_zero_interval": [initial_interval[0], initial_interval[-1]],
        "rectangle_columns": [a, b], "rectangle_times": [time, time + m],
        "rectangle_rows": rectangle,
        "wrong_onset_rejected": {"time": time - 1, "row": wrong_onset},
        "face_identity": {"bulk": bulk, "temporal_faces": temporal_faces,
                          "spatial_faces": spatial_faces,
                          "wrong_spatial_sign_rejected": True},
        "source_sha256": {
            name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
            for name in ("RESULTS.md", "verify_completion.py")},
    }


def main():
    bits = list(map(int, WORD))
    history = ["".join(map(str, bits))]
    for _ in range(19):
        bits = periodic_step(bits)
        history.append("".join(map(str, bits)))
    assert history[16] != "0" * 12
    assert history[17] == history[19] == "0" * 12
    assert all(int(WORD[j]) == (j % 4 == 0) for j in range(0, 12, 2))
    report = (ROOT / "RESULTS.md").read_text()
    table = "\n".join(f"{j:2d}  {word}" for j, word in enumerate(history[:18]))
    assert table in report

    prefix = [int(WORD[j % 12]) for j in range(256)]
    for _ in range(19):
        prefix = right_step(prefix)
    assert not any(prefix[38:])
    seed_depths = [j for j, value in enumerate(prefix) if value]
    assert seed_depths[0] == 0
    recovered = prefix
    for _ in range(19):
        recovered = inverse_step(recovered)
    assert recovered == [int(WORD[j % 12]) for j in range(256)]

    physical = {-j for j in seed_depths}
    row = sum(1 << j for j in seed_depths)
    mask = (1 << 256) - 1
    for time in range(97):
        assert all(((row >> j) & 1) == (time - j in physical)
                   for j in range(min(2 * time + 38, 256)))
        physical = physical_step(physical)
        row = packed_right_step(row, mask)

    observations = []
    for exponent in range(5, 13):
        time = (1 << exponent) - 19
        length = exponent + 1
        mask = (1 << length) - 1
        row = sum(1 << j for j in seed_depths) & mask
        for _ in range(time):
            row = packed_right_step(row, mask)
        target = sum(int(WORD[j % 12]) << j for j in range(length))
        assert row == target
        observations.append({"time": time, "guaranteed_prefix_length": length,
                             "prefix": format(row, f"0{length}b")[::-1]})

    row = sum(1 << j for j in seed_depths)
    targets = {item["time"]: item for item in observations}
    for time in range(max(targets) + 1):
        if time in targets:
            depth = 0
            while ((row >> depth) & 1) == int(WORD[depth % 12]):
                depth += 1
            targets[time]["first_differing_depth"] = depth
        row ^= (row << 1) | (row << 2)

    assert periodic_step([1, 1, 1]) == [0, 0, 0]
    assert periodic_step([1, 0, 0]) == [1, 1, 1]
    cycle = [1, 0, 0, 0]
    for _ in range(8):
        cycle = periodic_step(cycle)
    assert cycle == [1, 0, 0, 0]

    singleton_tail = "000010101011"
    tail_bits = list(map(int, singleton_tail))
    singleton_tail_history = [singleton_tail]
    for _ in range(15):
        tail_bits = periodic_step(tail_bits)
        singleton_tail_history.append("".join(map(str, tail_bits)))
    assert tail_bits == [0] * 12
    backward_singleton = [1, 1, 1] + [int(singleton_tail[j % 12]) for j in range(253)]
    image = backward_singleton
    for _ in range(15):
        image = right_step(image)
    assert image == [1] + [0] * 255
    inverse = [1] + [0] * 255
    for _ in range(15):
        inverse = inverse_step(inverse)
    assert inverse == backward_singleton
    for count in range(1, 21):
        length = 3 + 12 * count
        charge = sum((1 if j % 4 == 0 else -1 if j % 4 == 2 else 0)
                     * backward_singleton[j] for j in range(length))
        assert charge == -count
    row = 1
    length = 15
    mask = (1 << length) - 1
    for _ in range((1 << 14) - 15):
        row = packed_right_step(row, mask)
    assert [row >> j & 1 for j in range(length)] == backward_singleton[:length]

    result = {"status": "verified", "periodic_word": WORD,
              "periodic_history": history,
              "finite_seed_depths": seed_depths,
              "finite_seed_mass": len(seed_depths),
              "backward_time": -19,
              "ring_census": [census(n) for n in (4, 8, 12, 16)],
              "ordinary_time_prefix_controls": observations,
              "singleton_backward_image": {
                  "backward_time": -15, "prefix": "111", "period": singleton_tail,
                  "periodic_tail_history": singleton_tail_history,
                  "quarter_charge_at_length_3_plus_12m": "-m",
                  "ordinary_time_control": {"time": (1 << 14) - 15, "prefix_length": 15}},
              "singleton_zero_rectangles": rectangle_controls(),
              "scope": "Exact finite controls for the written all-length proof; no P2 or global mass-energy bound."}
    (ROOT / "completion-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in
                     ("status", "finite_seed_depths", "finite_seed_mass", "backward_time")}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--rectangles-only", action="store_true",
                        help="Replay the new section 7 controls and retain all earlier receipt fields.")
    args = parser.parse_args()
    if args.rectangles_only:
        receipt = ROOT / "completion-verification.json"
        result = json.loads(receipt.read_text())
        assert result["status"] == "verified"
        result["singleton_zero_rectangles"] = rectangle_controls()
        receipt.write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps(result["singleton_zero_rectangles"]))
    else:
        main()
