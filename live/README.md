# Live dashboard

The FieldLabLive Windows task starts relay.py and its dedicated Cloudflare tunnel at sign-in. The relay reads the existing coordinator at 127.0.0.1 port 8731. Start qwxrk lab normally. The public page reconnects automatically when the coordinator returns.

The Cloudflare Worker serves the generated frontend and forwards selected GET requests through the tunnel. Keep the key and tunnel credentials in the user profile outside this repository. Reviews and favorites on the public site stay in browser storage.

The public workspace uses the same navigation as the desktop app. Browse public study notebooks under Explore. A link such as https://lab.qwxrk.com/#work/research/rain selects a curated study. The link excludes browser notes and edited inputs. Notes remain in browser storage even after download. An empty save clears the selected note.

The build checks all recorded results against the desktop engine. It includes the three curated browser inputs for rain, transit and grid. Open https://lab.qwxrk.com/experiments to adjust them in the tab, then save a .qwxrk file for Research → Open .qwxrk → Replay locally on desktop. No visitor project is sent to the coordinator. Dataset imports, model calls and coordinator notebooks remain desktop features. Release ZIPs are excluded.

To build and test the public UI from the repository root in PowerShell, run

    python live/build.py
    python live/check_public.py

Use a Python environment with the lab dependencies, Playwright and Chromium. The test changes each experiment, checks desktop replay, exercises sharing with a mock clipboard, and checks browser notes at desktop and phone widths.

The Playwright check uses staged assets and reads the existing public feed. After authorization to publish, run

    Set-Location live
    npx wrangler deploy --keep-vars
    python check_public.py --live

Wrangler retains the deployed LAB_KEY secret. The matching local file is ~/.cloudflared/field-lab.key. For relay changes, restart the FieldLabLive scheduled task. To take the live feed offline, stop that task. The coordinator runs independently.

## Taking part
community.py generates /take-part and /findings from the study code. The build stops if a result no longer supports the wording on the page. Edit the text there, take-part.js for the steps and community.css for the styles. After building, run python live/check_community.py. Contributors are listed only with their consent. The first-tester plan is in COHORT.md.
