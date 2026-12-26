"""Compare local release archives without importing code from earlier builds."""
from hashlib import sha256
from pathlib import Path
import platform
from statistics import median
import sys
from time import perf_counter
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from beta_check import VERSION, check
from tools.review_beta import verify_archives
import qwxrk

PREVIOUS = tuple(f"0.7.0-beta.{i}" for i in range(1, 9))


def projects(folder, version):
    filename = f"qwxrk-lab-{version}.zip"
    path = folder/filename
    sums = (folder/f"SHA256SUMS-{version}.txt").read_text(encoding="ascii").splitlines()
    if f"{sha256(path.read_bytes()).hexdigest()}  {filename}" not in sums:
        raise ValueError(f"Check the stored checksum for {filename}")
    with ZipFile(path) as archive:
        items = {}
        for member in archive.infolist():
            if member.filename.endswith(".qwxrk"):
                if member.file_size > qwxrk.LIMIT or member.filename in items:
                    raise ValueError("Invalid project archive member")
                items[member.filename] = qwxrk.decode(archive.read(member))
        if not items:
            raise ValueError("No compatibility examples")
        return items


def replay(registry, items):
    for name,project in items.items():
        if registry.process(project,True)["status"] != "match":
            raise ValueError(f"Replay failed for {name}")


def assess(folder):
    checksums = verify_archives(folder)
    if not check()["passed"]:
        raise ValueError("Beta checks failed")
    registry = qwxrk.builtins()
    current = projects(folder,VERSION)
    lines = [f"# Technical assessment · {VERSION}", "",
             f"{platform.system()} {platform.machine()} · Python {platform.python_version()}", "",
             "## Recorded projects replayed by the current engine", ""]
    for version in (*PREVIOUS,VERSION):
        items = current if version==VERSION else projects(folder,version)
        replay(registry,items)
        lines.append(f"- {version} — {len(items)} of {len(items)} exact matches")
    with ZipFile(folder/f"qwxrk-site-{VERSION}.zip") as site:
        for name,project in current.items():
            if qwxrk.encode(qwxrk.decode(site.read(name))) != qwxrk.encode(project):
                raise ValueError(f"Site download differs for {name}")
    times = []
    for _ in range(5):
        start = perf_counter()
        replay(registry,current)
        times.append((perf_counter()-start)*1000)
    lines += ["","## Warm replay benchmark","",
              f"Median {median(times):.1f} ms for the complete {len(current)}-project library. "
              f"Five passes ranged from {min(times):.1f} to {max(times):.1f} ms.",
              "", "One process, already loaded examples, sequential execution and no persistent journal. "
              "This excludes startup, installation, UI and network time. It cannot measure usability.",
              "", "## Scope","", "ZIP checksums, desktop source bytes, nested download, browser examples and "
              "the deliberate mismatch check passed. Compatibility covers the shipped .qwxrk fixtures only. "
              "The builds share examples. These runs are not independent scientific replications.",
              "", "~~~",*checksums,"~~~",""]
    return "\n".join(lines)


if __name__=="__main__":
    output = ROOT/"dist"/f"assessment-{VERSION}.md"
    result = assess(ROOT/"dist/beta")
    output.write_text(result,encoding="utf8")
    print(output)
