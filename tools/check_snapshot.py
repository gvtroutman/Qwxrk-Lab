"""Evaluate a private desktop snapshot against local, checksum-verified betas."""
from pathlib import Path
import argparse
from hashlib import sha256
import json
import platform
import sys
from zipfile import ZipFile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("betas", type=Path)
    args = parser.parse_args()
    folder = args.archive.parent / "desktop"
    with ZipFile(args.archive) as z:
        if z.testzip() or len(z.namelist()) != len(set(z.namelist())):
            raise ValueError("Archive failed integrity check")
        for entry in z.namelist():
            if (folder/entry).read_bytes() != z.read(entry):
                raise ValueError("Extracted files differ")
        current = {x: json.loads(z.read(x)) for x in z.namelist() if x.endswith(".qwxrk")}
    sys.path.insert(0, str(folder.resolve()))
    from tools.assess_release import PREVIOUS, VERSION, projects, replay
    import qwxrk
    import beta_check
    reg = qwxrk.builtins()
    if not beta_check.check()["passed"]:
        raise ValueError("Control or replay failed")
    replay(reg, current)
    counts = {}
    for v in (*PREVIOUS, VERSION):
        examples = projects(args.betas, v)
        replay(reg, examples)
        counts[v] = len(examples)
    print(json.dumps(dict(platform=platform.system(), machine=platform.machine(),
                          python=platform.python_version(), sha256=sha256(args.archive.read_bytes()).hexdigest(),
                          matches=len(current), historicalMatches=counts,
                          uniqueExamples=len({sha256(qwxrk.encode(x)).hexdigest() for x in current.values()}),
                          plugins=sorted({x["plugin"] for x in current.values()})), indent=2))


if __name__ == "__main__":
    main()
