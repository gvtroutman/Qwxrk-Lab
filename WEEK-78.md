# Week 78: the version 1.0 decision

26 December 2026. **Accepted by the repository owner the same day:** stay in beta, publish a public beta download, and use the shorter list for 1.0.

The public beta, [0.7.0-beta.10](https://github.com/gvtroutman/Qwxrk-Lab/releases/tag/v0.7.0-beta.10), was published on 26 December 2026 after its automated tests passed on Windows, Linux and macOS. The 60-day period therefore ends no earlier than 24 February 2027.

Recommendation to the repository owner. Prepared by the development team's AI assistant, not by an independent reviewer.

## Recommendation: stay in beta, and make the beta public

**Not 1.0.** The software is reliable, but nobody outside the project is known to have used it. A 1.0 label would promise something we haven't tested.

**Not a release candidate either.** That would mean only small technical issues remain. What remains is evidence from other people and from physical measurements, and more development can't supply either.

**The beta should stop being private.** The reasons for holding it back were missing Linux and macOS results and a security advisory. The first is resolved, and the second doesn't affect how the lab uses the package. Testers can't try a download that doesn't exist.

## Scorecard

| Measure | Target | Week 65 | Now | Met |
| --- | ---: | ---: | ---: | :---: |
| Operating systems verified | 3 | 1 | 3 | Yes |
| Flagship research packages | 3 | 3 | 3 | Yes |
| Software manuscripts drafted | 1 | 0 | 1 | Yes |
| Known critical security findings | 0 | 0 | 0 | Partly |
| Replayable experiments | 35 | 21 | 22 | No |
| Independent testers | 25 | 0 | 0 | No |
| Researchers finishing an experiment | 15 | 0 | 0 | No |
| Returning researchers | 10 | 0 | 0 | No |
| Independent reproductions | 5 | 0 | 0 | No |
| External scientific reviews | 3 | 0 | 0 | No |
| External code contributors | 3 | 0 | 0 | No |
| Physical validation studies | 2 | 0 | 0 | No |
| First experiment without help | Under 5 min | Unknown | Unknown | No |

The people targets are zero because no one has been invited. They don't show that people tried the lab and failed.

One completed check was posted through the public Take part page. It came from the project's own account, so it shows that the page works but doesn't count as an outside tester. Repository views and downloads aren't counted either, because many come from automated services.

Security is marked "Partly" because no one has done a full security review.

## What improved since week 65

- The full automated checks ran on Windows, Linux and macOS for the first time, and passed on all three.
- The complete source, license and guides are public.
- Anyone can check a finding in a browser, and every finding shows its type of evidence.
- The assistant explains each decision and pauses when earlier runs conflict.
- The cavity census was recounted in full, and both programs now agree on all 978 layouts.

## Problems found this week

**Clicks were ignored while the lab was loading.** Choosing a study before loading finished did nothing and showed no message. A new user on a slow computer could have thought the lab was broken. It appeared as a macOS check that failed once and then passed. It's fixed, and a test now holds the lab in that state on every run.

**Pillow advisory CVE-2026-137940 is still open.** Version 13.0.0 is the latest, and no fix exists. The fault needs a program to call Pillow's `ImageMath` feature. A search found no use of it in the lab or in any installed core package. The dependency check will keep failing until Pillow is updated, which is deliberate: hiding it could hide the next one.

## What 1.0 should require

The original targets were set before we knew how slowly outside evidence arrives. I suggest a smaller set that must all be met, with the original numbers kept as longer-term goals.

| Requirement | Why it matters |
| --- | --- |
| 10 outside testers, at least 8 finishing a first experiment without help | Shows strangers can use it |
| 5 of them come back for a second session | Shows it's useful, not just usable |
| 2 independent reproductions | Shows results hold up elsewhere |
| 1 outside review of a study's method | Someone unconnected has looked for errors |
| 1 physical study with real measurements | Tests a simulation against the world |
| A security review by someone other than the author | The lab reads files from strangers |
| 60 days of public beta with no lost data or silently wrong result | Shows it's dependable |

**This lowers the bar from 25 testers to 10 and from five reproductions to two.** That's a choice for the owner. The reason for it is that ten people observed closely teach more than 25 counted.

## The next 90 days: weeks 79 to 91

| Weeks | Focus | Done when |
| --- | --- | --- |
| 79–80 | Publish the beta download and invite the first five testers | Five people have tried it and their obstacles are listed |
| 81–82 | Fix what stopped them, then invite five more | The most common obstacle no longer stops anyone |
| 83–85 | Measure one bench study, the fins or the rain channels | Real readings are recorded, whatever they show |
| 86–87 | Ask for outside checks of the cavity counts and one flagship study | Two requests answered |
| 88–90 | Review the code by module with the owner | A record of what a person checked |
| 91 | Reassess 1.0 against the list above | A new dated decision |

**Pause until testers respond:** new research fields, new workspaces, redesigns and more simulations. Thirteen weeks of features changed none of the zeros above.

## Decisions for the owner

Decided: stay in beta, publish the beta, use the shorter list. Still open:

1. Name the first five testers and a private address for replies.
2. Choose the first bench study.

## How this was checked

Evidence came from the automated check results, the private tester and return records, the study database, the repository's issues and pull requests, and the Python package index, all on 26 December 2026. The decision can be repeated with `python tools/cohort.py`, `python tools/pilot_report.py` and the public check workflow. The previous assessment is [week 65](WEEK-65.md).
