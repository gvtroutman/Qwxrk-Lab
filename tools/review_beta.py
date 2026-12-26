"""Review local release files and anonymous pilot outcomes without publishing."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
from statistics import median
import sys
from zipfile import BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from beta_check import VERSION, check

FIELDS = ("id", "version", "study", "system", "save", "seconds", "replay", "review", "blocker")
OPTIONS = {
    "study": ("rain", "grid", "transit", "other"),
    "system": ("windows", "linux", "macos", "other", "unknown"),
    "save": ("unassisted", "assisted", "failed", "unknown"),
    "replay": ("match", "mismatch", "blocked", "untested", "unknown"),
    "review": ("method", "independent-data", "none"),
    "blocker": ("open", "resolved", "none", "unknown"),
}


def outcomes(path):
    rows = []
    seen = set()
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != list(FIELDS):
            raise ValueError("Unexpected pilot columns")
        for row in reader:
            key = row["id"]
            seconds = row["seconds"]
            if (None in row or None in row.values() or row["version"] != VERSION
                    or not key.isascii() or not key.isdigit() or int(key) in seen
                    or any(row[k] not in allowed for k, allowed in OPTIONS.items())
                    or (seconds and (not seconds.isdigit() or not seconds.isascii()
                                     or row["save"] not in ("assisted", "unassisted")))):
                raise ValueError(f"Invalid or duplicate pilot row at line {reader.line_num}")
            seen.add(int(key))
            rows.append(row)
    return rows


def verify_archives(folder, root=ROOT):
    site_path = folder / f"qwxrk-site-{VERSION}.zip"
    lab_path = folder / f"qwxrk-lab-{VERSION}.zip"
    sums = [f"{sha256(path.read_bytes()).hexdigest()}  {path.name}"
            for path in (site_path, lab_path)]
    if sorted(sums) != sorted((folder / "SHA256SUMS.txt").read_text().splitlines()):
        raise ValueError("Release checksum mismatch")
    with ZipFile(site_path) as site, ZipFile(lab_path) as lab:
        if site.testzip() or lab.testzip() or site.read("qwxrk-lab.zip") != lab_path.read_bytes():
            raise ValueError("Damaged archive or inconsistent desktop downloads")
        names = (root / "core-files.txt").read_text(encoding="utf8").splitlines()
        if sorted(names) != sorted(lab.namelist()):
            raise ValueError("Desktop manifest differs")
        if any(lab.read(name) != (root / name).read_bytes() for name in names):
            raise ValueError("Working source differs from the tested desktop candidate")
    return sums


def summary(rows):
    def count(field, value):
        return sum(row[field] == value for row in rows)

    times = [int(r["seconds"]) for r in rows if r["seconds"]]
    matches = count("replay", "match")
    attempts = matches + count("replay", "mismatch") + count("replay", "blocked")
    reviews = len(rows) - count("review", "none")
    reasons = []
    if not reviews:
        reasons.append("Obtain an independent review of a study method.")
    if not count("save", "unassisted"):
        reasons.append("Observe a first-time tester saving a project without help.")
    if not matches:
        reasons.append("Confirm a desktop replay by an external tester.")
    if any(r["blocker"] in ("open", "unknown") or
           (r["replay"] in ("mismatch", "blocked") and r["blocker"] != "resolved")
           for r in rows):
        reasons.append("Triage outstanding blockers and verify fixes with the reporter.")
    lines = [f"Recorded attempts — {len(rows)}"]
    if rows:
        lines.extend([
            f"Unassisted saves — {count('save', 'unassisted')} of {len(rows)} attempts",
            f"Unknown save outcomes — {count('save', 'unknown')}",
            f"Median time to save — {median(times):g} seconds across {len(times)} timed saves"
            if times else "Time to save — unknown",
            f"Replay matches — {matches} of {attempts} attempted" if attempts else "Replay — no recorded attempts",
            f"Replay discrepancies — {count('replay', 'mismatch')}",
            f"Blocked replays — {count('replay', 'blocked')}",
            f"Open blockers — {count('blocker', 'open')}, untriaged — {count('blocker', 'unknown')}",
            f"Method reviews — {reviews}, including {count('review', 'independent-data')} with independent data",
            "Systems — " + ", ".join(sorted({r["system"] for r in rows})),
            "Studies — " + ", ".join(sorted({r["study"] for r in rows})),
        ])
    else:
        lines.append("Completion, replay and timing results are unknown.")
    decision = "Keep the beta open" if reasons else "Ready for maintainer review"
    return [f"## {decision}", "", *["- " + reason for reason in reasons], "",
            "## External pilot", "", *["- " + line for line in lines]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records", type=Path, default=ROOT / "data" / f"pilot-{VERSION}.csv")
    args = parser.parse_args()
    output = ROOT / "dist" / f"review-{VERSION}.md"
    if not args.records.exists() and args.records == parser.get_default("records"):
        args.records.parent.mkdir(exist_ok=True)
        with args.records.open("x", newline="", encoding="utf8") as file:
            csv.writer(file).writerow(FIELDS)
    rows = outcomes(args.records)
    sums = verify_archives(ROOT / "dist/beta")
    result = check()
    if not result["passed"]:
        raise ValueError("Local replay check failed")
    lines = [f"# qwxrk lab {VERSION} release review", "", *summary(rows),
             "", "## Local checks", "",
             f"- Six bundled replays matched on {result['system']} with Python {result['python']}.",
             "- The deliberately incorrect grid result was detected.",
             "- Both ZIP checksums match. The nested desktop ZIP matches the standalone download.",
             "- The packaged desktop files match the working source.",
             "", "These checks do not establish scientific validity or authorize publication.",
             "", "## SHA-256", "", "~~~", *sums, "~~~", ""]
    output.write_text("\n".join(lines), encoding="utf8")
    print(lines[2], output)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, BadZipFile, KeyError, csv.Error) as error:
        sys.exit(f"Review failed. Disregard any prior report. {error}")
