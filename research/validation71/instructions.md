## Register before measuring

Extract the kit into a fresh directory. In a Python 3.12 environment run python -m pip install -r requirements.txt. Fill setup.json with a team code, target condition ID, fixture and measurement procedure. For each channel enter an instrument ID, calibration date YYYY-MM-DD, reference and check result, signed offset to add and positive absolute error bound after correction in channel units. Use numeric values for offset and bound. Never invent a calibration.

From the extracted root run python research/validation71/bench.py freeze. Save the printed fingerprint and a separate copy of trial/plan.json with the reviewer before collecting observations. The balanced randomized order contains three AB and three BA pairs. A second team should separately register its own plan. Keep the same target condition ID and disclose shared equipment, data, personnel and conflicts.

## Complete and check

1. Fill trial/readings.csv in order. Keep every row. Enter a reason in failure for invalid or unattempted rows and record the circumstances in trial/observations.txt. Do not replace failed pairs.
2. Run python research/validation71/bench.py analyze. Preserve trial/evidence.json with the plan, readings, observations and raw logs. Existing runs are never overwritten.
3. Run python research/validation71/bench.py verify to recompute the saved record. Compare its embedded inputs with the original logs and the independently retained plan fingerprint. Checksums cannot establish a measurement's authenticity.
4. Compare the lower and upper mean gain bounds with the threshold in PROTOCOL.md. These are worst-case sensor bounds under the supplied assumptions. They do not include all repeatability, model or sampling uncertainty. Matching uses corrected point readings. No fitted correction is allowed.

Reviewers should record the study, plan fingerprint, independent calculation, exclusions, discrepancies, conflicts and attribution permissions. Retain negative and incomplete outcomes. Keep identifying records private. Nothing is sent automatically.
