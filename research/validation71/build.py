"""Build allowlisted kits. Never read a team's data directory."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from bench import blank


def build(out):
    out.mkdir(parents=True, exist_ok=True)
    for name in ("thermal","water","astronomy"):
        files = {"README.md": (HERE/(name+".md")).read_bytes()}
        paths = ["LICENSE","discovery_protocol.json","discovery_replay.py","research/validation71/PROTOCOL.md"]
        if name == "astronomy":
            paths += ["examples/forecast-events.json","examples/holdout.qwxrk","tess_holdout.py",
                      "research/tess/flagship/PROTOCOL.md"]
            paths += ["research/validation71/"+f for f in ("replay.py","events.json","cycles.csv","summary.json",
                                                           "source.json","select_source.py","holdout.fits")]
            source = json.loads((HERE/"source.json").read_bytes())
            if sha256((HERE/"holdout.fits").read_bytes()).hexdigest() != source["sha256"]:
                raise ValueError("FITS source changed")
            files["requirements.txt"] = b"astropy==8.0.3\nnumpy==2.5.5\nscipy==1.18.1\n"
        else:
            files["README.md"] += b"\n"+(HERE/"instructions.md").read_bytes()
            files["setup.json"] = (json.dumps(blank(name), indent=2)+"\n").encode()
            files["requirements.txt"] = b"numpy==2.3.5\nscipy==1.17.0\n"
            paths += ["physical_study.py","experiments.py","reference_solvers.py","research/validation71/bench.py"]
        for path in paths:
            files[path] = (ROOT/path).read_bytes()
        files["SHA256SUMS.txt"] = "".join(sha256(v).hexdigest()+"  "+k+"\n" for k,v in sorted(files.items())).encode()
        with ZipFile(out/(name+".zip"), "w") as kit:
            for path, content in sorted(files.items()):
                kit.writestr(ZipInfo(path), content, compress_type=ZIP_DEFLATED)


if __name__ == "__main__":
    build(ROOT/"dist/validation71")
