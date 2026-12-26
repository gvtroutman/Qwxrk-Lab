# Maintaining qwxrk lab

See the [release roadmap](ROADMAP.md) and [upgrade guide](YEAR-ONE.md). Run `python -m unittest test_beta_compatibility` before each freeze. The manifest records canonical project hashes from checksum-verified beta.1 through beta.8 archives. The 148 records share 21 fixtures. Each unique input project is replayed once. Preserve older fixtures before editing examples. The GitHub workflow runs this check and the synthetic notebook recovery test on all three native operating systems. Include actual job results in the release decision.

## Freeze a private candidate

After building and reviewing both ZIPs, run `python tools/freeze_source.py`. This creates an independent Git history in a temporary directory using only the checked desktop files plus Git checkout settings. The resulting bundle is private. It omits development history and does not update the development branch. Record the printed commit and a separate checksum for the bundle.

~~~sh
git clone -b main dist/beta/qwxrk-source-0.7.0-beta.10.bundle clean-lab
cd clean-lab
python tools/freeze_source.py --check
python launch.py --verify
~~~

Use the new environment's interpreter to run `tools/build_beta.py` twice. Compare both resulting ZIP hashes with the original version-specific checksums using the same Python and compression toolchain. Run the platform matrix on the frozen revision before promotion. A wheel resolution check alone cannot verify runtime behavior. Keep audit failures visible and require review before distribution.

The current decision process is in [community governance](COMMUNITY.md). The optional manuscript exporter runs in the coordinator's Python environment. Install requirements-manuscript.txt there before using it.

Use python tools/build_beta.py twice with the same source and toolchain. ZIP timestamps and permissions are fixed. Each rerun checks existing versioned archives before copying either file. A different archive requires a new version or a separate clean checkout. Public study bundles contain deterministic reference hashes. Machine-specific run receipts remain in dist/run-receipts. Preserve the matching SHA256SUMS version file with each release.

The dependency job checks pinned core and optional packages and resolves the transitive core dependency set. Review any finding before release. A dependency audit does not check application logic, unlisted system libraries or scientific validity.

## Proposed release responsibilities

The repository owner makes release decisions until maintainers are publicly named. A release steward records the source revision, exact artifacts, checksums, supported environments and rollback plan. A reviewer checks installation, replay and changes to data handling. A study reviewer checks the methods and scope of scientific claims. Record who actually performed each check and any conflicts of interest. Leave unfilled roles visible.

Use issues for reproducible, non-sensitive bugs. Prioritize data loss, exposure of private material and silently incorrect calculations. Pause promotion of affected builds until a regression test and independent retest are available. Document disagreements, publish corrections with references to affected versions and preserve negative findings.

## Trust and privacy checklist

- Review changes to local storage, network destinations, plugin execution and distribution contents. Inspect dependencies in a fresh environment and record the limits of any security review.
- Desktop notebooks store full inputs and results by default. Disable recording before a sensitive run. Receipts are separate. Inspect all exports before sharing. Literature searches can contact public services.
- Load only reviewed Python plugins. Keep coordinator access local. Do not include a worker key, personal paths, unpublished data or identifiers in a public report. Use a confirmed private maintainer channel for sensitive issues. If none is available, request a private contact without describing the issue publicly.
- Keep the release manifest explicit. The optional instrument station is outside the core ZIP. Its manual is provided for reference. Never interpret simulations as physical validation.

## Candidate checklist

1. Start from the intended source revision. Record the commit and ensure the source tree can reconstruct the package without untracked dependencies. Choose an unused version. Preserve prior ZIPs and their version-specific checksum lists.
2. Run python tools/build_beta.py. Extract the resulting desktop ZIP outside the working tree. Follow the installation guide in a clean environment on each supported platform. Run python -m pip check, python verify.py, python -m unittest discover -v and each test_*.js with Node. Record optional tests skipped and why.
3. Rebuild the website from extracted source. Check download links, all recorded studies, browser-to-desktop replay and intentional mismatches. With the beta.1, beta.2 and beta.3 archives and checksum lists available in dist/beta, run python tools/assess_release.py from the source tree. Do not load old plugin code to check a data file.
4. Run python tools/review_beta.py and python tools/pilot_report.py. Review independent evidence, open defects and platform results separately. A green automated run alone does not approve publication.
5. Draft release notes describing changes, migrations, limits and known issues. Verify the release tag matches the tested source and make publication a separate explicit decision.

## Compatibility and recovery

Preserve existing qwxrk/1 readers and versioned calculation methods. Give breaking calculation changes a new plugin ID. Test migration on copies of representative databases before promising an upgrade path. Announce deprecations and document affected workflows.

Before upgrading, stop the coordinator and back up the complete run folder separately from the software. Test a new build in a separate folder. If a release fails, stop it, retain the failed state for diagnosis, verify the previous archive against its saved checksum and restore the matching pre-upgrade backup into a fresh folder. Check a known project and its evidence history before resuming. Avoid opening newer databases with older software.
