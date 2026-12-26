"""Build the handbook and local experiment library."""
from html import escape
from base64 import b64encode
import re

GUIDES = {
    "FIELDWORK.md": ("guides.html", "Experiment protocols"),
    "STUDIES.md": ("studies.html", "Research results"),
    "COMMUNITY.md": ("community.html", "Roadmap and governance"),
    "PARTICIPATE.md": ("participate.html", "Join a study"),
    "ROADMAP.md": ("roadmap.html", "Release roadmap"),
    "EVIDENCE.md": ("evidence.html", "Evidence and review"),
    "PROJECTS.md": ("projects.html", "Projects and plugins"),
    "EXTENDING.md": ("developers.html", "Developer kit"),
    "AGENT-GUIDE.md": ("agents.html", "AI agents and API"),
}
SAMPLES = {"examples/cubes.qwxrk", "examples/water.qwxrk", "examples/spread.py", "first_study.ipynb"}
SAMPLES.update("examples/"+name+".qwxrk" for name in ("catchment","sector","ribs"))
SAMPLES.update({".github/ISSUE_TEMPLATE/research-question.md", ".github/ISSUE_TEMPLATE/scientific-review.md"})
SAMPLES.update({"PARTICIPATE.md", "ROADMAP.md", "RELEASE.md", "discovery_protocol.json", "research/discovery/thermal.md",
                "research/discovery/water.md", "research/discovery/astronomy.md"})
SAMPLES.update("research/validation71/"+name+".md" for name in ("astronomy","thermal","water","PROTOCOL"))
SAMPLES.add("examples/holdout.qwxrk")


def inline(text):
    def link(match):
        label, url = match.groups()
        if url == "README.md":
            url = "install.html"
        elif url == "community.html":
            url = "questions.html"
        elif url == "PROJECTS.md#import-paired-measurements":
            url = "projects.html#import-paired-measurements"
        elif url in GUIDES:
            url = GUIDES[url][0]
        elif url not in SAMPLES and not url.startswith("https://"):
            raise ValueError(f"Unmapped guide link {url}")
        attr = " download" if url in SAMPLES else ""
        return f'<a href="{url}"{attr}>{label}</a>'
    text = re.sub(r"\[([^]]+)\]\(([^)]+)\)", link, escape(text))
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)


def guide(root, source):
    # Only the conventions used by the bundled guides, with literal code blocks.
    links = ['<div class="tag">Guides</div>', '<a href="library.html">Experiment library</a>']
    for name, (page, title) in GUIDES.items():
        current = ' aria-current="page"' if name == source else ""
        links.append(f'<a href="{page}"{current}>{title}</a>')
    links.append(f'<a href="{source}" download>Download Markdown ↓</a>')
    content = []
    topics = iter(("catchment","sector","ribs") if source=="STUDIES.md" else ("transit","rain","grid"))
    blocks = re.split(r"(?m)^~~~\w*\s*$", (root/source).read_text(encoding="utf-8-sig"))
    for i, block in enumerate(blocks):
        if i % 2:
            content.append("<pre><code>"+escape(block.strip())+"</code></pre>")
            continue
        for group in re.split(r"\n\s*\n", block.strip()):
            if not group:
                continue
            if group.startswith("# "):
                content.append('<h1 id="protocols">'+inline(group[2:])+'</h1>')
                if source == "STUDIES.md":
                    content.append('<div class="jumps"><a href="#catchment">Water ↓</a>'
                                   '<a href="#sector">Astronomy ↓</a><a href="#ribs">Thermal ↓</a>'
                                   '<a href="studies.zip" download>Evidence ZIP ↓</a></div>')
                if source == "FIELDWORK.md":
                    content.append('<div class="jumps"><a href="#transit">Astronomy ↓</a>'
                                   '<a href="#rain">Water collection ↓</a>'
                                   '<a href="#grid">Mathematics ↓</a></div>')
            elif group.startswith("## "):
                title = group[3:]
                if source in ("FIELDWORK.md","STUDIES.md") and " | " in title:
                    key = next(topics)
                    category, title = title.split(" | ")
                    content.append(f'<div class="tag topic" id="{key}">{escape(category)}</div>'
                                   f'<h2>{escape(title)}</h2>')
                    if source == "FIELDWORK.md":
                        content.append(f'<a href="index.html#{key}">Open experiment ↗</a>')
                else:
                    anchor = ' id="import-paired-measurements"' if title == "Import paired measurements" else ""
                    content.append("<h2"+anchor+">"+inline(title)+"</h2>")
            elif group.startswith("|"):
                content.append("<table>")
                for j, row in enumerate(group.splitlines()):
                    if j == 1:
                        continue
                    tag = "th" if j == 0 else "td"
                    content.append("<tr>"+"".join(f"<{tag}>{inline(cell.strip())}</{tag}>"
                                   for cell in row.strip("|").split("|"))+"</tr>")
                content.append("</table>")
            elif group.startswith("1. "):
                content.append("<ol>"+"".join("<li>"+inline(line.split(". ",1)[1])+"</li>"
                               for line in group.splitlines())+"</ol>")
            elif group.startswith("> "):
                content.append("<blockquote>"+inline(group[2:])+"</blockquote>")
            else:
                content.append("<p>"+inline(group)+"</p>")
    return '<div class="wrap handbook"><aside>'+"".join(links)+'</aside><article>'+"\n".join(content)+'</article></div>'


def pages(root, version, catalog):
    home = (root/"site/index.html").read_text(encoding="utf-8-sig")
    header = home.split("<main>")[0]
    footer = home[home.index("<footer>"):home.index("<dialog")]
    def layout(title, active, body):
        top = re.sub("<title>.*?</title>",f"<title>{title} · qwxrk lab</title>",header)
        top = top.replace(f'href="{active}"', f'aria-current="page" href="{active}"')
        return top+"<main>"+body+"</main>"+footer+"</body></html>"
    result = {"install.html": layout("Desktop lab", "install.html",
              (root/"site/install.html").read_text(encoding="utf-8-sig"))}
    groups = list(dict.fromkeys(item["group"] for item in catalog))
    body = ['<div class="wrap handbook" id="collection"><aside><div class="tag">Library</div>',
            '<a href="install.html#replay">How to replay</a><a href="developers.html">Developer kit</a>',
            '<a href="first_study.ipynb" download>Jupyter example ↓</a></aside><article>',
            '<h1>Experiment library</h1><p>Download a recorded project. Inspect its inputs in the Research desk, then replay it or create a revision.</p>',
            '<label>Find an experiment<input type="search" id="filterStudy" placeholder="Try rain, transit or grid"></label>',
            f'<p id="countStudies" role="status">{len(catalog)} experiments</p>']
    for group in groups:
        body.append(f'<section><h2>{escape(group)}</h2>')
        for item in catalog:
            if item["group"]==group:
                body.append(f'<a class="studyLink" href="{escape(item["path"])}" download>'
                            f'<span>{escape(item["question"])}</span><small>{escape(item["plugin"])} ↓</small></a>')
        body.append('</section>')
    body.append('</article></div><script src="library.js"></script>')
    result["library.html"] = layout("Experiment library", "guides.html", "".join(body))
    beta = (root/"site/beta.html").read_text(encoding="utf-8-sig")
    result["beta.html"] = layout("Beta testing", "beta.html", beta.replace("__VERSION__", version))
    pilot = (root/"site/pilot.html").read_text(encoding="utf-8-sig")
    result["pilot.html"] = layout("Usability pilot", "beta.html", pilot.replace("__VERSION__", version))
    for source, (page,title) in GUIDES.items():
        result[page] = layout(title, "guides.html", guide(root,source))
    result["forecast.html"] = layout("TESS forecast", "guides.html",
        (root/"site/forecast.html").read_text(encoding="utf8"))
    result["showcase.html"] = layout("Research showcase", "guides.html",
                                     (root/"site/showcase.html").read_text(encoding="utf8"))
    # Chromium may navigate to local files instead of honoring the download attribute.
    def offline(match):
        path = match[1]
        payload = b64encode((root/path).read_bytes()).decode("ascii")
        return f'href="{path}" data-local="{payload}" download="{(root/path).name}"'
    for page in ("library.html","developers.html","forecast.html"):
        result[page] = re.sub(r'href="(examples/[-a-z.]+|first_study.ipynb)" download',
                              offline,result[page]).replace("</body>",'<script src="local_download.js"></script></body>')
    result["showcase.html"] = re.sub(r'href="(examples/[-a-z.]+)" download',offline,result["showcase.html"])
    return result
