# Academic readiness

Checked on 26 December 2026 against the [JOSS submission rules](https://joss.readthedocs.io/en/latest/submitting.html).

**Decision: don't submit yet. The earliest date is 25 June 2027.** JOSS requires more than six months of public history, with active development throughout. The public repository was created on 24 December 2026. JOSS checks how commits are spread over time and rejects a single large upload presented as history.

## Software paper

| JOSS requirement | Now | What closes it |
| --- | --- | --- |
| Public for more than six months | 2 days | Time, with regular public work |
| Active development in public | 12 public commits | Push work as it happens and use public issues |
| Complete source in the repository | Most of the package was missing from `main` | A complete `main` has been prepared. It needs to be pushed |
| Open-source license file | Missing on GitHub | Included in the complete `main` |
| Evidence of research use | Our own studies only | Enough to be considered if shown clearly. Outside use would be stronger |
| Tests that run automatically | Workflow written, never run on GitHub | Push, then fix what Linux and macOS reveal |
| Tagged releases or a changelog | None | Tag the first public beta |
| Contribution and support guide | Written | Included in the complete `main` |
| Paper with required sections, 750 to 1750 words | [Drafted](paper.md) | Fill the marked blanks |
| AI use disclosed, with human review confirmed | Disclosure drafted | Only the authors can confirm the review |

The last row matters most. JOSS asks authors to state that people reviewed, edited and validated the AI-assisted work and made the main design decisions. The review has to happen before that sentence can be written. Six months is enough time to do it one module at a time.

## Research manuscript

[Polycubes with two or more cavities](census.md) was chosen because it has the strongest evidence. It is exact, two programs agree on it, and an outside author published matching values at 17 and 18 cells.

The three flagship studies aren't ready for a paper. The fin and rain results are simulations with no measurements. The star-timing predictions failed or had too little data, and the star's planet was already known. They appear in the software paper as examples.

JOSS papers can't focus on new research results, so these stay separate papers. This one doesn't depend on the six-month rule. Before sharing it:

1. The authors work through the three proofs and the counting argument by hand.
2. Someone outside the project checks at least the 19-cell count. Stephen Pursey, who published the matching values, is the natural person to ask.
3. Agree on authorship and credit.
4. Deposit the exact data and code, then add the DOI.

## Six-month plan

| When | What |
| --- | --- |
| Now | Push the complete source. Get the checks passing on all three systems |
| January | Tag a public beta. Run the first five testers. Ask for an outside check of the 19-cell count |
| February to April | Review the code by module and record what was checked. Measure one bench study. Work in public issues |
| May | Update the paper with real outside use, or state that there was none |
| After 25 June | Recheck every row above, then decide |

## Check the drafts

    python paper/check.py

This checks sections, length, citations and every large number in the research manuscript against the data. It also lists the blanks that only the authors can fill.
