# Data management and archiving

How to look after study data, and how to make a version that others can cite. Nothing has been deposited yet, and no DOI exists.

## While a study is running

| Question | What to do |
| --- | --- |
| What was predicted? | Save the prediction and decision rule before looking at results. Commit it, so the date is recorded. |
| What was measured? | Keep the original file unchanged. Put corrections in a new file and say why. |
| What do the columns mean? | Record names, units, missing-value codes, the instrument and its calibration. |
| What went wrong? | Keep failed trials and excluded rows, with reasons. |
| Who owns it? | Write down the source, version, license and permission to share before importing it. |
| Is it private? | Keep names and locations out of study files. Local notebooks store full inputs, so read [EVIDENCE.md](EVIDENCE.md) first. |

The `data/` folder holds local work and is never committed or packaged. Back it up separately with `python launch.py --backup`.

## What goes in an archive

**Include:** the exact source commit, license, `CITATION.cff`, requirements, protocols, inputs you may redistribute, complete results including failures, and replay instructions.

**Leave out:** `data/`, notebooks, keys, tester records, correspondence, and any data whose license doesn't allow sharing. For TESS observations, link to the archive at MAST and give the file hash.

## Making a citable version

1. Finish the [release checklist](RELEASE.md) and tag the commit.
2. Clone the tag into an empty folder. Run `python tools/package_core.py`, then the tests. Archive only what passes.
3. Search the files for names, email addresses, personal paths and keys.
4. Connect the repository to [Zenodo](https://zenodo.org) or upload the files yourself. Check the author list and license before publishing. A published record can't be deleted freely.
5. Add the version, release date and DOI to `CITATION.cff` and `CITATION.bib` in the next commit.
6. Download the archived copy and replay one study from it.

Archive a research dataset separately from the software, so each can be cited and corrected on its own. Use the version DOI when citing a result. If you find an error, publish a new version, explain the change, and leave the old one visible.

## Who decides

The repository owner approves deposits and releases. Contributors choose how they are credited. See [governance](COMMUNITY.md#decisions-and-accountability).
