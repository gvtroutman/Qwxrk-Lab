# Week 70 | Validation protocol 1

Local commitment before retrieving new TESS flux or importing bench outcomes. No external timestamp or independent reviewer is claimed. Preserve failures, missing measurements and disagreements. Do not select a replacement dataset after seeing an outcome.

## Astronomy

Repeat the per-cycle phase-rank test from the discovery program for TIC 261136679. Choose the first accessible SPOC two-minute light curve in ascending order from sectors 9-13, then 27-39. Exclude sectors 1, 4 and 8 used in this workflow. Stop at the first valid target and sector, even if coverage is insufficient. This is an archival holdout for a known signal.

Keep the Sector 1 timing from examples/forecast-events.json unchanged. Period 6.265585308349193 days, epoch 1325.5106549297964 BTJD, duration 0.102 days. Keep quality zero with finite times and positive finite PDCSAP flux. Divide by a 401-retained-point rolling median with nearest edge padding. Apply research/tess/flagship/PROTOCOL.md window rules at nominal width across all 16 phases. Retain cycles overlapping the series. Use nearest tenth of a ppm before ranking.

Require predicted phase zero to rank first or second in every eligible cycle, counting ties against the prediction. Eligibility needs phase zero and at least eight valid phases. Fewer than three eligible cycles means insufficient coverage. Compare raw flux ranks, phase four controls and the difference of the two corrected medians on cycles with both windows. These are descriptive checks only. Recompute corrected depths separately with Python medians. No fitting, gap filling or period adjustment. The same telescope and reduction pipeline limit independence.

## Physical comparisons

Use the geometries and thresholds in discovery_protocol.json with physical_study.py version 1. Each team freezes a fresh plan before measurements. Six randomized pairs per study. Keep all failures. No replacements or adaptive stopping. Use one fixed condition per plan and no fitted correction for the primary test. No pooling across teams.

Thermal A is four fins of height six, B is six of height four. At matched net heating power, measure steady W per degree above ambient. Prediction is at least 5% mean relative improvement of B over A. Record airflow and contact conditions to investigate confinement and mounting effects.

Water A is a central funnel, B preserves three outlet lanes. At matched delivered mass, compare captured mass fractions. Predict at least five percentage points mean gain. Weigh spills separately and check retained water and tare as alternatives.

Use the registered channel offsets, absolute residual bounds and pair matching rules. A complete run supports the threshold at that condition only if the lower bound reaches it. An upper bound below it contradicts it. Otherwise report unresolved. Any missing or rejected pair makes the test incomplete. Measurement bounds do not quantify all experimental uncertainty. Require separately collected raw logs, calibration records and reviewer disclosure before calling any result an independent replication.
