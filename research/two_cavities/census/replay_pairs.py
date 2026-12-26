"""Replay the single-cell cavity pairs that replay.py skips, then compare every count.

Uses the same fresh-flood search as flood.cpp, split across processes. About two CPU-hours.
Run with --saved to compare the saved replay without counting again.
"""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
PARTS = 256


def compare():
    def read(name, start):
        rows = [list(map(int, line.split())) for line in (ROOT/name).read_text().splitlines()]
        return {r[0]: r[start:] for r in rows}
    counts, others, pairs = read("counts.txt", 5), read("flood.txt", 1), read("pairs.txt", 1)
    assert not set(others) & set(pairs) and set(others) | set(pairs) == set(counts)
    assert counts == others | pairs, "The two programs disagree"
    print(len(pairs), "pair layouts and", len(others), "others match at every size")


def main():
    if "--saved" in sys.argv:
        return compare()
    if not __debug__:
        raise RuntimeError("Keep assertions enabled")
    layouts = json.loads((ROOT/"patterns.json").read_text())
    jobs = {i: r["parts"] for i, r in enumerate(layouts)
            if len(r["parts"]) == 2 and sum(map(len, r["parts"])) == 2}
    text = "\n".join(f"{i} 2 0 0\n" + "\n".join(f"1 {x} {y} {z}" for ((x, y, z),) in parts)
                     for i, parts in jobs.items())+"\n"
    with tempfile.TemporaryDirectory() as folder:
        exe = Path(folder)/"flood_split.exe"
        subprocess.run(["g++", "-std=c++20", "-O3", "-march=native", str(ROOT/"flood_split.cpp"), "-o", str(exe)], check=True)

        def run(k):
            return subprocess.run([str(exe), str(k), str(PARTS)], input=text, text=True, capture_output=True, check=True).stdout

        totals = {i: [0]*25 for i in jobs}
        with ThreadPoolExecutor(os.cpu_count()) as pool:
            for done, out in enumerate(pool.map(run, range(PARTS)), 1):
                for line in out.splitlines():
                    i, *row = map(int, line.split())
                    totals[i] = [a+b for a, b in zip(totals[i], row)]
                print(done, "of", PARTS, file=sys.stderr, flush=True)
    (ROOT/"pairs.txt").write_text("".join(f"{i} {' '.join(map(str, row))}\n" for i, row in totals.items()), newline="\n")
    compare()


if __name__ == "__main__":
    main()
