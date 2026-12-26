"""Build standalone review kits from an explicit list of public inputs."""
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from discovery_replay import ROOT, evaluate, table


def serialize(obj):
    return (json.dumps(obj, indent=2, sort_keys=True)+"\n").encode()


def report(name, plan, rows, outcome):
    body = (ROOT/"research"/"discovery"/(name+".md")).read_text(encoding="utf8")
    header = list(rows[0])
    lines = ["# "+plan["question"], "", "**Decision | "+outcome+"**", "", plan["rule"], "",
             body.strip(), "", "## Complete results", "", " | ".join(header),
             " | ".join(["---"]*len(header))]
    for row in rows:
        lines.append(" | ".join("NA" if x is None else str(x) for x in row.values()))
    lines.extend(["", "## Independent review", "",
        "The local plan was fixed in commit 136c5f66 before running this comparison. "
        "It was not externally registered. The package contains its relevant section. "
        "No parameters were fitted to the challenge outcomes.", "",
        "Extract this archive into an empty folder. Inspect discovery_protocol.json and "
        "record your own decision from results.csv before comparing decision.txt. "
        "Use Python 3.12 in the extracted folder. "+(
        "No dependencies are required." if name == "astronomy" else
        "Install the tested versions with `python -m pip install -r requirements.txt`."),
        "", "Run `python discovery_replay.py` to check SHA-256 hashes and recompute "
        "the full table and decision offline. The manifest detects changes relative to this "
        "copy. It does not authenticate the author. Report discrepancies with your platform, "
        "package versions and the first differing row.", "",
        "Original software by qwxrk lab, distributed under the included MIT license.", ""])
    return "\n".join(lines).encode()


def build(destination):
    plans = json.loads((ROOT/"discovery_protocol.json").read_bytes())
    destination.mkdir(parents=True, exist_ok=True)
    for name, plan in plans.items():
        rows, outcome = evaluate(name, plan)
        files = {"discovery_protocol.json": serialize({name: plan}), "results.csv": table(rows),
                 "decision.txt": (outcome+"\n").encode(), "README.md": report(name, plan, rows, outcome)}
        sources = ["LICENSE", "discovery_replay.py"]
        if name == "astronomy":
            sources.extend(["examples/forecast-events.json", "research/tess/flagship/PROTOCOL.md"])
        else:
            sources.append("experiments.py")
            if name == "thermal":
                sources.append("reference_solvers.py")
            files["requirements.txt"] = b"numpy==2.3.5\nscipy==1.17.0\n" if name == "thermal" else b"numpy==2.3.5\n"
        for path in sources:
            files[path] = (ROOT/path).read_bytes().replace(b"\r\n", b"\n")
        files["manifest.json"] = serialize({k: sha256(v).hexdigest() for k,v in files.items()})
        with ZipFile(destination/(name+".zip"), "w") as archive:
            for path, content in sorted(files.items()):
                archive.writestr(ZipInfo(path), content, compress_type=ZIP_DEFLATED)
        print(name, outcome)


if __name__ == "__main__":
    build(ROOT/"dist"/"discovery-59-60")
