# Sector 11 | Insufficient coverage

The predicted dip could be ranked in only one of the three cycles required for a decision. In that cycle it ranked tenth out of eleven in corrected flux and last in raw flux. The record does not support a claim of consistent timing recovery. It also cannot rule out the known signal.

## Selection and measurement

The local protocol was committed as a453c1cd before retrieval. Sector 9 listed no matching light curve and the Sector 10 directory returned HTTP 404. Sector 11 was the first matching SPOC two-minute product. Selection stopped there. The Sector 1 period, epoch and duration were carried forward without adjustment. See source.json for the NASA TESS / MAST URL, retrieval time, checksum and selection history.

Of 19,527 cadences, 11,700 passed the quality and flux filters. Two median implementations agreed on sample counts and corrected depths for all 59 windows. They share a FITS reader, timing and observations. This is a software cross-check and a new sector for this analysis. No independent team review is claimed.

| Cycle | Observed phases | Predicted depth (ppm) | Quarter-cycle control (ppm) | Corrected rank |
| --- | ---: | ---: | ---: | --- |
| 44 | 15 | Missing | 7.5 | Unscored |
| 45 | 6 | 0.7 | 6.9 | Too few phases |
| 46 | 10 | Missing | Missing | Unscored |
| 47 | 11 | -52.8 | 13.3 | 10 of 11 |

A negative depth indicates relative brightening. Across the two cycles with both windows the predicted median was -26.05 ppm and control median was 10.1 ppm. The difference of -36.15 ppm is descriptive. Cycle 45 contributes to this comparison but not the primary rank decision. Neither the threshold nor the eligible set was relaxed.

Sparse windows, noise, processing and timing drift can all affect phase rank. The previous Sector 8 study had three eligible cycles and failed its rule. Keep the two decisions separate. For a future study, register a multi-sector coverage requirement before inspecting any additional flux.

## Reproduce offline

From the extracted kit root, use Python 3.12 in a separate environment. Inspect the scripts before running them. Install the tested packages with python -m pip install -r requirements.txt and run python research/validation71/replay.py. The script verifies the included FITS digest and compares the recomputed event table, cycle scores and decision with the archived files. For the data source, cite NASA TESS via MAST, TIC 261136679, Sector 11, SPOC light curve, using the exact URL and hash in source.json. The software license applies to original code. Retain the archive metadata with the observations.

Desktop users can replay examples/holdout.qwxrk with the updated lab. That replay begins at the archived event table. It does not repeat the FITS reduction.
