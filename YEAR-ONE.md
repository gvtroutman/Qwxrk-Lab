# qwxrk lab 0.7.0-beta.10 · Public beta

This is the first public beta. It runs on Windows, Linux and macOS. It is still being tested, so keep backups and check important results another way.

## Changes since beta.9

- The first experiment is guided from prediction to a side-by-side replay.
- Research cycles explain each decision and pause when earlier runs conflict.
- A study chosen while the lab is still loading now opens when it is ready. Before, nothing happened.
- The library adds a study of TESS Sector 11, which did not have enough data to decide.

## Changes since beta.8

See the [versioned roadmap](ROADMAP.md) for release criteria. This candidate adds a physical experiment workflow, three discovery studies, proposal review, compatibility checks and a shorter upgrade procedure.

### Upgrade from a stopped installation

Extract the new ZIP into a fresh writable folder. Run these commands from there with 64-bit Python 3.12. On Windows replace `python3.12 launch.py` with `.\Start.cmd`.

~~~sh
python3.12 launch.py --upgrade ../previous-lab/data ../private-backup
python3.12 launch.py --report
~~~

Choose the old data directory and a new backup path outside both installations. Stop all writers first. The command verifies the new software, copies the old data folder into an unencrypted backup and restores into a new data directory. Both copies can contain private records and credentials. Protect them and allow space for two copies. A failed restore leaves the backup available. Existing backups and destination data are never replaced. For a custom destination use the separate backup and restore commands in README.md.

Inspect one known notebook and replay its project. If migration fails, stop the new installation and return to the untouched old installation. A successful file check does not guarantee database compatibility.

Use `--report` to inspect setup without installing packages. It prints version, operating system, architecture, launcher Python, environment presence, status and a suggested step. Review the JSON before sharing. For details run `--doctor` locally. Browser drafts require separate export.

## Changes since beta.7

The launcher can save and restore a stopped data folder offline with per-file integrity checks. The core requirements include transitive pins. The distribution adds theory refinement and generalization modules used by the research director. Maintainers can freeze the release in a standalone Git bundle and verify a clean clone before testing. See RELEASE.md for the procedure.

## Changes since beta.6

The desktop workspace adds six research stages, spreadsheet paste, TSV and JSON mapping, and an optional assistant with a one-run approval step. The developer kit adds astronomy and hydrology templates. The [community board](community.html) offers three reproduction exercises. Dataset validation does not establish measurement quality. The assistant compares a numeric rule and cannot validate a hypothesis by itself.

## Install, migrate and roll back

1. Stop the coordinator and workers. Keep the previous archive, its checksum and a separate backup of the entire data directory. Export active studies and save browser drafts separately.
2. Verify the selected ZIP against its versioned SHA256SUMS list. Extract into an empty folder. Follow the installation instructions in README.md using Python 3.12. Never copy an old virtual environment.
3. Run `python beta_check.py` in the configured environment. In Research open a copy of a known .qwxrk file and replay it. Compare the result, units and plugin ID. Check a recording and report export on disposable data before considering a copied notebook database. Existing database upgrades have no general compatibility guarantee.
4. If a check fails, stop the new instance, preserve its logs privately and restore the previous software and matching backup separately. Never point older software at a newer live database.

## Limits and review

Keep the coordinator local. Review recording preferences and optional model destinations before using sensitive information. Python plugins run with your permissions. The Pillow 13.0.0 dependency has an open advisory (GHSA-rr9w-vmjp-9cg9). The fault is in the ImageMath feature, which the lab and its core packages do not call. No fixed version exists yet. A clean replay demonstrates repeatability on supplied inputs only.

## Credits and year two

Credit goes to qwxrk lab contributors. Individual names require consent. Retain source credits and reuse terms for each study, including NASA TESS and MAST data. Use CITATION.cff or CITATION.bib and identify the tested revision.

- Quarter 1 — Resolve dependency findings, freeze a reconstructible source revision and repeat installation and recovery on Windows, macOS and Linux.
- Quarter 2 — Observe unaided first runs and return visits. Prioritize failures reported by independent researchers and educators.
- Quarter 3 — Seek independent replications and method reviews for the three flagship studies. Record contradictions and negative results.
- Quarter 4 — Evaluate maintenance capacity, contributor participation and compatibility evidence. Decide on 1.0 and an archival deposit only after review.
