"""Find the first eligible MAST product. Never select based on flux or coverage."""
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
from urllib.request import urlopen
from urllib.error import HTTPError

from astropy.io import fits

HERE = Path(__file__).resolve().parent


def fetch():
    if (HERE/"source.json").exists():
        raise FileExistsError("Selection already frozen. Use the source URL to restore the file.")
    attempts = []
    for sector in (*range(9, 14), *range(27, 40)):
        base = f"https://archive.stsci.edu/missions/tess/tid/s{sector:04d}/0000/0002/6113/6679/"
        try:
            with urlopen(base, timeout=30) as response:
                listing = response.read().decode()
        except HTTPError as exc:
            if exc.code != 404:
                raise
            attempts.append(dict(sector=sector, directory=base, status=404))
            continue
        files = re.findall(fr'href="(tess[0-9]+-s{sector:04d}-0000000261136679-[0-9]+-s_lc[.]fits)"', listing)
        attempts.append(dict(sector=sector, directory=base, products=files))
        if not files:
            continue
        url = base+sorted(files)[-1]
        with urlopen(url, timeout=60) as response:
            data = response.read()
        with fits.open(BytesIO(data)) as h:
            if (h[0].header["TICID"], h[0].header["SECTOR"]) != (261136679, sector):
                raise ValueError("Unexpected target")
            cadence = h[1].header["TIMEDEL"]*86400
            if abs(cadence-120) > .01:
                raise ValueError("Unexpected cadence")
        info = dict(target=261136679, sector=sector, url=url, sha256=sha256(data).hexdigest(),
                    retrieved=datetime.now(timezone.utc).isoformat(), attempts=attempts)
        with (HERE/"holdout.fits").open("xb") as f:
            f.write(data)
        with (HERE/"source.json").open("x") as f:
            json.dump(info, f, indent=2)
        print(url, info["sha256"])
        return
    raise ValueError("No eligible file")


if __name__ == "__main__":
    fetch()
