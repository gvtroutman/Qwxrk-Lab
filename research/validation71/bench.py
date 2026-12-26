"""Freeze a blank bench study, analyze measurements, or replay saved evidence."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import physical_study as lab


def blank(name):
    return dict(study=name, team="", condition="", setup="", sensors={
        channel: dict(id="", date="", reference="", offset="", bound="")
        for channel in lab.CHANNELS[name]})


def read(path):
    return json.loads(path.read_bytes())


def save(path, value):
    with path.open("x", encoding="utf8") as f:
        json.dump(value, f, indent=2, allow_nan=False)


def freeze(folder):
    plan = lab.register(read(folder/"setup.json"))
    dest = folder/"trial"
    dest.mkdir()
    save(dest/"plan.json", plan)
    (dest/"readings.csv").write_bytes(plan["csv"].encode())
    (dest/"observations.txt").touch()
    print("Plan SHA-256", plan["fingerprint"])
    return plan


def analyze(folder):
    trial = folder/"trial"
    plan = read(trial/"plan.json")
    if plan["plan"]["training"] is not None:
        raise ValueError("The primary study must use an unadjusted prediction.")
    evidence = lab.analyze(plan, (trial/"readings.csv").read_bytes().decode("utf-8-sig"),
                           (trial/"observations.txt").read_text(encoding="utf-8-sig"))
    save(trial/"evidence.json", evidence)
    return lab.verify(evidence)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "analyze", "verify"))
    parser.add_argument("folder", type=Path, nargs="?", default=Path.cwd())
    args = parser.parse_args()
    try:
        if args.action == "freeze":
            freeze(args.folder)
        else:
            result = (analyze(args.folder) if args.action == "analyze" else
                      lab.verify(read(args.folder/"trial/evidence.json")))
            print(json.dumps(result, indent=2))
    except (ValueError, OSError, KeyError, TypeError, lab.csv.Error) as exc:
        sys.exit("Check setup, calibration and study files. "+str(exc))
