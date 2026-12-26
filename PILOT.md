# Weeks 24–25 · Researcher pilot

The goal is to observe where a new user needs help, whether they can replay a result and whether they return. No invitation has been sent. Use the local beta.6 site ZIP. Keep identifiers, participant correspondence and recordings out of the repository. The kit has no submission endpoint.

## Week 24 · First attempts

Aim for 25 first attempts in five small rounds. Start each round with someone unfamiliar with the project. Seek five students, five independent researchers, five citizen scientists, five engineering users and five scientific Python developers. These are recruitment targets. Record invitations separately from actual attempts. Never count internal checks, downloads or unanswered invitations as testers.

| Audience | First task in pilot.html | What to ask after the timer stops |
| --- | --- | --- |
| Students | Mathematics, #grid | How did you recognize three points on a line? |
| Independent researchers | Desktop setup, #install | What did the matching result establish? |
| Citizen scientists | Astronomy, #transit | What might change with a different window? |
| Engineering users | Water collection, #rain | What else would you measure before building it? |
| Scientific Python developers | Plugin development, #plugin | Which interface or test required the most work? |

The installation track starts with 64-bit Python 3.12 installed. The plugin and notebook tracks start with the desktop lab already configured. Keep setup time separate from the plugin benchmark. Use only public or synthetic example data. The desktop stores notebook snapshots locally by default. Background literature services can make external requests.

## Draft invitations for review

**First-time browser user**

Would you try one short experiment in qwxrk lab? I’m interested in where the interface slows you down, including anything that prevents you from finishing. Allow about ten minutes. Extract the site ZIP and open pilot.html. Choose the task in my invitation and try it before watching any walkthrough. You can stop at any time. The page sends nothing automatically. If you’re comfortable, reply privately with the summary file and the first step that felt unclear.

**Researcher or engineer**

Could you spend about 20 minutes testing whether another person can reproduce a qwxrk lab result? Choose Desktop setup in pilot.html with Python 3.12 installed, or choose Thermal engineering for a browser-only methods review. Please tell me which claim the evidence supports and one alternative explanation or missing control. No private research data is needed. Participation is optional. You can return the summary and comments privately or decline to share them.

**Plugin author**

Would you try building a small extension for qwxrk lab and tell me where the developer guide falls short? Allow up to an hour after installation. Choose Plugin development in pilot.html. Please inspect the Python code before running it. A failed build is useful feedback. If you choose to reply, send the summary and the first confusing instruction without including personal paths or credentials.

## Facilitation and consent

Explain the task, voluntary nature, intended use of the summary and who will see it. Ask separately before observing a screen, recording or quoting. Avoid collecting recordings by default. Let the tester work without coaching. Mark any hints or use of a walkthrough as assistance. If setup fails, capture the first failing step and exit. Do not reset the clock to improve the result.

Check a saved file by replaying it if the tester elects to share it. For water at capacity 10 expect 25.30% modeled capture. The 30-minute astronomy estimate is 290.55 ppm. For grid check that the saved result contains at least one triple. For installation inspect the cube replay status. For the developer track inspect the changed fixture and confirm its independent expected answer.

## Week 25 · Return visits and triage

**Draft follow-up**

Thanks for the first attempt. Have you tried qwxrk lab again since then? If you’d like a second task, select Return visit in pilot.html and choose Research notebook or Thermal engineering. Could you tell me what you could now do without help and what still got in the way? A short reply is enough. Please leave out unpublished results.

For paired measurements, the synthetic mean changes from +2 mL to −2 mL without Hill. Ask whether the tester can distinguish site sensitivity from evidence of causation. For the thermal study, the finned design loses at conductance 0.24 and 0.40. The model lacks calibrated physical measurements. Record the reasoning separately from self-reported completion.

1. Run **python tools/pilot_report.py** to create the ignored data/usability-0.7.0-beta.10 folder. Review voluntary JSON returns before adding them. Assign each person one unrelated positive numeric code. Save one first attempt as 12-first.json and one later attempt as 12-return.json using that person's code. Never overwrite a first attempt with a retest.
2. Run the same command again for dist/usability-0.7.0-beta.10.md. The tool validates fields, separates first and return attempts and counts sub-five-minute browser saves and sub-hour plugin replays. Timings include switching tabs. Check any sub-second attempts manually. Keep invited retests separate from evidence of spontaneous retention.
3. Group repeat difficulties by task and first failing step. Investigate exposure of private data, data loss or incorrect calculations immediately. Reproduce blockers in a clean extraction. For each fix record the affected version, a minimized example, a regression test and the retest outcome. Keep reports with sensitive information off public trackers.
4. Keep the independent release review separate. Use **python tools/review_beta.py** and its private CSV only for manually verified observations. A timed form does not establish an independent scientific review. Remove private correspondence and code mappings when follow-up is complete.
