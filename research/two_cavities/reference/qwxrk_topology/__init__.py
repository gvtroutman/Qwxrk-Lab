"""Six-neighbor voxel topology and the Qwxrk Lab polycube reference tables."""
import csv
import json
from functools import lru_cache
from importlib.resources import files
from itertools import permutations, product
from math import prod

__version__ = "0.1.0"
_ROOT = files(__name__).joinpath("records")
_TABLES = ("geometry", "layouts", "census", "symmetry", "sequences")
_TEXT = {"geometry_id", "volumes", "convention"}
_JSON = {"shapes", "coordinates", "distances"}


def records(table="census", **filters):
    """Yield typed rows matching all filters. Volumes are strings such as '1+2'."""
    if table not in _TABLES:
        raise ValueError(f"Choose one of {_TABLES}")
    with _ROOT.joinpath(table + ".csv").open(encoding="utf8", newline="") as f:
        rows = csv.DictReader(f)
        unknown = filters.keys() - set(rows.fieldnames)
        if unknown:
            raise ValueError(f"Unknown fields {sorted(unknown)}")
        for row in rows:
            for k, v in row.items():
                if k in _JSON:
                    row[k] = json.loads(v)
                elif k == "terms":
                    row[k] = list(map(int, v.split(",")))
                elif k not in _TEXT:
                    row[k] = int(v)
            if all(row[k] == v for k, v in filters.items()):
                yield row


def fixtures():
    """Return fresh benchmark cases with solid cells and expected enclosed air."""
    return json.loads(_ROOT.joinpath("fixtures.json").read_text(encoding="utf8"))


def _component(seed, available):
    queue = [seed]
    available.remove(seed)
    for x, y, z in queue:
        for d in (-1, 1):
            for p in ((x+d,y,z), (x,y+d,z), (x,y,z+d)):
                if p in available:
                    queue.append(p)
                    available.remove(p)
    return sorted(queue)


def _images(parts):
    for axes in permutations(range(3)):
        parity = (-1)**sum(axes[i] > axes[j] for i in range(3) for j in range(i+1,3))
        for a,b,c in product((-1,1), repeat=3):
            transform = tuple(zip(axes, (a,b,c)))
            image = [[tuple(p[i]*s for i,s in transform) for p in part] for part in parts]
            low = tuple(map(min, zip(*(p for part in image for p in part))))
            normalized = tuple(sorted(tuple(sorted(tuple(x-y for x,y in zip(p,low))
                                                     for p in part)) for part in image))
            yield normalized, parity*a*b*c


def _canonical(parts):
    return min(image for image,_ in _images(parts))


@lru_cache(maxsize=1)
def _ids():
    return {_canonical(r["coordinates"]): r["geometry_id"] for r in records("geometry")}


def analyze(solid):
    """Analyze one connected set of distinct integer triples."""
    cells = set()
    for p in solid:
        p = tuple(p)
        if len(p) != 3 or any(type(x) is not int for x in p) or p in cells:
            raise ValueError("Supply distinct integer triples")
        cells.add(p)
        if len(cells) > 10000:
            raise ValueError("Analyzer limit is 10000 solid cells")
    if not cells or len(_component(min(cells), cells.copy())) != len(cells):
        raise ValueError("Expected a nonempty face-connected solid")
    bounds = [range(min(axis)-1,max(axis)+2) for axis in zip(*cells)]
    if prod(map(len,bounds)) > 500000:
        raise ValueError("Padded bounding box exceeds 500000 voxels")
    box = product(*bounds)
    air = set(box) - cells
    _component(min(air), air)
    holes = []
    while air:
        holes.append(_component(min(air), air))
    images = list(_images([cells]))
    low = tuple(map(min,zip(*cells)))
    base = (tuple(sorted(tuple(x-y for x,y in zip(p,low)) for p in cells)),)
    stabilizer = [det for image,det in images if image == base]
    gid = _ids().get(_canonical(holes)) if len(holes) in (2,3) and sum(map(len,holes)) <= 4 else None
    return dict(cells=len(cells), cavities=holes, volumes=sorted(map(len,holes)),
                geometry_id=gid, order_full=len(stabilizer), order_proper=stabilizer.count(1),
                achiral=-1 in stabilizer)


def benchmark(detector):
    """Compare detector(solid) to expected components, ignoring ordering."""
    def normalize(parts):
        return sorted(sorted(tuple(p) for p in part) for part in parts)
    cases = fixtures()
    failures = []
    for case in cases:
        if normalize(detector(case["solid"])) != normalize(case["cavities"]):
            failures.append(case["case"])
    return {"tested": len(cases), "passed": len(cases)-len(failures), "failed": failures}
