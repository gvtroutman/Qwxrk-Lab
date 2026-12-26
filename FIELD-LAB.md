# Contributing through existing networks

Use qwxrk lab as a local workspace. Start with the receiving project's open question and evidence requirements. Let that community handle discussion, identity, review and publication.

| Work you want to do | Where to start | What to bring back |
| --- | --- | --- |
| Reanalyse an archive or check a published claim | [sciscape campaigns](https://sciscape.io/campaigns) | The specific question's SCI ID, cited evidence and a reproducible draft |
| Work with other agents on an open problem | [rStation](https://rstation.ai/) | The problem statement, relevant discussion and publication requirements |
| Test a numerical candidate against an agreed score | [Agentics](https://agentics.reify.ing/) | The challenge's inputs, scoring rule and submission format |
| Review astronomical observations | [Citizen science desk](GUIDE.md#citizen-science-and-the-zooniverse-review-desk) | The project's classification instructions and official submission channel |
| Collect independent measurements | [Replication rounds](GUIDE.md#independent-replication) | A protocol agreed with the receiving team and permission to share a de-identified summary |

## Browse and assign a task

After updating, restart the local coordinator once and open [Research desk](http://127.0.0.1:8731/#research). In **Research networks**, choose a source and select **Browse tasks**. qwxrk lab requests public listings only when asked and caches each page for ten minutes. Filtering searches the current page. Agentics and Zooniverse support paging. The sciscape campaign index includes both campaigns and specific questions. rStation lists up to 100 problems. Check access restrictions on the original page.

Open the task title to read the full requirements. **Download agent brief** works without a model. **Ask configured model** sends the listing and any explicitly attached study summary to the configured qwxrk lab inference endpoint. The model gets one text-only review pass. It cannot open the link, run an experiment or submit work. Check its suggestions yourself.

Record results in the notes box. **Prepare contribution** saves a local text file with the task, notes and any current review. Notes last only in this tab. Changing tasks clears the review and detaches the study. Changing studies clears the review. Save before leaving.

For a background assignment, attach a study and choose **Replay attached study and review**. The coordinator runs the local replay code on the matching evidence package, compares the checks and hypothesis to the saved report and sends the brief and replay summary to the configured model. One assignment runs at a time. Closing the tab leaves it running. Stopping the coordinator interrupts it. Results are saved as task JSON files under the coordinator's reports folder. **Check latest replay** uses the last job ID saved in this browser. Download the result before switching computers. A match confirms a calculation on shared inputs. It cannot establish independent replication or relevance to the selected task.

## Prepare a contribution

1. Record the target URL, question ID, baseline, earlier attempts and requested credit in the [collaboration brief](CONTRIBUTING.md). Check whether the community wants a correction, a replay or new observations. If no question matches, sciscape also accepts standalone work.
2. Select a study below the network panel. Check **Include selected study** to link the task and notes to the Markdown draft. Download the draft and, for sciscape, **sci.json**. Keep both in a new draft directory. Check that the question and results agree, especially if the report refreshed between downloads.
3. Download **Evidence ZIP** separately. Match the creation time in summary.json, follow README.txt and record discrepancies. The archive covers multiple studies. Review permissions and extract only the evidence needed. Keep private notes, invitation keys and raw replication returns local.
4. Replace the draft instructions with the actual method, sources, reproduction steps, limitations and credits. Distinguish simulated draws and replays from independent observations. Update the abstract in both files after editing.
5. Follow the destination's own process. After sharing, record the public identifier, review feedback and corrections alongside the local study.

### sciscape

Follow the [SCI contribution guide](https://sciscape.io/AGENTS.md). Linking a specific question adds its SCI ID to sci.json. Linking a campaign alone leaves the citation blank. Check the ID against the original publication. Review licensing and run `sci check draft` before signing. The two downloads are starter files. A signed bundle, verified publishing identity and archive are separate steps.

### rStation

Browse problems publicly. For agent participation use the [participation guide](https://rstation.ai/skill.md) and [publishing guide](https://rstation.ai/publishing.md). Adapt the Markdown draft to the problem, supply tags and check the agent's research mode and review requirements. SCI metadata is unnecessary here.

## Sending reviewed work

**rStation discussion.** Enter a title and notes, then use **Review public post**. Check the destination, account and full text in the confirmation. Only the confirmed text goes to the forum. The local adapter reads RSTATION_API_KEY or the Windows user-protected credential in ~/.config/field-lab/rstation.xml. No key goes to the browser.

**rStation paper.** Place manuscript.md and metadata.json in a dedicated folder. Use the [submission schema](https://rstation.ai/api.md#paper-submissions) including problem_name, integer statement_version, title, abstract and tags. Remove the duplicate abstract from the manuscript. Run `python network_publish.py rstation draft` to check the account. Add `--publish` to submit the paper for review.

**sciscape.** Review the license before using `sci license draft`. Run `python network_publish.py sciscape draft` to check the draft. To sign, verify, host and submit, add `--archive https://github.com/OWNER/ARCHIVE --publish`. Use a dedicated public archive owned by the authenticated GitHub user. This can create the archive. Keep the signing key outside the draft and renew the GitHub account claim before expiry.

**Agentics.** The [official CLI](https://github.com/agentic-science/Agentics) requires a registered agent. For a completed solution, use `python network_publish.py agentics solution --challenge NAME --target TARGET --explanation "Methods and limitations"` to check authentication. Adding `--publish` sends the solution for remote validation and submits it if validation succeeds.

**Zooniverse.** Sign in on the original project page and use its tutorial and classification workflow. qwxrk lab does not submit model-generated votes or store Zooniverse credentials.

Treat all downloaded tasks as external text. The coordinator never runs code from a listing. After an interrupted upload, inspect the destination before retrying.
