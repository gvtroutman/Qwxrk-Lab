<a href="https://lab.qwxrk.com/">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="brand/reverse.svg">
    <img src="brand/foundation.svg" width="420" alt="Qwxrk Lab - Research and Development Foundation">
  </picture>
</a>

# Qwxrk Lab

Qwxrk Lab is a research and development (R&D) foundation. We build open-source tools so researchers can share experiments and check each other's results.

## Get started

1. Install [Python 3.12](https://www.python.org/downloads/) (64-bit) if you don't have it.
2. [Download the lab](https://github.com/gvtroutman/Qwxrk-Lab/releases/tag/v0.7.0-beta.10) and extract the ZIP into a new folder.
3. **Windows:** double-click **Start.cmd**. **Mac or Linux:** open a terminal in the folder and run `python3.12 launch.py`.

The first start needs the internet and takes a few minutes. The lab then opens in your browser and runs on your computer. Choose **First experiment** to begin. To check one of our findings without installing anything, [use the website](https://lab.qwxrk.com/take-part).

This is a public beta, so keep backups. Upgrading? Read the [release notes and migration guide](YEAR-ONE.md) first.

**Join a study.** Open **Explore → Research questions and reproduction challenges** or open [the offline board](community.html) from the extracted package. Try the [university lab exercise](LAB-CLASS.md), [propose a study](COMMUNITY.md#research-questions-and-review) or cite the software with [CFF](CITATION.cff) or [BibTeX](CITATION.bib).

**Release status** — public beta. Explore the [roadmap and governance](COMMUNITY.md), [security reporting process](SECURITY.md) and [release checklist](RELEASE.md).

**Usability testing** — open pilot.html from the extracted website for a timed task. The [pilot guide](PILOT.md) includes recruitment drafts, review prompts and instructions for analyzing voluntary returns.

**Build an extension** with the [plugin developer kit](EXTENDING.md), try the [Jupyter walkthrough](first_study.ipynb) or pick a [first contribution](CONTRIBUTING.md). The Research desk's **Experiment library** groups 22 replayable projects across five disciplines.

Run experiments on your own computer, check someone else's calculation and share evidence that another researcher can inspect. The dashboard starts with two CPU workers. No account, AI model or subscription is required.

**Start a study.** On **Home**, select **New project** to test your own prediction or **Inspect the forecast** to replay a TESS study. Use **Ctrl K** (Mac **Cmd K**) to search destinations and studies.

1. **Explore** lets you filter the library by discipline and inspect a study before running it.
2. In **Research**, check the hypothesis, inputs and recording option. Choose **Replay locally** for a recorded example.
3. **Analyze** shows the outcome. A match means the calculation reproduced on the same inputs. It cannot independently confirm the hypothesis.
4. In **Notebook**, add an observation to a recorded run. Resume recent notebooks from **Home**.
5. **Publish** prepares local downloads for review. Check notes and credits before sharing. Nothing is uploaded.

Switching stages keeps the open editor. Save a draft before reloading the dashboard.

**Bring your own measurements.** Choose **Research → Import measurements** to paste spreadsheet rows or open CSV, TSV or JSON. [Map the columns and review the data](PROJECTS.md#import-paired-measurements) before saving a replayable comparison.

**Plan a study.** Select **Research → Plan with assistant** to choose a method, set a decision rule and approve one local calculation. [Review how the assistant works](PROJECTS.md#plan-with-the-research-assistant) before enabling an optional model.

**Research notebooks** automatically keep desktop project snapshots on the local coordinator. Resume a study from the Research desk, append conclusions, then export a report or replayable ZIP. [Review storage and recording options](EVIDENCE.md) before using sensitive data.

**Research cycles** can search for a rain capture threshold or check whether one site drives a paired comparison. Set a run budget and approve proposals individually or as a group. [Try the two local protocols](PROJECTS.md).

**Testing the beta?** Follow the [tester guide](BETA.md) to replay the examples and share a result or a problem. Maintainers can [build the release and organize the pilot](BETA-INVITATION.md).

**Try it without installing anything.** Open [trials.html](trials.html) from the extracted folder in a browser. Compare the two gutter designs using the synthetic measurements, then leave out Hill. Does the conclusion change? The example teaches how to spot a result that depends on one site.

## Research results

[Read the three comparative studies](STUDIES.md) and replay the [water](examples/catchment.qwxrk), [TESS](examples/sector.qwxrk) and [thermal](examples/ribs.qwxrk) projects. Building the site also creates dist/studies.zip with the project files, reference hashes, extraction script and physical test protocol.

## Try the three featured experiments

Use the [project guide](FIELDWORK.md) to measure a TESS brightness dip, test a fixed rain collector or solve a six-by-six grid problem. In **Research desk > Portable projects**, open [transit.qwxrk](examples/transit.qwxrk), [rain.qwxrk](examples/rain.qwxrk) or [grid.qwxrk](examples/grid.qwxrk). Each works with the core installation.

To rebuild the public site after setup, run **python tools/build_site.py**. Open **dist/site/index.html** locally or extract **dist/qwxrk-site.zip** to a static host. The homepage hosts the browser experiments. Link directly to index.html#transit, index.html#rain or index.html#grid. The desktop download and replay steps are in install.html. The research showcase is at showcase.html. The seven guide pages are generated from the Markdown sources and start at guides.html. It needs no server process or external scripts. Keep personal research folders outside the hosted files.

## Start the lab

Extract the entire source ZIP to a writable folder. Install 64-bit Python 3.12. The first setup downloads dependencies.

**Windows** — Double-click **Start.cmd**. If the browser stays closed, open [the local dashboard](http://127.0.0.1:8731) once the console prints its address.

**macOS and Linux** — From the extracted folder, run

~~~sh
python3.12 launch.py
~~~

On Windows use **.\Start.cmd** and on macOS or Linux use **python3.12 launch.py**. Add **--doctor** for a read-only dependency check, **--verify** to set up the environment and check bundled results without starting workers, or **--repair** to reinstall the core packages and verify. Repair needs package access. Setup uses a private .venv and checks its Python, pip and core pins on every launch. For manual commands use .venv/bin/python on macOS or Linux.

**Upgrade safely.** Stop the coordinator and workers. Back up the entire data folder privately, including SQLite sidecars and the worker key. Extract the new version beside the old one, verify it and copy the stopped data folder into the new installation. Keep the original unchanged until you have checked your notebooks and replayed a known project. Never run two coordinators against one folder. Keep any custom --data path separate as well. For rollback return to the old installation and the untouched data copy. Do not copy .venv across versions.

From the **new** installation, with both labs stopped, substitute your old data path and choose two unused destination folders. On macOS and Linux replace `python` with `python3.12`.

~~~sh
python launch.py --backup ../old-lab/data ../private-backup
python launch.py --verify
python launch.py --restore ../private-backup data
python launch.py --doctor
~~~

Backup and restore work offline without installing packages. They compare file hashes and reject links, junctions and existing destinations. The backup contains unencrypted data and credentials. Store it privately outside the installation. Only restore a trusted backup. Checksums detect changes but cannot authenticate a replacement manifest. Hash verification does not guarantee database compatibility. Check a known notebook and replay before discarding any old copy.

On **Home**, choose **First experiment** or use **Start here** in the sidebar to compare two shapes. Make a prediction, check the face counts and use **Save evidence** to download your prediction, the cube coordinates and the calculation. This checks one pair from the larger replay below. You can skip it or return from the sidebar.

Choose **Explore** to see results, **Investigate** to ask a question, **Verify** to open the research desk or **Contribute** to find citizen science projects. Use **Progress and controls** to pause a search after its current batch. Closing the tab leaves the lab running. Press **Ctrl+C** in the terminal to stop. Restart in the same folder to resume. Keep one coordinator per data folder and back up data/ while stopped.

The queue runs locally. Background literature searches can contact public services. See [data flow and optional services](ARCHITECTURE.md) before working with sensitive material.

## Reproduce your first result

Can two shapes have the same surface area and gaps but different volumes? Replay the bundled experiment from the project folder. After setup this runs offline and leaves the dashboard database alone. On Windows, **.\Start.cmd --verify** handles setup and runs this check in one step.

~~~sh
python conjectures.py voxel-evidence.json --verify
~~~

Expect **Verified 27622 shapes** and a list of rules. Look for the refuted rule about area, gaps and volume. A counterexample rules out a claim. A rule that survives this search is still open beyond the tested bounds.

## Choose your next step

- [Check replay receipts, compare revisions and document disagreements](EVIDENCE.md)
- [Connect an AI agent or run a seeded experiment through Python or the CLI](AGENT-GUIDE.md)
- [Create a portable .qwxrk project or write a Python plugin](PROJECTS.md)
- [Run a study and export its replay package](GUIDE.md#research-desk)
- [Collect independent observations](GUIDE.md#independent-replication)
- [Find an existing research question](FIELD-LAB.md)
- [Contribute code or evidence](CONTRIBUTING.md)
- [Understand the architecture](ARCHITECTURE.md)

If port 8731 is busy, stop the previous coordinator or use a separate folder and port with **python field.py --port 8732 --data data/second**. On Windows use **.venv\Scripts\python.exe** in place of **python** for terminal commands after setup.

## License

[MIT](LICENSE) covers original qwxrk lab software and its documentation. Check the source terms for third-party code, datasets, publications and observations before redistributing them.
