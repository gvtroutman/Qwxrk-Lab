"""Generate the public participation and findings pages from checked study results."""
from html import escape
import json
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
sys.path.insert(0, str(ROOT))
from discovery_replay import evaluate

ASSETS = {"take-part.html", "take-part.js", "findings.html", "community.css"}
ISSUES = "https://github.com/gvtroutman/Qwxrk-Lab/issues/new"
DOWNLOAD = "https://github.com/gvtroutman/Qwxrk-Lab/releases/tag/v0.7.0-beta.10"
CLASSES = {
    "exact": ("Exact calculation", "Checked arithmetic or geometry. It settles the stated case only."),
    "simulation": ("Simulation", "A model with stated assumptions. Real hardware may behave differently."),
    "observation": ("Observation", "Measured data from a telescope or instrument, analyzed here."),
    "physical": ("Physical experiment", "Our own bench measurements with calibration records."),
    "replicated": ("Independently replicated", "Confirmed by someone outside the project with their own evidence."),
}


def span(values):
    return f"{min(values):.1f}% to {max(values):.1f}%"


def ordinal(n):
    return f"{n}" + ("th" if 10 < n % 100 < 14 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th"))


def engineering(name, plan):
    rows, _ = evaluate(name, plan)
    rows = [r for r in rows if r["stage"] == "challenge"]
    heat = name == "thermal"
    table, gains = [], []
    for r in rows:
        # Visitors calculate from these rounded values, so grade against them too.
        a, b = round(r["baseline"], 6), round(r["candidate"], 6)
        gain = 100*(b/a-1 if heat else b-a)
        if round(gain, 1) != round(100*r["gain"], 1):
            raise ValueError(f"Rounded {name} table changes the recorded gain")
        gains.append(gain)
        table.append([f"{r['setting']:g}", f"{a:.6f}" if heat else f"{100*a:.4f}%",
                      f"{b:.6f}" if heat else f"{100*b:.4f}%", f"{gain:+.1f}"+("%" if heat else " points")])
    return dict(gains=gains, stress=[100*r["sensitivity_gain"] for r in rows], table=table)


def studies():
    """Return the three guided checks. Fail if a result no longer supports its wording."""
    plans = json.loads((ROOT/"discovery_protocol.json").read_bytes())
    heat, rain = (engineering(name, plans[name]) for name in ("thermal", "water"))
    if not (min(heat["gains"]) >= 5 and max(heat["stress"]) < 0
            and min(rain["gains"]) >= 5 and min(rain["stress"]) >= 5):
        raise ValueError("Study outcomes changed. Rewrite the participation text.")
    plan = plans["astronomy"]
    cycles, outcome = evaluate("astronomy", plan)
    events = json.loads((ROOT/"examples/forecast-events.json").read_bytes())["events"]
    failed = next(r for r in cycles if r["meets"] is False)
    depths = {e["phase"]: e["corrected"]/10 for e in events if e["width"] == plan["width"]
              and e["cycle"] == failed["cycle"] and e["corrected"] is not None}
    rank = sum(v >= depths[0] for v in depths.values())
    if (rank != failed["corrected_rank"] or outcome != "not met"
            or [r["corrected_rank"] for r in cycles] != [None, 1, 1, None, rank]):
        raise ValueError("Astronomy outcome changed. Rewrite the participation text.")
    first, task = heat["table"][:2]
    wet, pour = rain["table"][:2]
    public = [dict(
        id="thermal", field="Engineering", title="Do short fins shed more heat than tall ones?",
        blurb="Two cooling designs use the same amount of metal. We simulated both.",
        predict="Six short fins against four tall fins. Will the short fins win by at least 5% at every airflow setting we tried?",
        options=["Yes, at every setting", "Only at some settings", "No, never by that much"],
        calculate="How much more heat do the short fins remove?",
        head=["Airflow setting", "Tall fins", "Short fins", "Gain"],
        worked=f"Example at setting {first[0]}: {first[2]} ÷ {first[1]} − 1 = {first[3]}",
        prompt=f"At setting {task[0]}, tall fins score {task[1]} and short fins score {task[2]}. What is the gain in percent?",
        help="Divide short by tall, subtract 1, then multiply by 100.",
        answer=round(heat["gains"][1], 3), tolerance=.15, unit="%", hidden=1, table=heat["table"],
        rule="It passes only if the gain is at least 5% at every setting.", verdict="pass",
        because=f"The gains run from {span(heat['gains'])}, so the rule is met at every setting.",
        twist=f"There's a catch. When we halved airflow for the short fins only, they lost at every setting, by {span([-x for x in heat['stress']])}.",
        limit="This is a simulation. Nobody has measured these fins yet.",
        next="Measure both fins at matched airflow and record the pressure drop."),
      dict(
        id="water", field="Water", title="Can a different channel layout catch more rain?",
        blurb="One surface funnels rain to a single lane. The other spreads it over three.",
        predict="Three outlet lanes against one center funnel. Will three lanes capture at least 5 percentage points more in every rainfall we tried?",
        options=["Yes, in every rainfall", "Only in some", "No, never by that much"],
        calculate="How much more rain do three lanes catch?",
        head=["Rainfall setting", "Center funnel", "Three lanes", "Gain"],
        worked=f"Example at setting {wet[0]}: {wet[2]} − {wet[1]} = {wet[3]}",
        prompt=f"At setting {pour[0]}, the funnel captures {pour[1]} and three lanes capture {pour[2]}. What is the gain in percentage points?",
        help="Subtract the funnel from the three lanes.",
        answer=round(rain["gains"][1], 3), tolerance=.15, unit="points", hidden=1, table=rain["table"],
        rule="It passes only if the gain is at least 5 points in every rainfall.", verdict="pass",
        because=f"The gains run from {min(rain['gains']):.1f} to {max(rain['gains']):.1f} points, so the rule is met every time.",
        twist=f"Giving both layouts the same friction still leaves {min(rain['stress']):.1f} to {max(rain['stress']):.1f} points, so friction alone doesn't explain the gain.",
        limit="This is a simulation. It leaves out splash, wind and water soaking in.",
        next="Pour measured water over both layouts at the same tilt, then weigh what each one collects."),
      dict(
        id="astronomy", field="Astronomy", title="Does a star dim when we predicted it would?",
        blurb="NASA's TESS telescope watched a star with a known planet. We predicted when the planet would dim it.",
        predict="In each usable cycle, will our predicted time be among the two deepest dips?",
        options=["Yes, in every usable cycle", "Only in some cycles", "No, in none of them"],
        calculate="Where does our predicted dip rank?",
        head=["Cycle", "Times observed", "Predicted dip", "Rank"],
        worked="How ranking works: rank 1 is the deepest dip. Count every dip at least as deep as ours, including ours.",
        prompt=f"In cycle {failed['cycle']}, our predicted dip measured {depths[0]:g} ppm. (Ppm means parts per million. A negative dip means the star got brighter.) "
               f"Here are all {len(depths)} dips: " + ", ".join(f"{v:g}" for v in sorted(depths.values(), reverse=True))
               + ". What rank is ours?",
        help=f"Count how many of the numbers are {depths[0]:g} or higher.",
        answer=rank, tolerance=0, unit="", hidden=cycles.index(failed),
        table=[[str(r["cycle"]), str(r["corrected_n"]),
                "Missing" if r["corrected_predicted"] is None else f"{r['corrected_predicted']:g} ppm",
                "Not usable" if r["corrected_rank"] is None else ordinal(r["corrected_rank"])] for r in cycles],
        rule="It passes only if our dip ranks 1st or 2nd in every usable cycle.", verdict="fail",
        because=f"It ranked 1st twice, then {ordinal(rank)} of {len(depths)} in cycle {failed['cycle']}. One miss is enough to fail this rule.",
        twist="Two cycles have no usable prediction. Missing data doesn't count as a pass or a fail.",
        limit="The planet, pi Mensae c, was confirmed by other teams in 2018. A miss here tests our timing forecast, not whether the planet exists.",
        next="Repeat with a sector that covers at least three complete cycles.")]
    return public, dict(heat=heat, rain=rain, failed=failed)


def findings(data):
    def example(key):
        return json.loads((ROOT/f"examples/{key}.qwxrk").read_bytes())["expected"]
    heat, rain, failed = data["heat"], data["rain"], data["failed"]
    held, cubes, cast = example("holdout"), example("cubes"), example("forecast")
    low, high = cast["matched"]["percentiles"]
    scored = [r for r in held["cycles"] if r["corrected_rank"] is not None]
    if (held["decision"] != "insufficient coverage" or len(scored) != 1 or not low < 0 < high
            or cubes["A"]["area"] != cubes["B"]["area"]):
        raise ValueError("A recorded finding changed. Rewrite the findings text.")
    return [
        dict(kind="simulation", state="Passed, with a catch", title="Short fins beat tall fins, until airflow is restricted",
             text=f"With equal metal, short fins removed {span(heat['gains'])} more heat. Halving airflow for the short fins reversed the result at every setting.",
             change="A bench test where short fins run hotter at matched airflow.", check="thermal"),
        dict(kind="simulation", state="Passed", title="Three outlet lanes catch more rain than one funnel",
             text=f"The gain was {min(rain['gains']):.1f} to {max(rain['gains']):.1f} percentage points across four rainfall settings.",
             change="A measured gain below 5 points in any comparable rainfall.", check="water"),
        dict(kind="observation", state="Failed its rule", title="A predicted dip went missing in one cycle",
             text=f"We tried to forecast when a known planet dims its star. In TESS Sector 8 the predicted dip ranked 1st twice, then {ordinal(failed['corrected_rank'])} of {failed['corrected_n']}. The rule required 1st or 2nd every time.",
             change="At least three new, fully covered cycles that all rank 1st or 2nd.", check="astronomy"),
        dict(kind="observation", state="Not enough data", title="A fresh TESS sector couldn't settle it",
             text=f"Sector 11 had one usable cycle and the plan required three. In that cycle the predicted dip ranked {ordinal(scored[0]['corrected_rank'])} of {scored[0]['corrected_n']}.",
             change="A sector with three or more usable cycles.", study="holdout"),
        dict(kind="observation", state="Not conclusive", title="One sector was too noisy to confirm our timing",
             text=f"The median difference was {cast['primary']['difference']} ppm (parts per million), but the plausible range, {low} to {high} ppm, includes zero. The planet itself is already confirmed.",
             change="More observed cycles, giving a range that excludes zero.", study="forecast"),
        dict(kind="exact", state="Settled", title="Equal surface doesn't mean equal volume",
             text=f"Two cube shapes both expose {cubes['A']['area']} faces but contain {cubes['A']['volume']} and {cubes['B']['volume']} cubes.",
             change="Only a counting error. One example is enough to disprove the general claim.", study="cubes"),
    ]


QUESTIONS = [
    ("Do short fins still win in real air?", "Two sets of fins, a heater, a fan and a calibrated temperature sensor.",
     "A repeatable temperature difference at matched airflow and power."),
    ("Does the three-lane layout work with real water?", "Two channel panels, a measured water supply and a scale.",
     "Collected and spilled water, weighed separately at the same tilt."),
    ("Can early dips predict the timing of later ones?", "Public TESS data, an error estimate for the forecast and a plan fixed before looking.",
     "A forecast error smaller than the measuring window, then a match in data it wasn't fitted to."),
]
ROADMAP = [
    ("Now", "Find our first outside testers", "We have no outside checks on record yet. We want to learn where people get stuck."),
    ("Next", "Measure the fins and rain channels", "The bench plans are ready. The measurements aren't."),
    ("Then", "Write up the software for review", "A paper and an archive that others can cite."),
    ("After that", "Decide on version 1.0", "Only after outside testers, reproductions and measurements support it. Otherwise the beta continues."),
]


def page(source, path, title, description, body, script=""):
    """Reuse the experiments page header so navigation stays in one place."""
    head = source[source.index('<div class="dark mast">'):source.index("<main>")]
    head = head.replace('href="#projects"', 'href="/experiments"')
    if head.count(f'<a href="{path}"') != 1:
        raise ValueError("Navigation link missing for "+path)
    head = head.replace(f'<a href="{path}"', f'<a aria-current="page" href="{path}"')
    return f'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{escape(description)}">
<title>{escape(title)} · Qwxrk Lab</title><link rel="icon" href="/trace.svg" type="image/svg+xml">
<link rel="stylesheet" href="/experiment.css"><link rel="stylesheet" href="/community.css">
</head><body>
{head}<main class="wrap community">
{body}
</main>
<footer><div class="wrap"><b>Qwxrk Lab</b><a href="/">Observatory</a><a href="https://github.com/gvtroutman/Qwxrk-Lab">GitHub ↗</a></div></footer>
{script}</body></html>
'''


def findings_page(rows):
    counts = {k: sum(r["kind"] == k for r in rows) for k in CLASSES}
    tiles = "".join(
        f'<button type="button" data-kind="{k}" aria-pressed="false"{"" if counts[k] else " disabled"}>'
        f'<b>{counts[k]}</b><span>{name}</span></button>' for k, (name, _) in CLASSES.items())
    cards = []
    for r in rows:
        link = (f'<a href="/take-part#{r["check"]}">Check this yourself →</a>' if "check" in r
                else f'<a href="/#work/research/{r["study"]}">Read the study →</a>')
        cards.append(
            f'<article data-kind="{r["kind"]}"><p class="labels"><span class="kind {r["kind"]}">'
            f'{CLASSES[r["kind"]][0]}</span> <span>{r["state"]}</span></p><h3>{escape(r["title"])}</h3>'
            f'<p>{escape(r["text"])}</p><p><b>What would change this:</b> {escape(r["change"])}</p>{link}</article>')
    ask = (ISSUES+"?title=Research%20question%3A%20&amp;body=What%20is%20the%20question%3F%0A%0A"
           "What%20result%20would%20change%20your%20mind%3F%0A%0AWhat%20data%20or%20equipment%20would%20it%20need%3F%0A")
    questions = "".join(f'<article><h3>{escape(q)}</h3><p><b>What it takes:</b> {escape(need)}</p>'
                        f'<p><b>What would settle it:</b> {escape(settle)}</p></article>' for q, need, settle in QUESTIONS)
    road = "".join(f'<li><p class="when">{when}</p><h3>{escape(what)}</h3><p>{escape(why)}</p></li>'
                   for when, what, why in ROADMAP)
    meanings = json.dumps({k: v[1] for k, v in CLASSES.items()})
    return f'''<h1>What we know so far</h1>
<p class="lead">{len(rows)} findings, sorted by the kind of evidence behind them. Results that failed stay on the list.</p>
<div class="counts" role="group" aria-label="Filter by evidence">{tiles}</div>
<p id="meaning" role="status">Choose a kind of evidence to see what it can and can't show. The two zeros are the gaps we most want to close.</p>
<div class="ledger">{"".join(cards)}</div>
<section id="questions"><h2>Questions we can't answer yet</h2><div class="ledger">{questions}</div>
<p>Have a better question? <a href="{ask}">Suggest one on GitHub ↗</a> You'll need a free account, and your post will be public.</p></section>
<section id="roadmap"><h2>What happens next</h2><ol class="road">{road}</ol></section>
<section id="credit"><h2>Contributors</h2><p>No outside contributors yet. When someone checks a finding, reviews a study or sends code, we'll ask how they want to be credited before listing them. Staying anonymous is fine.</p></section>
<section id="desktop"><h2>The desktop lab</h2><p>Run studies on your own data, on Windows, Mac or Linux. It's free and needs no account. Your study files stay on your computer unless you share them.</p>
<ol class="road"><li><p>Install <a href="https://www.python.org/downloads/">Python 3.12 ↗</a> (64-bit) if you don't have it.</p></li><li><p>Download the lab and extract the ZIP into a new folder.</p></li><li><p>On Windows, double-click <b>Start.cmd</b>. On Mac or Linux, open a terminal in the folder and run <b>python3.12 launch.py</b>. The first start takes a few minutes.</p></li></ol>
<div class="actions"><a class="btn" href="{DOWNLOAD}">Download the public beta ↗</a><a href="/take-part">Or check a finding in your browser →</a></div>
<p class="fine">It's a beta, so keep backups and check important results another way. No independent security review has been done yet.</p></section>
<script>
const meanings={meanings}
const meaning=document.getElementById('meaning'),original=meaning.textContent
const filters=[...document.querySelectorAll('.counts button')]
for(const b of filters)b.onclick=()=>{{
 const on=b.getAttribute('aria-pressed')!=='true'
 for(const x of filters)x.setAttribute('aria-pressed',String(x===b&&on))
 for(const a of document.querySelectorAll('article[data-kind]'))a.hidden=on&&a.dataset.kind!==b.dataset.kind
 meaning.textContent=on?b.lastChild.textContent+'. '+meanings[b.dataset.kind]:original
}}
</script>'''


CHECK = '''<h1>Check one of our findings</h1>
<p class="lead">Pick a result, work out one number and decide whether we got it right. It takes about 10 minutes, with nothing to install.</p>
<ol id="steps" aria-label="Progress"></ol>
<div class="desk"><section id="stage" aria-label="Current step"></section>
<aside aria-labelledby="soFar"><h2 id="soFar">Your check so far</h2><dl id="summary"></dl><p class="fine">Kept in this tab only. Nothing is sent unless you choose to share it.</p></aside></div>
<noscript><p>This activity needs JavaScript. You can still <a href="/findings">read the findings</a>.</p></noscript>'''


def build(out, experiments):
    public, data = studies()
    (out/"findings.html").write_text(page(
        experiments, "/findings", "Findings",
        "What Qwxrk Lab has found so far, the evidence behind it and what is still unknown.",
        findings_page(findings(data))), encoding="utf8")
    payload = json.dumps(public, ensure_ascii=False).replace("</", "<\\/")
    script = (f"<script>const checks={payload};const issues={json.dumps(ISSUES)}</script>\n"
              '<script src="/take-part.js"></script>\n')
    (out/"take-part.html").write_text(page(
        experiments, "/take-part", "Take part",
        "Check a real research finding in your browser in about 10 minutes.", CHECK, script), encoding="utf8")
    for name in ("take-part.js", "community.css"):
        (out/name).write_bytes((BASE/name).read_bytes())
