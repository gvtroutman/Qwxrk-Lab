# University lab · When the average disagrees with most sites

**Objective** — Distinguish numerical reproduction, sensitivity to a single observation and independent replication. Allow 35 minutes. Use one extracted lab per group with the core Python environment ready. No account or external data is needed.

## Instructor demonstration · 5 minutes

Open the local dashboard, choose **Explore** and open the research questions board. Choose **Field trials**. Keep the worked answer closed. Ask students to vote on whether most sites improved and whether the average improved. Explain that each site has one synthetic pair in mL.

## Student exercise · 20 minutes

1. Record both predictions before running anything. A, B, C and D start at 10 mL and finish at 8, 9, 8 and 18 mL. Calculate B minus A for each pair, then the mean and median.
2. Run `python qwxrk.py run examples/paired-outlier.qwxrk` from the extracted folder. Compare the reported mean and counts with your worksheet. Record the replay status and preserve any discrepancy.
3. Compute the mean without site D. Explain whether dropping D would be justified. Propose a sampling plan for another four independent sites and specify a decision rule before collecting measurements.
4. Download the board draft. Exchange it with a partner for a [scientific review](.github/ISSUE_TEMPLATE/scientific-review.md). Use no personal identifiers.

## Debrief and marking · 10 minutes

The changes are −2, −1, −2 and +8 mL. The mean is +0.75 mL, the median is −1.5 mL and only one site improved. Without D the mean becomes −5/3 mL. This sensitivity check does not justify discarding a valid site. Replaying the supplied data adds no independent observations.

Award one point each for a prediction made before replay, correct arithmetic and units, a documented comparison, a justified sensitivity interpretation and a testable follow-up.

## Research lab handoff

Keep the original inputs read-only. Store the software revision, environment, protocol, dataset citation, analysis decisions and reviewer disclosures alongside the research ZIP. Have a second researcher replay it in a fresh folder. Review private fields and permissions before sharing. Follow the [data contribution guide](COMMUNITY.md#dataset-contributions).

## Citation and proposed archive

Use [CITATION.cff](CITATION.cff) or [CITATION.bib](CITATION.bib) and add the exact revision used. Cite observational datasets separately. The collective author follows the MIT notice.

For a future Zenodo deposit, prepare a tagged source snapshot, checksums, dependency versions, license notices, contributor approvals, citation files and a reproducibility guide. Exclude private records and data without redistribution rights. After release approval, verify the deposited version against the checksums and add its issued DOI to both citation files. No DOI or archival deposit is claimed here.
