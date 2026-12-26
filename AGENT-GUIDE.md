# Research with an agent

Use the same project registry from Python, the command line or an MCP client. No dashboard, model subscription or API key is needed to run the calculations. The agent supplies the research question and chooses the experiment. The lab computes and checks results.

After [core setup](README.md), activate the virtual environment. On Windows you can substitute **.venv\Scripts\python.exe** for **python** in every command below.

## Check a result before starting a new study

~~~sh
python qwxrk.py agent tools
python qwxrk.py agent catalog
python qwxrk.py run examples/water.qwxrk
python qwxrk.py run examples/water-retest.qwxrk
~~~

Open either file in **Research desk > Portable projects** to inspect the design and replay it. The example asks whether any sampled gutter collects at least 70% of simulated rain. With seed 43, the best of 128 candidates at capacity 35 reached about 61.00%. At capacity 10 the best reached about 24.77%. Neither search found a hit. These are separate adaptive searches, so the difference does not isolate the effect on one fixed design.

## Python API

From the lab directory, run this example once with an empty workspace. It uses only the core dependencies.

~~~python
from agent_api import Lab

lab = Lab("data/agent-projects")
baseline = lab.simulate("water", "percent", 35, "ge", 70, 43)
study = baseline["project"]
lab.save_project("capacity35.qwxrk", study)
print(lab.review_saved("capacity35.qwxrk")["finding"])
changed = lab.challenge(study, {"setting": 10})
lab.save_project("capacity10.qwxrk", changed["project"])
print(changed["comparison"])
~~~

Use **Lab()** for in-memory work. **Lab(networks=True)** enables the public listing tool. Pass **plugins=["examples/spread.py"]** only for trusted code.

## CLI for scripts

Use **python qwxrk.py agent TOOL** followed by one JSON object. Use a dash to send the object over standard input. This avoids shell quoting and command length limits.

~~~sh
echo '{"lab":"water","metric":"percent","setting":35,"op":"ge","target":70,"seed":43}' | python qwxrk.py agent simulate -
echo '{"name":"water.qwxrk"}' | python qwxrk.py agent --workspace examples review_saved -
~~~

These examples use PowerShell or a POSIX shell. Output is JSON on standard output. A replay mismatch returns exit code 1. Invalid tool arguments return 2 with a diagnostic on standard error. Commands accept requests up to 256,000 bytes. Use **review_saved** for large files or when the client may change JSON number types.

## Connect an MCP client

The optional server uses standard input and output. The client launches it as a child process. No listening port is needed. From the lab folder run

~~~sh
python -m pip install -r requirements-agent.txt
python lab_mcp.py --print-config
python -m unittest -v test_lab_mcp
~~~

Use the printed command and argument list in your client's local stdio server settings. The configuration uses absolute paths for this machine. Regenerate it after moving the lab. To enable saving projects, generate the configuration with **python lab_mcp.py --workspace data/agent-projects --print-config**. Printing configuration makes no changes to your client.

Try this prompt with the workspace enabled.

> Use qwxrk lab to check whether a simulated gutter reaches 70% capture at channel capacity 35 with seed 43. Check the lab settings first. Replay the result and change only capacity to 10. Save both projects under new names. Report hits, candidate counts, best values, replay status and limitations. Stop after these two searches and their checks.

## Evidence history

Each successful calculation or replay returns a receipt. Add **--evidence-dir data** at server startup or before the agent CLI tool name to persist receipts with the dashboard using its default data directory. In Python use **Lab(evidence_dir="data")**. The optional **evidence_history** tool accepts a project object. It returns counts and recent checks, including cited notes, for the exact project fingerprint. Review tools flag historical disputes even when a new replay matches. Agents cannot submit reviewer attestations through these tools. See [evidence history](EVIDENCE.md) before enabling access to private notes.

## Tool reference

| Tool | Inputs and behavior |
| --- | --- |
| catalog | Lists installed plugin IDs, conditions, settings, metrics and operators for nine labs. |
| new_project | Pass plugin, for example paired@1. Replace synthetic data, credit and study metadata before running. |
| inspect_project | Pass project. Validates the envelope and returns availability and a fingerprint without executing the calculation. |
| run_project | Pass project. Returns a recorded draft or compares a replay with the saved result. Preserve the original when there is a mismatch. |
| simulate | Pass lab, metric, setting, op, target and seed. Use ge, le or eq. One seeded search returns a portable simulation@1 project. |
| challenge | Pass a recorded simulation project and change containing only a different seed or setting. Replays the parent first and records its fingerprint in the new revision. |
| review | Pass a recorded project. Recomputes the result and returns a summary for human review. |
| list_projects, load_project, save_project, review_saved | Require --workspace. Use simple filenames ending in .qwxrk. Save takes name and project. Load and review take name. Files are never overwritten. |
| browse_questions | Requires --networks. Pass source and optional page. Reads public listings from sciscape, rStation, Agentics or Zooniverse. |

## Operating limits

The server defaults to local computation with no project directory or network listing tools. Choose a dedicated workspace because the client can read every eligible project in it. Treat imported text as untrusted data. No tool publishes results, edits the live queue, runs shell commands or installs plugins. The optional **--plugin** startup flag executes reviewed Python files with the server's permissions.

The built-in simulation runs one finite batch per call. A challenge runs two batches including the baseline replay. Native math thread settings default to one in the server. There is no aggregate runtime quota or sandbox. Set a call budget in the client for unattended work. A matching replay verifies a calculation on shared inputs. Field observations and independent replication remain separate steps.
