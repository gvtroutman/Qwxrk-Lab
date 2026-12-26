# qwxrk lab 0.7.0-beta.9 | Weeks 66 and 67

26 December 2026 | Private candidate | Hold public distribution

Use the frozen source bundle for this assessment. The development directory has continued to change since the freeze, including the dashboard and question helper. The private bundle has a separate root commit and contains only the 406 desktop files plus Git checkout settings. The working branch is not the release source. No public tag, push, deployment or invitation was made.

## Candidate identity

| Artifact | SHA-256 |
| --- | --- |
| qwxrk-lab-0.7.0-beta.9.zip | 089459070d4a5e8209ea23ce0202647cd13a74889f34b40534b1fc135408d00a |
| qwxrk-site-0.7.0-beta.9.zip | 9edc4773ad4eeca9718c0d25dfb2482f63aedd3cb22db855afb0d0d98636441d |
| qwxrk-source-0.7.0-beta.9.bundle | d038d16b69d719a9d1c23c36e18d2c13831e062d674dffbc0c80f5ae5e78491b |

The frozen commit is 0d65d0047b281ad1f321a25fc60c5d735259b485. Compare these hashes with a trusted copy before extracting. The bundle is an internal review artifact. Keep it separate from any future public release assets.

~~~sh
git clone -b main qwxrk-source-0.7.0-beta.9.bundle clean-lab
cd clean-lab
python tools/freeze_source.py --check
python launch.py --verify
python launch.py --report
~~~

## What passed

- Windows AMD64, Python 3.12.10. Fresh extraction, Start.cmd --verify, pip check and --report succeeded. Two fresh-environment builds reproduced both versioned ZIP hashes. All 284 distinct static local page-to-file references resolved. The site embeds the exact desktop ZIP and all 21 recorded projects. The versioned roadmap is included as Markdown and HTML.
- A stopped synthetic beta.8 notebook was copied through Start.cmd --upgrade to a fresh beta.9 installation. The conclusion and project replay survived the copy, an offline restore under beta.8 and a recheck of the untouched original. No personal notebook or running database was used. This is one migration case, not a general schema guarantee.
- The clean source checkout replayed all 148 historical records across beta.1 through beta.8 plus 21 current projects. They share 21 distinct fixtures. The compatibility test verifies canonical content against historical hashes before replay, using no old executable code. It runs on the three operating systems in the packaged workflow.
- Full discovery in the Windows research environment against the frozen source ran 380 tests. 379 passed and the optional sky module was skipped.
- Fresh core checks passed 27 targeted tests, five topology reference tests, verify.py and four JavaScript suites. Four optional sky tests passed separately using the existing sky interpreter and copies of four cached catalogs. Chromium checks on the frozen source covered desktop workflows at 320, 375, 768 and 1320 pixels.
- Python 3.12 wheel resolution passed on Windows for Windows AMD64, manylinux 2.28 x86_64 and macOS 14 Intel and arm64 targets. Native Linux and macOS installation, recovery and execution are still unverified. The GitHub Actions matrix is prepared and has not run for this local bundle.

## Dependency decision

pip-audit 2.10.1 reported CVE-2026-137940 for Pillow 13.0.0 in the core, manuscript and sky pins and the resolved core audit. Direct checks of the agent and solver requirements reported no findings. This does not cover every optional transitive dependency. The [GitHub advisory](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) lists moderate severity and no patched version. No direct ImageMath reference was found in the packaged Python source. Indirect use has not been ruled out. Do not suppress the finding or treat it as resolved.

**26 December follow-up.** The advisory still lists every Pillow release through 13.0.0 as affected, so neither an upgrade nor a downgrade helps. A search of the installed packages for the core, sky, manuscript, agent and solver requirements on Windows with Python 3.12 found ImageMath only inside Pillow itself. The search covered Python source and compiled extensions, not names built at run time. A release test now fails if packaged Python source uses ImageMath. The finding stays open and the dependency check keeps failing until a fixed Pillow release is pinned and tested.

## Before distribution

1. Recheck upstream, review exposure and test an appropriate fixed dependency when available. Run the resolved core and pinned optional audits again. If pins or code change, create a new version and new hashes.
2. Run the frozen revision on native Linux and macOS. Collect launcher, backup and restore, compatibility, browser and rebuild results from each platform.
3. Obtain an independent method review, an unaided first save and an external replay. The prepared invitation drafts remain private. No adoption claim follows from internal testing.
4. Review permissions and artifacts with the release owner before any public push, tag or site change. Retain prior archives and backups for rollback.
