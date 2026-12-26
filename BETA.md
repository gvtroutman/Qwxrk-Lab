# Test qwxrk lab 0.7.0-beta.10

**Invited to the usability pilot?** Open **pilot.html** in the extracted site before reading the walkthrough. Choose the assigned task and start the timer. Return and stop it after the first save, the requested result or a blocker. Save the reviewed summary if you want to share it. The first three tasks require only a browser. For a second session choose **Return visit**. For written feedback use **beta.html**.

Can you reproduce a result and explain what it means? Record where you hesitate, even if you finish. A browser is enough for the first part.

## Week 11 · Try a first run

1. Extract the site ZIP and open **beta.html**. Choose **Open rain experiment**. Keep the original layout. Write down the capture percentage at capacity 35, change capacity to 10 and record the new percentage. Save the second run as a .qwxrk file.
2. Explain the change in your own words before opening **Compare your results**. Record how long it took to save the run and any step where you needed help.
3. For a desktop replay, extract **qwxrk-lab.zip** from the site or use the separate lab ZIP. Use a fresh directory. Follow **install.html** or the desktop README with 64-bit Python 3.12. Initial setup needs internet access. Only run trusted Python code. The lab is unsandboxed and literature searches can contact external services.
4. In **Research desk → Portable projects**, open your saved file and choose **Replay locally**. Compare it with the browser result. If you started with only the lab ZIP, try examples/rain.qwxrk as your baseline.

For a separate installation check, run `.venv\Scripts\python.exe beta_check.py` on Windows or `.venv/bin/python beta_check.py` on macOS or Linux from the extracted lab folder. Expect six matches, a detected discrepancy and a successful exit. The check only uses bundled examples and runs offline. Record any failed check before changing your environment.

## Week 12 · Review a method

Choose a study from the project guide in **FIELDWORK.md**. Save the unchanged run. Predict what will happen if you change one assumption, then run that test and keep both results. Which claim does the evidence support? What could falsify it? A matching replay confirms a calculation. Independent validation needs separate evidence, such as measurements collected outside the simulation.

## Return feedback

Use **beta.html → Give feedback** to preview, copy or save a report locally. Alternatively, include your version, system, steps, expected outcome and actual outcome in a [GitHub issue](https://github.com/gvtroutman/Field-Lab/issues/new) or reply to your inviter. Include the first differing value and units for a mismatch. Successful attempts help too.

GitHub issues are public. Check the report before sharing. Omit personal information, private paths, secrets, unpublished data and sensitive security details. No upload is required.
