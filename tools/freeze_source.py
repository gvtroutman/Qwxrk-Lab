"""Freeze only the checked desktop distribution in a standalone local Git bundle."""
import argparse
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


def git(folder, *args):
    return subprocess.check_output(["git", "-C", str(folder), *args])


def check(root):
    names = (root/"core-files.txt").read_text(encoding="utf8").splitlines()
    tracked = set(git(root, "ls-tree", "-r", "--name-only", "HEAD").decode().splitlines())
    missing = sorted(set(names) - tracked)
    if missing:
        raise ValueError(f"{len(missing)} release files absent from HEAD, starting with {missing[0]}")
    for start in range(0, len(names), 60):
        if git(root, "diff", "--name-only", "HEAD", "--", *names[start:start+60]):
            raise ValueError("Release files differ from HEAD.")
    return git(root, "rev-parse", "HEAD").decode().strip()


def freeze():
    import sys
    sys.path.insert(0, str(ROOT))
    from beta_check import VERSION
    from tools.review_beta import verify_archives
    folder = ROOT/"dist/beta"
    verify_archives(folder)
    target = folder/f"qwxrk-source-{VERSION}.bundle"
    if target.exists():
        raise FileExistsError(target)
    with tempfile.TemporaryDirectory() as work:
        base = Path(work)
        src = base/"source"
        src.mkdir()
        with ZipFile(folder/f"qwxrk-lab-{VERSION}.zip") as archive:
            archive.extractall(src)
        # Preserve mixed line endings on all hosts. Exclude generated runtime files.
        (src/".gitattributes").write_bytes(b"* -text\n")
        (src/".gitignore").write_bytes(b"/data/\n/.venv/\n/dist/\n__pycache__/\n*.pyc\n")
        git(src, "init", "-q", "-b", "main")
        git(src, "add", "-f", "--", ".")
        git(src, "-c", "user.name=qwxrk lab release builder", "-c",
            "user.email=builder@localhost", "-c", "commit.gpgsign=false",
            "commit", "-qm", f"Freeze private candidate {VERSION}")
        bundle = base/"source.bundle"
        git(src, "bundle", "create", str(bundle), "main")
        clone = base/"check"
        git(base, "clone", "-q", "-b", "main", str(bundle), str(clone))
        revision = check(clone)
        with ZipFile(folder/f"qwxrk-lab-{VERSION}.zip") as archive:
            for name in archive.namelist():
                if (clone/name).read_bytes() != archive.read(name):
                    raise ValueError(f"Checkout changed {name}")
        with target.open("xb") as stream:
            stream.write(bundle.read_bytes())
        print(target, revision)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check the current checkout only")
    if parser.parse_args().check:
        print(check(ROOT))
    else:
        freeze()
