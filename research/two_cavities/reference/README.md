# Qwxrk Lab discrete topology reference library

Version 0.1.0 | MIT | Python 3.10+ | No runtime dependencies

Use the offline explorer to inspect cavity layouts, or use the Python package to classify your own solid and test a detector. The reference data covers face-connected polycubes with at least two enclosed air components through 24 solid cells. All coordinates are integer triples. Solid and air connect across faces only. Neither edges nor corners connect cells.

## Quick start

From the directory containing this file, run without installation or install with `python -m pip install .`. A prebuilt wheel can also be installed offline with pip.

```sh
python -m qwxrk_topology verify
python -m qwxrk_topology query census --cells 24 --cavities 2 --volumes all
python -m qwxrk_topology query geometry --geometry-id G001
python -m qwxrk_topology analyze example.json
python -m unittest -v
```

The example file contains a solid from the smallest two-cavity size. Supply either an array of occupied coordinates or an object with a solid field. The analyzer derives the answer from the coordinates, ignoring any expected labels.

```python
from qwxrk_topology import analyze, benchmark, fixtures, records

case = fixtures()[0]
result = analyze(case["solid"])
print(result["geometry_id"], result["volumes"])
for row in records("layouts", geometry_id=result["geometry_id"]):
    print(row["cells"], row["fixed"])

def detector(solid):
    # Replace this call with the algorithm under test.
    return analyze(solid)["cavities"]

print(benchmark(detector))
```

## Data contract

* analyze(solid) requires a nonempty face-connected collection of distinct integer triples. It returns cells, cavities in input coordinates, sorted volumes, geometry_id, order_full, order_proper and achiral. A geometry ID matches enclosed air up to translation, rotations and reflections. It describes the arrangement, regardless of solid size. A null ID means no catalogue match. No count is extrapolated. The analyzer accepts up to 10,000 solid cells and a padded box of at most 500,000 voxels. This is a small-grid tool.
* benchmark(detector) invokes your callable once per fixture. Return a collection of cavity components, each containing its air coordinates. Ordering is ignored, duplicates are not. Exceptions propagate. Results include failed case IDs. fixtures() returns all 57 minimum-size witnesses, 57 opened controls and a solid block.
* records(table, **filters) yields exact matches. Numeric columns are integers. Use strings for geometry_id, convention and volumes (including "all"). Geometry arrays and sequence terms are decoded. No matches yields an empty iterator. The five tables are census, geometry, layouts, symmetry and sequences. Geometry IDs are local to this version. Use coordinates for cross-version comparisons.
* Census rows labeled all already include the volume partitions. Fixed identifies translations, one-sided also identifies proper rotations and free also identifies mirror images. Symmetry rows distinguish full and proper group orders, including identity. Equal orders need not imply identical symmetry groups.

## Evidence and contributions

These are local computational results awaiting independent confirmation. The two symmetry calculations share a catalogue. The separate flood-count replay excludes the 127 singleton pair candidates. Fixture success tests topology detection, not completeness of the enumeration. This data is not validated for clinical or manufacturing decisions.

The complete release contains the census source, logs, explorer, database and methodology in census/. Run python reproduce.py there to rebuild from logs or add --fresh for a new search. Rebuilding requires g++ and OpenMP. The Python package itself reads the bundled CSV and JSON snapshot.

To report a discrepancy, include release version, coordinate or layout key, connectivity convention, expected and observed output, and a minimal reproduction. For new counts include code, run parameters and independent checks. Retain old snapshots and document changes. Do not include private scan data.

Suggested citation: Qwxrk Lab contributors (2026), Discrete topology reference library, version 0.1.0, polycube census through 24 cells. Earlier 17- and 18-cell calibration counts were reported by Stephen J. Pursey in OEIS A396101. This release does not claim independent endorsement.
