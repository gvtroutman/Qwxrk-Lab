# qwxrk lab | Week 65 release assessment

26 December 2026 | Private evaluation | Recommendation to the repository owner

**Hold 1.0. Keep the desktop build in private beta.** The Windows build can replay recorded research and preserve negative results. The largest gap is independent use. We have no verified unaided first runs, outside method reviews or physical replications for these studies. More internal replays cannot close that gap.

## What was evaluated

The evaluation used a local desktop archive from the working files after weeks 63-64. It still carries the beta.8 identifier, so do not overwrite the frozen beta.8 release or cite its tag for this snapshot. Some source files have unpublished changes. The archive hash identifies the assessed build. The live Observatory, existing releases and user notebooks are outside the build.

- Initial 397-file desktop SHA-256 `bcd95b956f3282223dc14ddda074d15d66150ff8c7815a0fc2125248dd18fce1`.
- Disconnect fix, 399-file desktop SHA-256 `650ce5ce6040e6e28b2428734cc9665eea8f792531f9bfe7280847d7cd364ae9`.
- The correction handles a disconnected HTTP client during response delivery. Previously, a failed write could be reported as a plugin failure and prompt a second write to the closed connection. The regression tests cover header and body writes, three disconnect types and propagation of unrelated errors. The only other changes to the archive are the file list and a compatibility checker. Concurrent interface edits are outside this assessment.

## Scorecard

These are the proposed 90-day targets. Public testing and outreach were conditional on authorization. Missing records cannot establish that nobody used the software. Counts below reflect evidence available for this review.

| Measure | Target | Evidence available |
| --- | ---: | --- |
| Native operating systems | 3 | 1, Windows x64. Linux and macOS execution unverified. |
| Independent beta testers | 25 | 0 documented in local pilot records |
| Researchers finishing experiments | 15 | 0 documented independent completions |
| Returning researchers | 10 | 0 documented linked returns |
| Independent reproductions | 5 | 0 verified external reports |
| External scientific reviews | 3 | 0 returned review notes |
| External code contributors | 3 | Unverified. Git author identities cannot establish affiliation. |
| Flagship packages | 3 | 3 prepared and replayable locally |
| Physical validation studies | 2 | 0 verified. Two workflows tested with synthetic readings. |
| Replayable experiments | 35+ | 21 distinct bundled .qwxrk records across 10 plugin IDs |
| Unassisted first experiment | Under 5 minutes | No eligible timed observation |
| Unresolved critical security findings | 0 | None identified in the limited pin review. One moderate advisory remains. Application-wide status unknown. |

Sources reviewed include the local beta pilot CSVs and usability folders, review notes, replication team and return tables, thermal pilot records, supplied study archives and development history. Generated review kits, automated receipts, internal comparisons and simulated teams do not count as independent participation. No private responses or contributor names are included.

## Technical reliability and usability

The initial suite ran 365 tests with one optional skip. The disconnect fix passed a fresh installation outside the working tree on Windows AMD64 with Python 3.12.10. The launcher verified the core pins, pip check passed and a rebuild matched the desktop SHA-256 exactly. Full discovery in the existing research environment passed 366 of 367 checks with one optional sky module skipped. All four tests in that module passed separately in the sky environment with a copy of the local Roman cache.

The site build then exposed missing handbook mappings for the participation guide, study reports and protocol. The final snapshot differs from the disconnect fix only in tools/handbook.py. Two builds in the clean Windows environment reproduced both ZIPs. Ten release, review and response tests passed on this revision. Its website contains the exact desktop archive and all 21 matching project downloads. All 258 distinct static local page-to-file references resolved. The link check does not execute dynamic navigation or check remote sites.

| Final private artifact | SHA-256 |
| --- | --- |
| desktop.zip | `6bdead727ede8f9e349450c0d21bb4c13edfa2dd25aa6fd3328b166621a2b9e7` |
| site.zip | `d03f9815079da89216bb1d3a886b1a0da13c29ce9be3950daf54ba024a0c1718` |

The current engine matched 21 of 21 examples and all 148 fixtures across eight checksum-verified beta archives. Earlier archives supply data only. Overlapping fixtures do not expand the current library. The deliberately incorrect control was detected. Four Node suites and verify.py passed. Chromium exercised all six workspace stages at 320, 375, 768 and 1320 pixels, including offline draft review, sensor import and assistant approval. The corrected run completed without the earlier traceback. Browser automation establishes task coverage only. First-use time, retention and accessibility for actual participants remain open.

## Scientific scope

| Study | Result supported by the supplied data | What would strengthen it |
| --- | --- | --- |
| Thermal | Short fins gained 16.0-20.9% in four equal-conductance simulations. Halving candidate conductance reversed the advantage. | An independent lab should measure temperature rise and airflow at matched power and material. |
| Rain collection | Three lanes gained 7.8-16.7 percentage points across four simulated intensities. Gain remained positive under equal retention. | Compare calibrated inflow, recovered water and losses in a controlled fixture. |
| Astronomy | For the known TESS target TIC 261136679, predicted ranks were 1, 1 and 6. The top-two rule failed. Two cycles lacked usable predictions. | Freeze timing and evaluate an unused sector with coverage and contamination controls. |

The engineering checks compare implementations under shared assumptions. The astronomy input comes from NASA TESS via MAST. The study reuses the archived event table from an already examined target. No outside confirmation of these three interpretations was established. Do not claim a new planet, a validated hardware advantage or independently replicated science. The physical workflow supports a fixed additive correction and measurement bounds. Its error bounds do not cover all sources of uncertainty.

## Maintenance and dependencies

The assessed archive includes tests, a package allowlist, plugin examples, restoration guidance, citation files and review procedures. Current development files differ from the tested snapshot. Before promotion, assign an unused version, freeze the exact reviewed source, rebuild both desktop and website, and verify rollback with disposable data. Record a release steward and independent reviewers. Do not promote a mutable working directory.

On 26 December the PyPI version metadata for 21 distinct pins in five packaged requirements files listed one nonwithdrawn advisory. [GitHub's Pillow advisory](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) rates CVE-2026-137940 moderate and lists no patched version for the affected 13.0.0 pin. No direct ImageMath reference was found in packaged Python source. Indirect use remains unverified. This limited metadata check excludes unpinned transitive dependencies and application security. Repeat resolved dependency audits before distribution and document mitigation or a tested fix.

## Decision and next evidence

1. The release steward should freeze a new candidate, resolve or document the Pillow risk, run native Windows, Linux and macOS installation, recovery and browser checks, and preserve hashes for both distribution artifacts.
2. With outreach approval, observe fresh users completing an experiment without help. Record time to a saved result, failures and consented return visits. Count people separately from sessions.
3. Invite independent review of all three claims, retain disagreements, and collect calibrated physical comparisons for both engineering studies. Require separate evidence for independent implementation and new measurements.
4. Reconsider 1.0 against documented results. Record any change to the proposed targets and its justification. Keep outreach, public distribution, tagging and archival deposit subject to separate approval.

## Repeating the checks

Verify the corrected desktop ZIP hash, extract it to an empty directory called desktop beside desktop.zip and follow RELEASE.md. From the parent directory, with the configured Python interpreter, run `python desktop/tools/check_snapshot.py desktop.zip PATH_TO_BETA_ARCHIVES`. The latter folder must contain beta.1 through beta.8 and their versioned SHA256SUMS files. Run `python -m unittest discover -v`, `python verify.py`, the four test_*.js files with Node and `python tools/check_workspace.py` from the extracted folder. The browser suite needs Playwright and Chromium. Optional sky checks need the sky environment and local Roman cache. Rebuild the study archives with `python discovery_kits.py`. Keep private data and logs outside review packages.
