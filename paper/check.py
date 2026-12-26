"""Check both manuscripts before review. Use --tables to rewrite tables from the census data.

Checks JOSS sections and length, citations, census tables, and lists the blanks authors must fill.
"""
import csv
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
DATA = HERE.parent/"research/two_cavities/census/census.csv"
SECTIONS = ["Summary", "Statement of need", "State of the field", "Software design",
            "Research impact statement", "AI usage disclosure", "Acknowledgements", "References"]


def tables():
    rows = {(int(r["cells"]), int(r["cavities"]), r["volumes"]): r
            for r in csv.DictReader(DATA.read_text(encoding="utf8").splitlines())}

    def number(value):
        return f"{int(value):,}"

    result = {}
    for k, first in ((2, 17), (3, 21)):
        lines = ["| Cells | Fixed | One-sided | Free |", "| ---: | ---: | ---: | ---: |"]
        for n in range(first, 25):
            r = rows[n, k, "all"]
            lines.append(f"| {n} | "+" | ".join(number(r[c]) for c in ("fixed", "one_sided", "free"))+" |")
        result[str(k)] = "\n".join(lines)
    volumes = [(2, "1+1"), (2, "1+2"), (2, "1+3"), (2, "2+2"), (3, "1+1+1"), (3, "1+1+2")]
    if {(k, v) for _, k, v in rows if v != "all"} != set(volumes):
        raise ValueError("Unexpected cavity volumes in the census.")
    lines = ["| Cells | "+" | ".join(v for _, v in volumes)+" |", "| ---: |"+" ---: |"*len(volumes)]
    for n in range(17, 25):
        cells = [number(rows[n, *v]["fixed"]) if (n, *v) in rows else "–" for v in volumes]
        lines.append(f"| {n} | "+" | ".join(cells)+" |")
    result["volumes"] = "\n".join(lines)
    return result


def write_tables():
    path = HERE/"census.md"
    text = path.read_text(encoding="utf8")
    for name, table in tables().items():
        mark = f"<!-- table:{name} -->"
        if text.count(mark) != 1:
            raise ValueError(f"Missing table marker {name}")
        before, after = text.split(mark)
        after = re.sub(r"\A\n+(?:\|.*\n)+", "\n", after)
        text = before+mark+"\n\n"+table+"\n"+after
    path.write_text(text, encoding="utf8", newline="\n")


def check():
    problems, blanks = [], []
    keys = re.findall(r"^@\w+\{([^,]+),", (HERE/"paper.bib").read_text(encoding="utf8"), re.M)
    if len(keys) != len(set(keys)):
        problems.append("Duplicate bibliography key.")
    cited = set()
    for name in ("paper.md", "census.md"):
        text = (HERE/name).read_text(encoding="utf8")
        used = {key for group in re.findall(r"\[(@[^\]]+)\]", text) for key in re.findall(r"@(\w+)", group)}
        cited |= used
        problems += [f"{name}: no bibliography entry for {key}" for key in sorted(used-set(keys))]
        blanks += [f"{name}: {b}" for b in re.findall(r"\[\[CONFIRM: (.*?)\]\]", text, re.S)]
    problems += [f"Uncited bibliography entry {key}" for key in sorted(set(keys)-cited)]
    paper = (HERE/"paper.md").read_text(encoding="utf8").split("---", 2)[2]
    if re.findall(r"^# (.+)$", paper, re.M) != SECTIONS:
        problems.append("paper.md: sections differ from the JOSS list.")
    words = len(re.findall(r"\b[\w'-]+\b", re.sub(r"\[@[^\]]+\]|^# .*$", "", paper, flags=re.M)))
    if not 750 <= words <= 1750:
        problems.append(f"paper.md: {words} words, outside 750 to 1750.")
    census = (HERE/"census.md").read_text(encoding="utf8")
    current = tables()
    problems += [f"census.md: table {name} differs from the data." for name, t in current.items() if t not in census]
    # Large numbers in the prose must appear in the data or in a cited source.
    known = set(re.findall(r"\d[\d,]*\d", "\n".join(current.values())))
    known |= {f"{int(r[c]):,}" for r in csv.DictReader(DATA.read_text(encoding="utf8").splitlines())
              for c in ("achiral_free", "chiral_pairs")}
    for value in set(re.findall(r"\b\d{1,3}(?:,\d{3})+\b", census))-known:
        problems.append(f"census.md: {value} is not in the census data.")
    return words, problems, blanks


if __name__ == "__main__":
    if "--tables" in sys.argv:
        write_tables()
    words, problems, blanks = check()
    print(f"JOSS paper: {words} words")
    print("\n".join(problems) or "No problems found")
    print(f"\n{len(blanks)} blanks for the authors:")
    print("\n".join("- "+" ".join(b.split()) for b in blanks))
    sys.exit(bool(problems))
