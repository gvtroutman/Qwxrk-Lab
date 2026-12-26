---
title: 'Qwxrk Lab: a local workbench for small studies that others can rerun and dispute'
tags:
  - Python
  - reproducibility
  - preregistration
  - research software
  - citizen science
authors:
  - name: "[[CONFIRM: full name of corresponding author]]"
    corresponding: true
    affiliation: 1
affiliations:
  - name: "[[CONFIRM: affiliation, or Independent Researcher, with country]]"
    index: 1
date: 26 December 2026
bibliography: paper.bib
---

# Summary

Qwxrk Lab is a desktop application and Python library for planning, running and checking small computational studies. A study is a single text file. It holds the question, a prediction, the method and its version, the inputs, the sources, any limits the author knows about, and the result. Someone who receives the file can read it before running anything, replay the calculation on their own computer, and see exactly which values differ.

The software keeps apart several things that are easy to confuse: a prediction, a simulation, a measurement, a successful replay and an independent replication. It records failed runs and disagreements next to successes, and it does not let a later match erase an earlier mismatch. Everything runs locally without an account. It includes 22 example studies in water collection, heat transfer, astronomy, geometry and paired field trials.

# Statement of need

Sharing code and data makes a computational result easier to check [@Peng2011; @Sandve2013], but a successful rerun is often read as more than it is. Repeating a calculation on the same inputs shows that the calculation is repeatable. It does not show that the model is right or that new data would agree. Preregistration addresses a related problem, the blurring of prediction and explanation [@Nosek2018], but it usually happens in a separate registry, away from the code that later produces the result.

Qwxrk Lab is for people who run small studies without a research computing group: independent researchers, students and teachers, engineers comparing designs, and volunteers with their own measurements. They need a way to write down a prediction and decision rule first, run the study, keep the failures, and hand the whole record to a skeptical reader. The software aims to make that the default path.

# State of the field

Several mature tools address parts of this problem. Workflow systems such as Snakemake [@Molder2021] and AiiDA [@Huber2020] manage many dependent computations, and AiiDA records detailed provenance. DataLad [@Halchenko2021] versions data together with the commands that produced it. ReproZip [@Chirigati2016] captures the environment of an existing program so it can run elsewhere. Jupyter notebooks [@Kluyver2016] combine narrative with code. ReScience [@Rougier2017] publishes reviewed replications.

These tools record how a result was computed. Qwxrk Lab adds a layer they do not aim to provide: what the author predicted, what rule would decide the outcome, what kind of evidence a result represents, and how reviewers have disputed it. This layer does not fit easily into an existing tool. A workflow manager assumes a pipeline and a command line, and our intended users often have one calculation and a web browser. Notebooks mix code with content, so opening someone's study means trusting their code. Qwxrk Lab uses a data-only study file that carries no executable code and can be inspected safely first. The software complements the tools above and does not replace them. It has no scheduler for clusters, does not capture whole environments, and is unsuited to large pipelines.

# Software design

**Studies are data, and methods are code.** A `.qwxrk` file is JSON with a fixed set of fields. It names a versioned plugin but cannot contain or load one. Only the person starting the program can add a plugin. This costs convenience, because a recipient must already have the matching method, but opening an untrusted study never runs untrusted code. A change to a calculation requires a new plugin identifier, so older studies keep their meaning.

**Comparison is exact.** Results are compared as canonical JSON, and up to ten differing paths are reported. A general tolerance would be more forgiving, but it hides decisions about what counts as agreement. The cost of exactness is that small platform differences in floating-point arithmetic appear as mismatches that a person must examine.

**History is append-only.** Each run produces a receipt with hashes of the project, inputs, results and named source files, plus library versions. Receipts and reviews go into a local SQLite journal. The application offers no edit or delete action, and an earlier mismatch or dispute keeps a warning visible. Receipts are unsigned, so they detect accidental change and are not proof of authorship.

**Automation is bounded.** A research cycle can propose the next run, such as the capacity that best narrows a threshold or the site with the most influence on a mean. The user sets a budget of 2 to 12 runs and approves runs singly or as a group. Before each step the software explains the assumption, the alternative and the decision rule. It pauses if the same inputs recently failed or disagreed. It uses transparent rules rather than a language model. An optional connection to a model can critique a plan but cannot run one.

**Calculations are checked twice where possible.** The thermal comparison, for example, uses a dense solver and a separately assembled sparse solver. The tests also replay 148 records from eight earlier betas. The core uses NumPy [@Harris2020], SciPy [@Virtanen2020] and scikit-image [@vanderWalt2014], and the interface is served only on the local machine.

# Research impact statement

The software has so far been used by its developers. We know of no external publication that uses it, and no independent replication of our results has been reported.

Within the project it has supported three lines of work. The first is an exhaustive count of polycubes with two or more enclosed cavities, through 24 cells. It agrees with the independently published counts at 17 and 18 cells [@Pursey2026] and extends them. A companion manuscript describes that work, and its verification library is distributed with the software. The second applies timing predictions, fixed in advance, to public observations from the Transiting Exoplanet Survey Satellite [@Ricker2014] of the known planet host pi Mensae [@Huang2018]. One prediction failed its rule. A second, in a sector chosen before the data were examined, had too little coverage to decide. Both outcomes are kept in the example library. The third compares simulated heat sinks and rain collectors. Those results have not been tested physically, and measurement protocols are included for anyone who wants to try.

A public website offers a guided check of three of these findings. It asks a visitor to predict, recalculate one value and judge the result against its rule.

# AI usage disclosure

Generative AI tools were used extensively throughout this project. OpenAI Codex ([[CONFIRM: Codex model names and versions used]]) and Anthropic Claude Code (including Claude Opus 5.6) generated and revised most of the source code, tests, documentation and user interface. They also drafted this paper. The tools were used for code generation, refactoring, test writing, debugging, literature search and drafting. AI-generated calculations were checked by automated tests, by second implementations and, for the polycube counts, against published values.

[[CONFIRM: the authors must be able to state truthfully that human authors reviewed, edited and validated the AI-assisted output and made the core design decisions. Describe what was reviewed and how. Do not submit until this is true.]]

# Acknowledgements

[[CONFIRM: funding statement, or "This work received no external funding". Name contributors only with their consent.]] This paper uses data collected by the TESS mission and obtained from the Mikulski Archive for Space Telescopes.

# References
