# qwxrk lab beta pilot

## Invitation draft

Could you spend ten minutes trying to reproduce a rainfall simulation in qwxrk lab? Extract the site ZIP and open beta.html in your browser. You can stop after saving your first result or try replaying it in the desktop lab. Please tell us how long it took and the first step that was unclear. If the result differs, include your settings and the first difference.

We would also welcome a review of the astronomy, water collection or mathematics study. What assumption would you test next? Please share only information you are comfortable making public, or reply privately with the saved feedback text.

## Prerelease notes

The site ZIP includes the browser experiments, guides, feedback form and desktop ZIP. The standalone lab ZIP contains the same desktop software. Use SHA256SUMS.txt to check your download. Desktop setup uses Python 3.12. Back up existing data and test in a new folder. The examples demonstrate reproducibility and have limited scientific scope. See BETA.md for the protocol.

## Maintainer checklist

1. Run `python tools/build_beta.py` in the configured environment. Check the versioned archives and SHA256SUMS.txt under dist/beta. Run the full test suite from an extracted lab and record which systems were actually tested. Check that the release source matches the tested distribution before publishing.
2. In week 11, invite first-time users and researchers across the three study areas. Track invitations, attempts, unassisted saves, elapsed times and successful desktop replays separately. Record missing responses as unknown. Ask permission before quoting a tester.
3. In week 12, group duplicate reports by study, version and first failing step. Reproduce each blocker in a fresh folder. Pause promotion for data loss, private data exposure or silently wrong results. Fix installation and replay blockers before usability requests. Add a regression check and ask the original reporter to retest.
4. Summarize attempts and outcomes with denominators, systems tested, unresolved discrepancies and changes made. List independent observations separately from repeated calculations. Keep the beta open if no independent review has arrived.
