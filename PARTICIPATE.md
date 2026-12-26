# Start here | qwxrk lab participation kit

Extract the outer ZIP. Open community.html in a modern browser. Choose a path and keep the tab open until you download your draft. You can do the arithmetic without installing anything. The same board is available in desktop Explore under Research questions and reproduction challenges.

## Pick a first contribution

| Time | Task | Return for review |
| --- | --- | --- |
| 10 min | Choose Field trials. Predict whether the mean represents most pairs. Calculate by hand before opening the explanation. | Calculation with units and the influence of site D. Mark Untested for software replay. |
| 30 min | Choose Thermal design, Rain capture or TESS timing. | A prediction, calculation, decision, discrepancy log and next check. Keep failed checks. |
| 20 min | Choose New proposal. State the result that would overturn your prediction. | One bounded study with controls, data rights, stop condition and versioned sources. |
| 25 min | Choose Plugin lab. Inspect the hydrology starter. | The plugin, known answer, boundary and invalid cases, version and replay result. |
| 15 min | Choose Review draft. Open someone else's Markdown draft with permission. | A separate review linked by SHA-256, including conflicts, evidence type and proposed action. |

### Reproduce a study

The outer kit contains thermal.zip, water.zip and astronomy.zip. Extract each into a separate folder. Before opening its report, read discovery_protocol.json, record a prediction and score results.csv yourself. Then inspect README.md, decision.txt and the source code. Use the Python environment described in that report to run python discovery_replay.py. Record the hash of the study ZIP from SHA256SUMS.txt, the environment and any disagreement. A hand calculation, a software replay, an independent implementation and fresh observations answer different questions.

If working from the desktop source alone, run python discovery_kits.py for the three archives or python tools/package_participation.py for the full kit. Both write locally under dist. The outer kit includes qwxrk-lab.zip for the guided projects and plugin lab. Extract it separately, use its README for setup, and run desktop commands in that extracted directory. Inspect trusted code before running it. Consult EXTENDING.md for worked plugin examples, LAB-CLASS.md for the paired exercise and PROJECTS.md for physical replication.

## University practical | 50 minutes

1. **0-5 minutes.** In pairs, choose one of the three study archives. Assign an analyst and a skeptical reviewer. Both write their own prediction and identify what would change it.
2. **5-20 minutes.** The analyst calculates the decision from the complete table. The reviewer checks a different assumption. For heat transfer compare equal and reduced conductance. For runoff compare ordinary and equal retention. For TESS distinguish ineligible cycles from low ranks.
3. **20-30 minutes.** Run the supplied replay if available. Compare output with the independent calculation. Record inability to run and the exact failing step. Download a draft with the board.
4. **30-42 minutes.** Exchange drafts privately. Use Review draft to check the decision against the registered rule. Identify one shared dependency, one plausible competing explanation and a specific observation that would resolve it.
5. **42-50 minutes.** Return the review, then write a response identifying what changed and which objections remain. Preserve both versions.

Instructor key, after discussion: both engineering comparisons meet their original thresholds across four challenges. The thermal gain reverses under the conductance penalty. The rain gain remains positive at equal retention. TESS fails in cycle 34 despite a positive aggregate signal. Award two points each for a prior prediction, correct calculation, traceable evidence, interpretation of sensitivity or missing data, and an actionable review. A well-documented negative result earns full credit.

## Review, credit and archive

Agree on the question, responsibilities, data access and credit before collecting data. Keep the original draft unchanged. The reviewer reads it as plain text and returns a separate report. Compare its draft fingerprint with the original file using Get-FileHash or sha256sum. Inspect privately before sharing. The form never posts. A proposer who chooses to share can use the research question or scientific review issue templates in the desktop archive after removing private details. Obtain permission before disclosing other people's work.

The maintainer records the claim, draft digest, evidence class, reviewer recommendation, conflicts, rationale, open objections and decision. Choose needs evidence, changes requested, accepted for library or declined. Seek another reviewer for disputed findings. Keep responses and superseded decisions alongside corrections. Library inclusion alone confers no scientific endorsement.

Keep a contribution log with one row per person and version. Record role (design, data, software, analysis or review), artifact, preferred credit, permission scope and date. Default to private anonymous credit. Request explicit agreement on authorship separately. For a public archive, prepare a clean source snapshot, exact revision or kit hash, protocols, environment, licensed inputs, results including failures, permitted reviews and corrections. Check every file for identifiers and redistribution rights. Rebuild and replay from a fresh extraction. Hash the final files and confirm the manifest with the provider independently.

Use CITATION.cff or CITATION.bib for software, adding the exact revision or archive hash. Cite the study and datasets separately. For astronomy include NASA TESS, TIC 261136679, sectors used, MAST source URLs and FITS hashes from examples/forecast-events.json. Do not invent a DOI. No deposit, publication or outside review is implied.
