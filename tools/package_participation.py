"""Build a local, allowlisted researcher kit. No submissions or private lab data."""
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from discovery_kits import build as studies
from tools.package_core import ROOT, add_bytes, build as desktop


def build():
    desktop()
    files = {name: (ROOT/name).read_bytes() for name in (
        "community.html", "PARTICIPATE.md", "LICENSE", "CITATION.cff", "CITATION.bib")}
    files["qwxrk-lab.zip"] = (ROOT/"dist/qwxrk-lab.zip").read_bytes()
    with TemporaryDirectory() as tmp:
        studies(Path(tmp))
        for study in ("thermal", "water", "astronomy"):
            files[study+".zip"] = (Path(tmp)/(study+".zip")).read_bytes()
    files["SHA256SUMS.txt"] = "".join(
        f"{sha256(data).hexdigest()}  {name}\n" for name, data in sorted(files.items())).encode()
    output = ROOT/"dist/qwxrk-participation.zip"
    with ZipFile(output, "w") as archive:
        for name, data in sorted(files.items()):
            add_bytes(archive, name, data)
    print(output)


if __name__ == "__main__":
    build()
