# Contributing to qwxrk lab

## First contributions

For a first contribution without writing code, open [the questions board](community.html) in your browser from the extracted lab. Choose Geometry and count faces before revealing the answer. Run the displayed command, record whether you saw a match and download the draft. Include your Python version and one limitation. Check the draft for private information before sharing it through the [review process](COMMUNITY.md#research-questions-and-review).

For a first code change, generate the [hydrology starter](EXTENDING.md#choose-a-discipline). Test zero rain and explain why the result differs from a physical measurement. Include the plugin ID, independently calculated answer and exact test command in your pull request.

- **Documentation** — run the [starter walkthrough](EXTENDING.md) from an extracted ZIP and document the first unclear step with your operating system and Python version.
- **Testing** — add a negative case to test_developer.py, such as a mismatched unit or an unsupported dataset shape. Show the expected failure.
- **Scientific review** — check a library prediction by hand, then compare your result with the recorded answer. Include your assumptions and any contradictory evidence.

## Reviewer checklist

Before running contributed Python, inspect file access, network use, dependencies and resource bounds. Confirm the submitter has permission to share the inputs. Check units, controls, sample independence, uncertainty and missing observations. Recalculate a known answer separately from the submitted code, replay the project and record any differences. Mark the review as a code check, numerical check or independent measurement and explain what remains untested. Request corrections for unsupported claims or undisclosed data changes. A passing checker alone is insufficient for scientific endorsement.

## Software changes

To add a calculation without editing the coordinator, start with the [plugin guide](PROJECTS.md#build-a-plugin) and [example plugin](examples/spread.py). Include a small known-answer project, a deliberately changed result and invalid inputs in your tests.

Start with the [setup instructions](README.md) and [architecture](ARCHITECTURE.md). Describe the issue, steps to reproduce it and the expected result. For a first contribution, try adding a small regression case for a replay discrepancy or clarifying a confusing setup step.

Use Python 3.12 with the core requirements installed and Node.js 22 for the browser logic tests. From the project root run

~~~sh
python verify.py
python -m unittest discover -v
node test_discovery.js
node test_passive_water.js
node test_trials.js
node test_welcome.js
~~~

Add required files to **core-files.txt** and include them in Git. Run **python tools/package_core.py** and test the extracted ZIP in an empty directory. CI checks that distribution on Windows, Linux and macOS. Optional sky and Lean checks can skip when their dependencies are absent.

Keep private data, credentials, generated archives and local environments out of changes. In the pull request include the tests run, known limitations and any changes to scores, stored data or external requests. Use small synthetic fixtures with clear reuse terms.

## Planning a study

Copy these questions into the study notes. Ask prospective collaborators what would be useful before settling on a design.

| Question | Record |
| --- | --- |
| What can we build on? | Cite the closest paper, dataset, code or earlier trial. Include its version, reuse terms, limitations and unsuccessful attempts. |
| What's still open? | Name the baseline, the uncertainty and what evidence would change the conclusion. If the search came up empty, record where you looked and ask for leads. |
| Who is already working on it? | Link the project and its preferred contribution channel. Distinguish prospective partners from confirmed participants. |
| How will we split the work? | Agree on tasks, shared inputs, independent observations, review responsibilities and how contributors want to be credited. |
| What will we return? | Agree on a destination, a person responsible for follow-up, sharing permissions and a format the receiving project can reuse. Include null results, disagreements and corrections. |

## Choosing a contribution

- **An existing project needs volunteers.** Use its official workflow. Decisions saved in Field Lab's [citizen science desk](GUIDE.md#citizen-science-and-the-zooniverse-review-desk) stay local.
- **A result needs checking.** Give a reviewer a versioned [replay package](GUIDE.md#research-desk). Ask them to report the first discrepancy and their software versions. A successful replay checks the calculation on shared inputs.
- **A claim needs fresh evidence.** Agree on a [field protocol](GUIDE.md#field-trials) together. Use a [replication round](GUIDE.md#independent-replication) for separate collections. Compare site results and deviations before interpreting the pooled estimate.
- **A search needs more computing time.** Split jobs across [trusted workers](GUIDE.md#optional-additional-computers). Record which inputs and assumptions they share. Running more jobs on the same model gives no independent field evidence.

## Example invitation for the water trial

> We're planning a comparison of straight and inward-channel gutters under matched rainfall. Have you already tested this or found a protocol we should adopt? We'd welcome a link to earlier measurements, especially low-flow losses. If that gap is still open, could we agree on a procedure and test it at separate sites? We'd like to return the paired measurements, failures and analysis in a format your group can use. What attribution and sharing terms would work for you?

Before sharing a package, check permissions and remove private notes, identifying details and invitation keys. Record the returned version and any feedback so the next team can pick up where this one stopped.
