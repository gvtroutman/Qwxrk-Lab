# First testers

Status on 26 December 2026: the pages are live at https://lab.qwxrk.com/take-part and /findings. No one has been invited, and none of the messages below have been sent.

## The goal of round one

Watch five people check a finding without help, then fix what stopped them. Five is enough to find the biggest obstacles. It isn't enough to estimate a success rate.

| Seat | Who to look for | Finding to check |
| --- | --- | --- |
| 1 | An engineering student | Fins: `/take-part#thermal` |
| 2 | Someone who builds or tests hardware | Rain channels: `/take-part#water` |
| 3 | An amateur astronomer | Star dips: `/take-part#astronomy` |
| 4 | A teacher who might use it in class | Their choice |
| 5 | A scientific Python developer | Their choice, then the code |

Choose people who haven't seen the project. Start round two only after fixing anything that stopped two or more people, or any wrong number.

## Before inviting anyone

- [x] The new pages are live and pass their browser checks.
- [ ] You have chosen the five people and approved each message.
- [ ] You have picked a private address for replies.

## The invitation

> **Subject:** Could you check one of our results?
>
> Hi [name],
>
> I'm building Qwxrk Lab, an open research project, and I need people outside it to check our results. Would you try one? It takes about 10 minutes in a browser, with nothing to install: [link]
>
> At the end you'll get a short summary. Please send it back to me with the first thing that confused you. If you get stuck, stop there and tell me where. That's just as useful.
>
> It's optional, and I won't quote or name you without asking first.
>
> [your name]

**One follow-up, a week later:** "Did you get a chance to try it? If not, no problem. If you got stuck, just tell me where." Don't write again after that.

**After someone finishes:** ask whether they'd come back for a second finding, and whether they could test one with their own measurements or their own model.

Longer invitations for each audience are in [OUTREACH-63-64.md](OUTREACH-63-64.md).

## Recording what happens

1. Give each person a number. Keep the list of names somewhere else.
2. Run `python tools/cohort.py`. The first run creates `data/cohort.csv`, which Git ignores.
3. Add one row per event: `code,date,event,study,status`.

| Event | When to use it |
| --- | --- |
| invited, declined | A message was sent, or the person said no |
| recalculation | They completed the online check using our table |
| reproduction | They used new measurements or their own model |
| review | They assessed a study's method in writing |
| code | They contributed a change or a plugin |

Mark a row `verified` only after reading the evidence yourself. Until then use `reported`, which never counts toward a target. Timed first attempts and return visits still use the [pilot records](PILOT.md).

## What counts

An online check is a recalculation. It shows that our table adds up and that a stranger can follow it. It doesn't count as one of the five independent reproductions. Site visits, downloads and unanswered invitations count for nothing.
