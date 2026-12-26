"""Prepare local beta artifacts without publishing or contacting testers."""
from hashlib import sha256
from shutil import copyfile
from zipfile import ZipFile

from build_site import ROOT, website
from beta_check import VERSION, check


def release():
    result = check()
    if not result["passed"]:
        raise ValueError(result)
    website()
    dist = ROOT / "dist"
    lab = dist / "qwxrk-lab.zip"
    site = dist / "qwxrk-site.zip"
    with ZipFile(lab) as core, ZipFile(site) as web:
        if core.testzip() or web.testzip():
            raise ValueError("Archive integrity check failed")
        if sorted(core.namelist()) != sorted((ROOT / "core-files.txt").read_text().splitlines()):
            raise ValueError("Unexpected desktop contents")
        if web.read(lab.name) != lab.read_bytes():
            raise ValueError("Desktop downloads differ")
        for name in ("beta.html", "BETA.md"):
            if VERSION.encode() not in web.read(name):
                raise ValueError(f"Incorrect version in {name}")
        if web.read("BETA.md") != core.read("BETA.md") or not web.read("beta.js"):
            raise ValueError("Incomplete tester kit")
    output = dist / "beta"
    output.mkdir(exist_ok=True)
    sums = []
    for archive in (site, lab):
        target = output / f"{archive.stem}-{VERSION}.zip"
        if target.exists() and archive.read_bytes() != target.read_bytes():
            raise ValueError(f"Refusing to overwrite a different {target.name}. Choose a new version.")
    for archive in (site, lab):
        target = output / f"{archive.stem}-{VERSION}.zip"
        copyfile(archive, target)
        sums.append(f"{sha256(target.read_bytes()).hexdigest()}  {target.name}\n")
    for filename in ("SHA256SUMS.txt", f"SHA256SUMS-{VERSION}.txt"):
        (output / filename).write_text("".join(sums), encoding="ascii", newline="\n")
    print(output)


if __name__ == "__main__":
    release()
