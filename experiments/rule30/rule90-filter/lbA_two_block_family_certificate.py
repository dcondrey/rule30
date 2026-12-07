"""Control replay of two_block_family_certificate.py: compiles a given column-orbit
engine (the original two_block_column_orbit.cpp, or a copy whose four OR lines are
replaced by Rule 210's NOT-middle AND right, in either operand order A/B) and runs
the joint-column orbit on the four capacity-18 two-parameter families at depths
4,8,...,24. Reports survivors and stop reason per depth. No independent verifier
is run (the checker hard-codes Rule 30). Output: lbA_two_block_family_<tag>.json.
Usage: lbA_two_block_family_certificate.py <tag> <engine.cpp> [seconds]"""
import json, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
FAMILIES = {
    "idx05": dict(prefix="21213", body1="13", seam="031", body2="31", suffix="303"),
    "idx12": dict(prefix="213", body1="13", seam="031", body2="31", suffix="303"),
    "idx27": dict(prefix="3031", body1="31", seam="3031", body2="31", suffix="303"),
    "idx15": dict(prefix="213", body1="13", seam="1213", body2="13", suffix="03"),
}

def main():
    tag, engine = sys.argv[1], Path(sys.argv[2]).resolve()
    seconds = float(sys.argv[3]) if len(sys.argv) > 3 else 90.0
    out = dict(tag=tag, engine=str(engine), seconds_per_family=seconds, families={})
    with tempfile.TemporaryDirectory(prefix="lbA-two-block-") as tmp:
        binary = Path(tmp) / "joint-orbit"
        subprocess.run(["c++", "-O3", "-std=c++17", str(engine), "-o", str(binary)], check=True)
        for name, fam in FAMILIES.items():
            started = time.monotonic(); trials = []
            for depth in range(4, 25, 4):
                remaining = seconds - (time.monotonic() - started)
                if remaining <= 0:
                    trials.append(dict(depth=depth, skipped="time budget")); break
                prefix = Path(tmp) / f"{tag}-{name}-{depth:02d}"
                cmd = [str(binary), "--depth", str(depth), "--prefix", fam["prefix"],
                       "--body1", fam["body1"], "--seam", fam["seam"], "--body2", fam["body2"],
                       "--suffix", fam["suffix"], "--initial-tape", "00",
                       "--max-states", "2000000", "--seconds", str(remaining),
                       "--output-prefix", str(prefix)]
                subprocess.run(cmd, check=True, timeout=remaining + 10, stdout=subprocess.DEVNULL)
                p = json.loads(prefix.with_suffix(".json").read_text())
                trials.append(dict(depth=depth, complete=p["complete"], stop_reason=p["stop_reason"],
                                   first_states=p["first_orbit"]["states"], joint_states=p["joint"]["states"],
                                   survivors=p["evaluation"]["survivors"],
                                   mortality_flag=p["uniform_family_mortality_proved"]))
                print(json.dumps(dict(tag=tag, family=name, **trials[-1])), flush=True)
                if not p["complete"] or p["uniform_family_mortality_proved"]:
                    break
            out["families"][name] = dict(family=fam, trials=trials, seconds=time.monotonic() - started)
    (HERE / f"lbA_two_block_family_{tag}.json").write_text(json.dumps(out, indent=2) + "\n")

if __name__ == "__main__":
    main()
