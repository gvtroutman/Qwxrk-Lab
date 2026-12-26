"""Count verified outside participation against the 90-day targets. Local only.

First attempts and return visits come from tools/pilot_report.py records. This adds
invitations and contributions from a private CSV that holds numeric codes, never names.
"""
import argparse
import csv
from datetime import date
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.pilot_report import read as attempts
from beta_check import VERSION

FIELDS = ("code", "date", "event", "study", "status")
EVENTS = ("invited", "declined", "recalculation", "reproduction", "review", "code")
STUDIES = ("thermal", "water", "astronomy", "other")
STATUS = ("reported", "verified")
TARGETS = (("Independent testers", 25), ("Returning researchers", 10), ("Independent reproductions", 5),
           ("External scientific reviews", 3), ("External code contributors", 3))


def events(path):
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if tuple(reader.fieldnames or ()) != FIELDS:
            raise ValueError("Use the columns "+", ".join(FIELDS)+". Leave out names and contact details.")
        for row in reader:
            where = f"line {reader.line_num}"
            if None in row or None in row.values() or not re.fullmatch(r"[1-9][0-9]{0,5}", row["code"]):
                raise ValueError(f"Use one numeric code per person, {where}.")
            if row["event"] not in EVENTS or row["study"] not in STUDIES or row["status"] not in STATUS:
                raise ValueError(f"Unknown event, study or status, {where}.")
            if date.fromisoformat(row["date"]) > date.today():
                raise ValueError(f"Date is in the future, {where}.")
            if row in rows:
                raise ValueError(f"Duplicate row, {where}.")
            rows.append(row)
    return rows


def report(rows, records):
    def people(event, verified=True):
        return {r["code"] for r in rows if r["event"] == event and (not verified or r["status"] == "verified")}

    def pieces(event):
        # One person repeating the same study adds no independent evidence.
        return len({(r["code"], r["study"]) for r in rows if r["event"] == event and r["status"] == "verified"})

    invited = people("invited", False)
    first = {code for code, visit in records if visit == "first"}
    active = {r["code"] for r in rows if r["event"] not in ("invited", "declined") and r["status"] == "verified"}
    testers = first | active
    values = (len(testers), sum(visit == "return" for _, visit in records), pieces("reproduction"),
              pieces("review"), len(people("code")))
    lines = [f"# First testers · {VERSION}", "", "| Measure | Verified | Target |", "| --- | ---: | ---: |"]
    lines += [f"| {name} | {value} | {target} |" for (name, target), value in zip(TARGETS, values)]
    lines += ["", f"- Invited — {len(invited)}", f"- Invited people who took part — {len(invited & testers)} of {len(invited)}",
              f"- Declined — {len(people('declined', False))}",
              f"- Verified recalculations — {pieces('recalculation')}. These reuse our table and don't count as reproductions.",
              f"- Waiting for verification — {sum(r['status'] == 'reported' and r['event'] not in ('invited', 'declined') for r in rows)}"]
    if not testers:
        lines += ["", "No outside participation recorded. Success, return and reproduction rates are unknown."]
    return "\n".join(lines)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records", type=Path, default=ROOT/"data"/"cohort.csv")
    parser.add_argument("--visits", type=Path, default=ROOT/"data"/f"usability-{VERSION}")
    args = parser.parse_args()
    if not args.records.exists():
        args.records.parent.mkdir(parents=True, exist_ok=True)
        with args.records.open("x", newline="", encoding="utf8") as file:
            csv.writer(file).writerow(FIELDS)
    print(report(events(args.records), attempts(args.visits)), end="")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(f"Check the records. {error}")
