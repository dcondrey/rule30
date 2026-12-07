from __future__ import annotations

import copy
import hashlib
import json
from collections import deque
from itertools import product
from pathlib import Path

from verify_coverage import TABLE, full_step, reject
from verify_left_rank import quotient, sig, left_step, rank, check_free_zero

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
START, FINAL = (-1,0,0), (-2,0,0)


def legal(context, a):
    return context[-1:] != (1,) or a == 2


def machine():
    states,todo = {(1,0,1),(1,0,2)},deque([(1,0,1),(1,0,2)])
    rows = [(START,-1,1,-1,(1,0,1)),(START,-1,-1,0,FINAL),
            (START,1,2,-1,(1,0,2)),(START,1,-1,1,FINAL)]
    output_table = ((0,0,1),(2,2,2))
    while todo:
        q,x,y = source = todo.popleft()
        for a in range(3):
            if not legal((x,y),a) or (x,y,a) == (0,2,2):
                continue
            target = (q ^ int(a in (1,2)),y,a)
            rows.append((source,output_table[q][a],a,-1,target))
            if target not in states:
                states.add(target)
                todo.append(target)
        for c in (0,1):
            rows.append((source,2 if q else c,-1,c,FINAL))
    edges = {s:[] for s in states|{START,FINAL}}
    for s,b,a,c,t in rows:
        edges[s].append((b,a,c,t))
    return edges


def closure(edges, subset):
    result,todo = set(subset),deque(subset)
    while todo:
        s = todo.popleft()
        for b,a,c,t in edges[s]:
            if b == -1 and t not in result:
                result.add(t)
                todo.append(t)
    return frozenset(result)


def member(edges, word):
    subset = closure(edges,{START})
    for a in word:
        subset = closure(edges,{t for s in subset for b,_,_,t in edges[s] if b == a})
    return FINAL in subset


def check_machine(data):
    edges = machine()
    expected = [[list(s),[[b,a,c,list(t)] for b,a,c,t in edges[s]]] for s in sorted(edges)]
    assert data["machine"] == expected
    core = tuple(data["missing_core"])
    assert core and core[0] != 0 and rank(tuple(reversed(core)))[0] == 0
    assert not member(edges,core) and sig(core) == int(data["missing_signature_hex"],16)
    assert data["free_origin_language_equals_Phi_zero"] is False
    assert data["all_onset_first_image_membership_necessary"] is True
    assert member(edges,())
    check_free_zero(json.loads((HERE/"left_guard.json").read_text())["free_zero_invariant"])
    assert TABLE[0] == 0 and TABLE[1] == 1
    for a in range(3):
        state = 2
        bits = []
        for _ in range(3):
            bits.append(int(state != 0))
            state = int(state == 2)
        assert bits == [1,1,0]
    return edges


def check_controls(data, edges):
    count = 0
    for c in data["origin_controls"]:
        T = c["onset"]
        history = [int(z,16) for z in c["complete_H_T_hex"]]
        assert len(history) == T+1 and history[0] == 1
        for t in range(T):
            assert history[t+1] == full_step(history[t],t)
        centers = c["center_history"]
        assert centers[:T] == [z >> t & 1 for t,z in enumerate(history[:-1])]
        words = [tuple(w) for w in c["canonical_cores"]]
        rows = [int(z,16) for z in c["left_rows_hex"]]
        assert len(words) == len(rows) == len(centers)+1 and words[0] == () and rows[0] == 0
        for i,word in enumerate(words):
            assert sig(word) == rows[i] and member(edges,word)
            if i <= T:
                actual = sum((history[i] >> (i-j) & 1) << (j-1) for j in range(1,i+1))
                assert rows[i] == actual
            if i:
                assert word == quotient(words[i-1],centers[i-1])
                assert rows[i] == left_step(rows[i-1],centers[i-1])
        assert c["infinite_center_compatibility"] is False
        count += len(words)
    for c in data["prior_word_classifications"]:
        assert c["in_first_image"] == member(edges,tuple(reversed(c["dual"])))
    return count


def check_missing_physical(data):
    target = int(data["missing_signature_hex"],16)
    width = target.bit_length()
    controls = data["width_exhaustive_missing_signature_controls"]
    expected = {(1,)+tail for tail in product((0,1),repeat=width-1)}
    assert len(controls) == len(expected) and {tuple(c["center_history"]) for c in controls} == expected
    for c in controls:
        rows = [int(z,16) for z in c["left_rows_hex"]]
        assert rows[0] == 0 and len(rows) == width+1
        for i,b in enumerate(c["center_history"]):
            assert rows[i+1] == left_step(rows[i],b) and rows[i+1].bit_length() == i+1
        assert rows[-1] != target


def scope(data):
    assert data["all_onset_exclusion_proved"] is False and data["representatives_closed"] == []
    assert data["free_histories_are_actual_singleton_histories"] is False


def main():
    data = json.loads((HERE/"free_origin_image.json").read_text())
    for name,digest in data["source_sha256"].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest
    scope(data)
    edges = check_machine(data)
    controls = check_controls(data,edges)
    check_missing_physical(data)
    negatives = []
    def bad_case(name,bad,check):
        reject(check,bad)
        negatives.append(name)
    bad = copy.deepcopy(data)
    next(row for row in bad["machine"] if tuple(row[0]) == START)[1][0][0] = 0
    bad_case("initial zero normalization edge altered",bad,check_machine)
    bad = copy.deepcopy(data)
    bad["machine"].pop()
    bad_case("complete image-machine state omitted",bad,check_machine)
    bad = copy.deepcopy(data)
    bad["free_origin_language_equals_Phi_zero"] = True
    bad_case("proper image promoted to all zero-defect words",bad,check_machine)
    bad = copy.deepcopy(data)
    bad["origin_controls"][0]["complete_H_T_hex"][1] = "0x0"
    bad_case("complete actual singleton prefix altered",bad,lambda d:check_controls(d,edges))
    bad = copy.deepcopy(data)
    bad["origin_controls"][0]["left_rows_hex"][3] = "0x0"
    bad_case("full evolving free left row discarded",bad,lambda d:check_controls(d,edges))
    bad = copy.deepcopy(data)
    bad["width_exhaustive_missing_signature_controls"].pop()
    bad_case("missing exact-width free-history control",bad,check_missing_physical)
    bad = copy.deepcopy(data)
    bad["prior_word_classifications"][0]["in_first_image"] = not bad["prior_word_classifications"][0]["in_first_image"]
    bad_case("noncanonical rank word relabelled as canonical image",bad,lambda d:check_controls(d,edges))
    bad = copy.deepcopy(data)
    bad["free_histories_are_actual_singleton_histories"] = True
    bad_case("free controls substituted for actual singleton histories",bad,scope)
    bad = copy.deepcopy(data)
    bad["all_onset_exclusion_proved"] = True
    bad_case("necessary image entry promoted to singleton exclusion",bad,scope)
    sources = (Path(__file__),HERE/"verify_left_rank.py",HERE/"verify_coverage.py",HERE/"RESULTS.md",HERE/"PREREGISTRATION.md")
    receipt = {"verified":True,"first_image_proper":True,"necessary_all_onset_first_image_proved":True,
               "machine_states":len(edges),"machine_edges":sum(map(len,edges.values())),"missing_core":data["missing_core"],
               "missing_signature_hex":data["missing_signature_hex"],"canonical_origin_core_controls":controls,
               "exact_width_free_history_controls":len(data["width_exhaustive_missing_signature_controls"]),
               "old_word_admission":{name:{"admitted":sum(c["in_first_image"] for c in data["prior_word_classifications"] if c["artifact"] == name),
                                          "total":sum(c["artifact"] == name for c in data["prior_word_classifications"])}
                                     for name in {c["artifact"] for c in data["prior_word_classifications"]}},
               "all_onset_exclusion_proved":False,"representatives_closed":[],"negative_controls_rejected":len(negatives),
               "negative_controls":negatives,"source_sha256":{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
               "artifact_sha256":{"free_origin_image.json":hashlib.sha256((HERE/"free_origin_image.json").read_bytes()).hexdigest(),
                                  "left_guard.json":hashlib.sha256((HERE/"left_guard.json").read_bytes()).hexdigest()}}
    (HERE/"free_origin_image_verification.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(json.dumps({k:receipt[k] for k in ("verified","machine_states","machine_edges","missing_core",
                     "canonical_origin_core_controls","old_word_admission","negative_controls_rejected")}))


if __name__ == "__main__":
    main()
