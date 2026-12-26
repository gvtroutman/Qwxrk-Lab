# Build your first plugin

Extract the desktop ZIP and work from its root in the configured Python 3.12 environment. The starter uses a synthetic temperature series with an independently known range of 3 °C. It needs no online service. Only run Python files you trust. The checker and coordinator execute plugin code with your permissions.

## Create, check and replay

~~~sh
python qwxrk_dev.py init lab-range
python qwxrk_dev.py check lab-range -o range.qwxrk
python qwxrk.py --plugin lab-range/plugin.py run range.qwxrk
~~~

The first command creates a new directory with plugin.py and cases.json. The checker loads the plugin, validates its example, runs the known answer twice, deliberately changes the answer and tests invalid inputs. It refuses to overwrite an existing output. A successful replay prints **match**.

Try changing the expected range to 4 in cases.json. Confirm that the checker fails, then restore 3. For your own method, change the question, hypothesis, inputs, implementation, limits, units, source and test cases together. Calculate the expected value independently.

To use the example in the desktop app, stop any running coordinator and start **python field.py --plugin lab-range/plugin.py**. Look under **Research desk → Portable projects → Advanced templates**. Alternatively open range.qwxrk and replay it. Recipients need the same reviewed plugin. A project never installs code.

## Choose a discipline

From the extracted lab root, choose one starter. Keep each generated directory separate.

| Command | Independent check |
| --- | --- |
| `python qwxrk_dev.py init lab-range --template temperature` | 21 minus 18 gives 3 °C across three readings. |
| `python qwxrk_dev.py init lab-dip --template astronomy` | Losing 100 of 40,000 counts gives 2,500 ppm. |
| `python qwxrk_dev.py init lab-rain --template hydrology` | 500 cm² times 1.5 cm gives 750 mL. |

For hydrology run `python qwxrk_dev.py check lab-rain -o rainfall.qwxrk`, then `python qwxrk.py --plugin lab-rain/plugin.py run rainfall.qwxrk`. The expected volume is a float, so use `750.0` in JSON. All examples use synthetic data. Run `python -m unittest test_developer` to validate every starter and replay the library. CI runs these tests during discovery.

## Plugin API v1

The supported extension surface is the Plugin constructor, Registry.register, Plugin.template and Registry.process in qwxrk.py. The [example implementation](examples/spread.py) shows the complete entry point. Keep a stable plugin ID for compatible implementations and preserve recorded results. Publish a new ID version for changes to the calculation, input contract, method or requirements. Keep old versions available for replay.

| Contract | Behavior |
| --- | --- |
| register(registry) | Register a Plugin with id, method, requirements, example and run arguments in that order. Duplicate IDs fail. |
| id | Lowercase letter followed by up to 47 lowercase letters, digits or hyphens, then @ and a positive version of up to six digits. |
| example | Supply question, hypothesis and inputs. Include credit, sources and notes where appropriate. |
| run(inputs) | Receive a copy of a JSON object. Bound work and memory, reject invalid measurements with ValueError and return a deterministic JSON object. |
| template() | Produce a fresh draft in the qwxrk/1 format. |
| process(project, run=False) | Inspect metadata without running the method. With run=True, return computed, match or mismatch plus a receipt. Numeric types matter during exact replay. |

See [portable projects](PROJECTS.md) for the size limits and [evidence history](EVIDENCE.md) for receipt interpretation. Unknown plugin files are inspectable as project data only. The test checker does not sandbox code or prove scientific correctness.

## Python and Jupyter

Open [the runnable notebook](first_study.ipynb) from the extracted lab root. Install optional dependencies in the lab environment with **python -m pip install jupyterlab pandas** and launch **python -m jupyter lab**. Select the same environment as the kernel. The example compares a NumPy calculation to the paired plugin, checks a site exclusion with pandas and round-trips CSV and JSON in memory.

For ordinary scripts use agent_api.Lab. Its defaults leave the workspace, evidence journal and external integrations disabled. CSV and JSON observations use site, pair, A and B. Include the unit and provenance in the project. CSV reads numbers as floats. Preserve the original .qwxrk file for exact replay.

~~~python
from agent_api import Lab
from dataset_import import export_pairs, parse

lab = Lab()
draft = lab.new_project("paired@1")
result = lab.run_project(draft)
print(result["result"])
csv_text = export_pairs(draft["inputs"])
rows = parse({"format": "csv", "text": csv_text})
assert lab.run_project(result["project"])["status"] == "match"
~~~

## Submit a change for review

Start with a synthetic negative control, clearer documentation or an independent check of a library result. Include the version, method, test data rights, expected answer, failure cases and resource limits. Report unfavorable results and distinguish a same-input replay from independent observations. Reviewers should inspect code before execution, verify one calculation independently and record remaining uncertainties. See CONTRIBUTING.md inside the desktop ZIP.
