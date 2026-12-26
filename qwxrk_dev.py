"""Create and check trusted local qwxrk plugins. Checking executes Python code."""
import argparse
from pathlib import Path
import re
import sys

import qwxrk as q

ROOT = Path(__file__).resolve().parent


STARTERS = {
    "temperature": ("spread", {"range": 3, "count": 3},
                    [{}, {"values":[]}, {"values":[1,True]}, {"values":[1,2,3],"extra":0}]),
    "astronomy": ("eclipse", {"depth_ppm": 2500},
                  [{}, {"baseline":0,"minimum":0}, {"baseline":100,"minimum":101},
                   {"baseline":100,"minimum":True}]),
    "hydrology": ("runoff", {"volume_ml": 750.0},
                  [{}, {"area_cm2":-5,"rain_mm":10}, {"area_cm2":1,"rain_mm":True},
                   {"area_cm2":100,"rain_mm":1,"extra":0}]),
}


def create(folder, template="temperature"):
    slug = folder.name
    q.require(re.fullmatch("[a-z][a-z0-9-]{0,47}", slug), "Use a lowercase plugin name such as lab-range.")
    q.require(template in STARTERS, "Unknown starter template.")
    name, expected, invalid = STARTERS[template]
    source = (ROOT/"examples"/(name+".py")).read_text(encoding="utf8")
    cases = dict(plugin=slug+"@1", expected=expected, invalid=invalid)
    folder.mkdir()
    (folder/"plugin.py").write_text(source.replace(name+"@1",cases["plugin"]),encoding="utf8")
    (folder/"cases.json").write_bytes(q.encode(cases)+b"\n")


def check(folder):
    cases = q.decode((folder/"cases.json").read_bytes())
    q.require(isinstance(cases,dict) and isinstance(cases.get("plugin"),str)
              and isinstance(cases.get("expected"),dict) and isinstance(cases.get("invalid"),list)
              and cases["invalid"] and all(isinstance(v,dict) for v in cases["invalid"]),
              "Supply plugin, expected and at least one invalid input object.")
    registry = q.builtins()
    before = set(registry.plugins)
    registry.load([folder/"plugin.py"])
    name = cases["plugin"]
    q.require(set(registry.plugins)-before == {name}, "Register exactly the plugin named in cases.json.")
    plugin = registry.plugins[name]
    draft = plugin.template()
    q.require(q.encode(draft)==q.encode(plugin.template()), "Example changed between calls.")
    fixture = dict(draft,expected=cases["expected"])
    for _ in range(2):
        q.require(registry.process(fixture,True)["status"]=="match","Known answer did not replay.")
    wrong = dict(fixture,expected={} if cases["expected"] else {"changed":True})
    q.require(registry.process(wrong,True)["status"]=="mismatch","Changed answer was missed.")
    for index,inputs in enumerate(cases["invalid"],1):
        try:
            plugin.run(inputs)
        except ValueError:
            continue
        raise ValueError(f"Invalid input {index} was accepted.")
    return fixture


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("init","check"))
    parser.add_argument("folder",type=Path)
    parser.add_argument("--template", choices=STARTERS, help="Starting experiment for init")
    parser.add_argument("-o","--output",type=Path,help="Save a new checked .qwxrk project")
    args = parser.parse_args()
    if args.action=="init":
        if args.output:
            parser.error("Use -o with check.")
        create(args.folder, args.template or "temperature")
        print("Created plugin.py and cases.json in",args.folder)
    else:
        if args.template:
            parser.error("Use --template with init.")
        fixture = check(args.folder)
        if args.output:
            with args.output.open("xb") as stream:
                stream.write(q.encode(fixture))
        print(fixture["plugin"],"passed known answer, repeated replay, changed result and invalid inputs.")


if __name__=="__main__":
    try:
        main()
    except (ValueError,OSError) as exc:
        sys.exit(f"Plugin check failed — {exc}")
