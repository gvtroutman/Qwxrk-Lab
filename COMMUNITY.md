# Roadmap and governance

Qwxrk Lab is a research and development (R&D) foundation. Our MIT-licensed research workspace runs locally and is in beta. [Review the current studies](STUDIES.md) or [build an extension](EXTENDING.md). A replay demonstrates repeatability on the supplied inputs. New scientific claims need separate evidence.

## Research questions and review

The [participation guide](PARTICIPATE.md) covers individual contributions, a 50-minute practical, credit and archival preparation. The [offline board](community.html) offers six challenges, a plugin exercise, proposals and separate reviews. Downloads are private drafts. To start a public discussion, review the text and use the [issue tracker](https://github.com/gvtroutman/Field-Lab/issues) with the [question](.github/ISSUE_TEMPLATE/research-question.md) or [review](.github/ISSUE_TEMPLATE/scientific-review.md) prompts.

1. The proposer identifies the claim, prediction, source, controls, budget and stopping condition. Link the exact project version or commit.
2. A reviewer discloses conflicts and shared data, identifies the check performed and reports both confirming and contradictory results. Distinguish numerical agreement from independent evidence.
3. The maintainer records a decision in the discussion as **needs evidence**, **changes requested**, **accepted for the library** or **declined**. Include reasons, limitations and unresolved objections. Link corrections in both directions and retain the original result.
4. Ask before listing names or affiliations. Use project credit for contributions, sources for datasets and the review discussion for reviewer roles. Respect anonymous credit and disclose who collected, analyzed and checked the data.

### Dataset contributions

Provide a minimal, nonidentifying sample, permission to redistribute it, source citation and version, collection procedure, field dictionary, units and missing-value policy. Include exclusions, transformations and a checksum of the shareable original. Explain sample dependence and any training or validation split. Link restricted data through its authorized access process and supply a synthetic fixture instead. The software license does not grant rights to third-party observations.

For [paired imports](PROJECTS.md#import-paired-measurements), include four mapped columns, one unique pair ID per site and a hand-checked B minus A. Reviewers should replay from a clean copy and check exported files for unintended fields.

## Quarter three roadmap

| Weeks | Focus | Evidence we want |
| --- | --- | --- |
| 27–28 | Release foundation | Rebuilds from reviewed source, installation checks and dependency review |
| 29–30 | Research director | One bounded, auditable investigation from a research question |
| 31–32 | Research memory | Provenance, contradictions and prior failures visible when proposing a study |
| 33–34 | Discovery program | A falsifiable candidate finding or a well-supported negative result |
| 35–36 | Physical experiments | A preregistered comparison with calibrated observations if equipment permits |
| 37–38 | Research community | External contributions, review requests and documented corrections |
| 39 | Release decision | Published criteria assessed against actual platform, user and scientific evidence |

These are priorities for discussion. Timing depends on reviews and available measurements. Record proposed changes in [project issues](https://github.com/gvtroutman/Field-Lab/issues) with the problem, expected benefit, evidence and tradeoffs. Keep confidential details out of public issues.

## Decisions and accountability

The repository owner is the current decision maker for merges, releases and maintainer appointments. Contributors can propose changes through issues or pull requests. For significant changes, describe alternatives, compatibility effects and rollback steps before implementation. Record the rationale and unresolved objections with the decision. Request reconsideration with new evidence in the original discussion.

Maintainers review tests, provenance, resource limits, data handling and migration impact. Identify conflicts and seek a second reviewer for disputed findings. A merge accepts a software change. Scientific endorsement requires a separate review of the claim. Label simulated, observed and independently replicated results explicitly. Preserve negative results, credit contributions with consent and explain corrections alongside the original record.

## Participation

Use respectful, evidence-based discussion. Report harassment privately to a maintainer. The owner may moderate abusive content and restrict repeated misconduct. Avoid publishing credentials, personal information or sensitive findings. For security concerns, request a private contact before sending details. No dedicated reporting inbox is advertised yet.

For the next release we seek first-time installation reports, reproduction attempts on other operating systems and independent review of each study. Start with the [experiment protocols](FIELDWORK.md).
