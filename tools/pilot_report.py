"""Summarize reviewed pilot returns without copying identities or free text."""
from collections import Counter
from pathlib import Path
import re
from statistics import median
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import qwxrk
from beta_check import VERSION

TRACKS = ("rain","transit","grid","install","thermal","plugin","notebook")
OPTIONS = dict(format=("qwxrk-pilot/1",), version=(VERSION,), track=TRACKS,
               visit=("first","return"), system=("windows","macos","linux","other","unknown"),
               outcome=("solo","help","blocked","different"),
               friction=("none","navigation","setup","inputs","meaning","save","replay","code","other"),
               intent=("yes","no","unknown"))


def read(folder):
    records = {}
    for file in sorted(folder.glob("*.json")):
        match = re.fullmatch(r"([1-9][0-9]{0,5})-(first|return)\.json",file.name)
        if not match or file.stat().st_size > 4096:
            raise ValueError("Use a numeric code and visit, for example 12-first.json, up to 4 KB.")
        code,visit = match.groups()
        row = qwxrk.decode(file.read_bytes())
        if (type(row) is not dict or set(row) != set(OPTIONS)|{"seconds"}
                or any(row[k] not in allowed for k,allowed in OPTIONS.items())
                or row["visit"] != visit or type(row["seconds"]) is not int
                or not 0 <= row["seconds"] <= 86400):
            raise ValueError(f"Invalid summary for code {code}, {visit}. Check build and fields.")
        records[code,visit] = row
    if any((code,"first") not in records for code,visit in records):
        raise ValueError("A return visit needs a matching first attempt.")
    return records


def report(records):
    first = [r for (code,visit),r in records.items() if visit=="first"]
    returning = sum(v=="return" for _,v in records)
    lines = [f"# Usability pilot · {VERSION}", "", f"First attempts — {len(first)}",
             "", f"Linked return visits — {returning}", ""]
    if not first:
        return "\n".join(lines+["No external outcomes recorded. Completion and return rates are unknown.",""])
    lines += ["| First task | Attempts | Solo | Assisted | Blocked | Different | Median solo seconds |",
              "| --- | --- | --- | --- | --- | --- | --- |"]
    for task in TRACKS:
        group = [r for r in first if r["track"]==task]
        if group:
            totals = Counter(r["outcome"] for r in group)
            times = [r["seconds"] for r in group if r["outcome"]=="solo" and r["seconds"]>0]
            values = [task,len(group),*(totals[k] for k in OPTIONS["outcome"]),median(times) if times else "—"]
            lines.append("| "+" | ".join(map(str,values))+" |")
    lines += ["","## First-attempt benchmarks",""]
    for tracks,limit,label in [(("rain","transit","grid"),300,"Browser saves"),(("plugin",),3600,"Plugin replays")]:
        group = [r for r in first if r["track"] in tracks]
        if group:
            n = sum(r["outcome"]=="solo" and 0<r["seconds"]<limit for r in group)
            lines.append(f"- {label} without help in under {limit//60} minutes — {n} of {len(group)}")
    lines += ["","## First difficulties across all visits",""]
    issues = Counter((r["track"],r["friction"]) for r in records.values() if r["friction"]!="none")
    lines.extend(f"- {task} / {key} — {n} reports" for (task,key),n in issues.most_common())
    if not issues:
        lines.append("No difficulty selected.")
    lines += ["", "Timings are self-reported and include returning to the timer. Zero seconds is treated as missing and cannot meet a benchmark. A linked visit may be an invited retest. "
              "Intent to return does not count as a visit. Verify discrepancies and method reviews separately.",""]
    return "\n".join(lines)


if __name__=="__main__":
    folder = ROOT/"data"/f"usability-{VERSION}"
    folder.mkdir(parents=True,exist_ok=True)
    output = ROOT/"dist"/f"usability-{VERSION}.md"
    output.parent.mkdir(exist_ok=True)
    try:
        output.write_text(report(read(folder)),encoding="utf8")
    except ValueError as exc:
        sys.exit(f"Invalid pilot input. Prior report is stale. {exc}")
    print(output)
