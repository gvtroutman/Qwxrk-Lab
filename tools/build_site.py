"""Build a self-contained static site and its downloadable lab from approved files."""
from pathlib import Path
import json
from shutil import copyfile
import sys
from zipfile import ZipFile, ZIP_DEFLATED

from package_core import build, ROOT, add_bytes
from handbook import pages, SAMPLES

sys.path.insert(0, str(ROOT))
import qwxrk
import study_series
import experiment_library
from beta_check import VERSION


def website():
    registry = qwxrk.builtins()
    studies, parents = {}, {}
    for name in ("rain", "grid", "transit"):
        project = qwxrk.decode((ROOT/"examples"/(name+".qwxrk")).read_bytes())
        result = registry.process(project, True)
        if result["status"] != "match":
            raise ValueError(f"Baseline replay differs for {name}")
        studies[name] = project
        parents[name] = result["sha256"]
    build()
    with ZipFile(ROOT/"dist/studies.zip","w",compression=ZIP_DEFLATED) as bundle:
        for name in ("STUDIES.md","examples/tess-events.json","examples/rain.qwxrk",
                     "tools/extract_tess.py","thermal_lab/protocol.md","thermal_lab/design.json",
                     "requirements-sky.txt","study_series.py","LICENSE"):
            add_bytes(bundle,name,(ROOT/name).read_bytes())
        for name in study_series.SPECS:
            path = f"examples/{name}.qwxrk"
            project = qwxrk.decode((ROOT/path).read_bytes())
            info = registry.process(project,True)
            if info["status"]!="match" or project["plugin"]!=name+"@1":
                raise ValueError(f"Study replay differs for {name}")
            add_bytes(bundle,path,(ROOT/path).read_bytes())
            # Keep machine-specific run receipts separate from reproducible public evidence.
            receipts = ROOT/"dist/run-receipts"
            receipts.mkdir(exist_ok=True)
            (receipts/f"{name}.json").write_text(json.dumps(info["receipt"],indent=2),encoding="utf8")
            record = {k:info["receipt"][k] for k in ("project","plugin","inputs","expected","observed","sources")}
            record["format"] = "qwxrk-reference/1"
            add_bytes(bundle,f"references/{name}.json",json.dumps(record,indent=2,sort_keys=True))
    output = ROOT/"dist/site"
    output.mkdir(exist_ok=True)
    files = {"index.html", "style.css", "app.js", "studies.js", "qwxrk-lab.zip",
             "studies.zip", "STUDIES.md", "beta.js", "BETA.md", "FIELDWORK.md", "EVIDENCE.md", "AGENT-GUIDE.md", "PROJECTS.md", "LICENSE"}
    catalog = list(experiment_library.catalog())
    for item in catalog:
        if registry.process(qwxrk.decode(item["file"]), True)["status"] != "match":
            raise ValueError(f"Library replay differs for {item['path']}")
        files.add(item["path"])
    files.update({"EXTENDING.md","first_study.ipynb","library.js","local_download.js","pilot.js",
                  "COMMUNITY.md","showcase.js","results.js"})
    generated = pages(ROOT, VERSION, catalog)
    generated["questions.html"] = (ROOT/"community.html").read_text(encoding="utf-8-sig")
    files.update({"YEAR-ONE.md", "CITATION.cff", "CITATION.bib", "LAB-CLASS.md"})
    generated["results.js"] = "const results="+json.dumps({
        name:qwxrk.decode((ROOT/f"examples/{name}.qwxrk").read_bytes())["expected"]
        for name in study_series.SPECS},sort_keys=True)+";\n"
    generated["forecast-data.js"] = "const forecast="+json.dumps(qwxrk.decode(
        (ROOT/"examples/forecast.qwxrk").read_bytes()),sort_keys=True)+";\n"
    files.update(generated, SAMPLES)
    for name in files:
        (output/name).parent.mkdir(parents=True, exist_ok=True)
        if name in generated:
            (output/name).write_text(generated[name], encoding="utf8", newline="\n")
            continue
        if name == "studies.js":
            (output/name).write_text("const studies="+json.dumps(studies)+";\nconst parents="+json.dumps(parents)+";\n", encoding="utf8", newline="\n")
        elif name.endswith(".zip"):
            copyfile(ROOT/"dist"/name, output/name)
        elif name.endswith((".css", ".html", ".js")):
            copyfile(ROOT/"site"/name, output/name)
        else:
            copyfile(ROOT/name, output/name)
    from runpy import run_path
    assemble = run_path(str(ROOT/"research/two_cavities/reference/release.py"))["assemble"]
    files.update("topology/"+name for name in assemble(output/"topology", include_database=False))
    archive = ROOT/"dist/qwxrk-site.zip"
    with ZipFile(archive,"w",compression=ZIP_DEFLATED) as z:
        for name in sorted(files):
            add_bytes(z,name,(output/name).read_bytes())
    print(archive)


if __name__ == "__main__":
    website()
