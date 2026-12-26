# How qwxrk lab runs

## Follow one batch

1. **field.py** opens the SQLite database and serves **index.html** and its scripts on loopback. The coordinator launches local worker processes. Each worker requests a job and receives a lease.
2. **modules.py** maps job identifiers to searches. **experiments.py** holds the simulation registry. **lab/geometry.py** evaluates shapes using bundled reference data. **learning.py** updates the search policy from finished batches.
3. The coordinator checks the lease before accepting results. Late or duplicate submissions cannot replace an accepted batch. The dashboard reads saved progress from the coordinator.
4. **desk.py** runs **studies.py** separately to assemble a report and replay ZIP. **replicate.py** recomputes checks from the captured inputs. Save a copy before rebuilding because the current package is replaced.
5. **replication.py** and **trials.html** support new measurements. A successful numerical replay only confirms agreement on the supplied inputs.

## Boundaries

| Component | Inputs and effects |
| --- | --- |
| Core application | The source list in core-files.txt defines the portable distribution. Build it with python tools/package_core.py. |
| Local state | The default data/ directory contains the queue, reports and local configuration. The --data flag moves run storage. AI settings can still come from data/ai.local.json under the application root or environment variables. |
| Research services | Literature and historical searches use public queries including Crossref and Wikipedia. Network browsing fetches listings. A configured model can receive a task and attached summary. Check [sharing instructions](FIELD-LAB.md) before submitting anything. |
| Optional tools | Sky processing has its own .venv/sky environment and requirements-sky.txt. Lean checks need Lean and Mathlib. Model Bench export uses a separate installation. None is required for the first replay. |
| Experiments | Standalone notebooks, large outputs and exploratory scripts stay outside the core ZIP. Promote a study by adding its code, small reusable inputs and regression tests to the manifest. |

## Portable projects

The [project format and SDK](PROJECTS.md) share one Python registry in **qwxrk.py**. The CLI and the Research desk use the same templates, validation and result comparison. **projects.js** sends a single JSON document to the coordinator for inspection or an explicit local run. The coordinator holds no project library. Save the returned file to keep a result.

The welcome experiment counts exposed faces with a browser neighbor search. Its replay uses a padded grid in **check_geometry.py**. The paired plugin uses the field trial observation checks in **replication.py**. Both operate outside the background queue.

Only startup arguments can load extra Python modules into this registry. Plugin code runs with the host process's permissions. The versioned data files carry no executable entry point.

## Evidence storage

The registry returns a receipt for each completed project calculation. The dashboard persists these to evidence.sqlite in its run directory, separately from the queue. Each event is keyed by the complete recorded project fingerprint. The Python, CLI and MCP entry points can use the same journal when explicitly configured. See [evidence history](EVIDENCE.md) for limitations and privacy.

## Changing the system

Keep numerical work independent of HTTP handlers. Put storage and lease changes in the coordinator and exercise them with verify.py. When a score changes, document the assumptions, update the independent check and use a fresh data folder. Preserve earlier evidence for comparison.

Treat replay packages as executable software. Inspect unfamiliar code before running it. Keep the coordinator on loopback and only connect trusted workers.

## Local privacy checklist

The dashboard binds to 127.0.0.1. Local users with access to the folder can read the files. Use a private, writable directory outside shared or synchronized folders. Treat worker.key and ai.local.json as secrets. Changing --data does not isolate application-root settings.

The browser stores onboarding and notebook preferences locally. Imports send the entire selected file to the local coordinator. Recording stores notebook snapshots. The evidence journal can retain receipts and reviews even with notebook recording off. Closing a tab leaves workers running. Stop the terminal process before copying databases.

Review ZIP contents before sharing. Notebooks can include prior revisions, failures and notes. Peer kits contain recorded inputs. Manuscript drafts include free text and aggregate results. Downloads persist separately from the local data directory. The diagnostic command checks versions and default folder presence without reading study contents. Setup can contact the package index. Background searches and configured integrations can send requests to external services.
