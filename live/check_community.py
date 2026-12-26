"""Walk through the participation and findings pages at desktop and phone widths."""
import json
import mimetypes
from pathlib import Path
import re
import sys
from urllib.parse import parse_qs, urlparse

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parent/"public"
HOST = "https://lab.qwxrk.com"
SHOTS = Path(sys.argv[sys.argv.index("--shots")+1]) if "--shots" in sys.argv else None


def serve(route):
    path = urlparse(route.request.url).path.strip("/") or "index.html"
    for file in (ROOT/path, ROOT/(path+".html")):
        if route.request.method == "GET" and file.parent == ROOT and file.is_file():
            kind = "application/javascript" if file.suffix == ".js" else mimetypes.guess_type(file.name)[0]
            return route.fulfill(path=file, content_type=kind)
    route.abort()


def fits(page):
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), (page.url, "page scrolls sideways")


def shot(page, name, width):
    if SHOTS:
        page.screenshot(path=SHOTS/f"{name}-{width}.png", full_page=True)


def following(page):
    page.click("#next")
    fits(page)


def check(page, study, width):
    page.goto(HOST+"/take-part#"+study["id"])
    page.reload()
    assert page.locator("#stage input:checked").input_value() == study["id"]
    following(page)
    assert page.is_disabled("#next")
    page.locator("#stage .choices label").nth(1).click()
    following(page)
    # The answer must stay hidden until the visitor calculates it or asks for it.
    answer = study["table"][study["hidden"]][3]
    assert page.inner_text(".yours td:last-child") == "Your turn" and page.is_disabled("#next")
    page.fill("#answer", "about ten")
    assert "Enter a number" in page.inner_text("#said")
    if study["unit"]:
        page.fill("#answer", f"{study['answer']/100:.5f}")
        assert "Multiply by 100" in page.inner_text("#said")
    page.fill("#answer", "999")
    page.locator("#answer").press("Tab")
    assert page.is_visible("#show") and page.is_disabled("#next")
    if study["id"] == "water":
        page.click("#show")
        assert answer in page.inner_text("#said")
    else:
        page.fill("#answer", f"{study['answer']:.1f}" if study["unit"] else str(study["answer"]))
        assert "matches" in page.inner_text("#said")
    assert page.inner_text(".yours td:last-child") == answer
    shot(page, "calculate-"+study["id"], width)
    following(page)
    assert not page.inner_text(".reveal")
    wrong = "fail" if study["verdict"] == "pass" else "pass"
    page.check(f"#stage input[value={wrong}]")
    assert "differently" in page.inner_text(".reveal")
    page.check(f"#stage input[value={study['verdict']}]")
    assert "same decision" in page.inner_text(".reveal")
    page.fill("#note", "Check <b>raw</b> & units")
    shot(page, "decide-"+study["id"], width)
    page.reload()
    assert page.input_value("#note") == "Check <b>raw</b> & units"
    following(page)
    text = page.inner_text("#report")
    assert study["title"] in text and "<b>raw</b> & units" in text and "recalculated" in text
    assert ("Used the shown answer" in text) == (study["id"] == "water")
    link = urlparse(page.get_attribute("#post", "href"))
    assert link.netloc == "github.com" and parse_qs(link.query)["body"][0] == text
    with page.expect_download() as saved:
        page.click("#download")
    assert saved.value.path().read_text(encoding="utf8").strip() == text.strip()
    page.click("#copy")
    page.wait_for_selector("#copy:has-text('Copied')")
    assert page.evaluate("window.copied") == text
    shot(page, "share-"+study["id"], width)
    if study["id"] != "water":
        # Undoing the calculation must close the later steps until it is done again.
        page.click("#steps li:nth-child(3) button")
        good = page.input_value("#answer")
        page.fill("#answer", "999")
        assert page.locator("#steps li button").count() == 2 and page.is_disabled("#next")
        page.fill("#answer", good)
        following(page)
        following(page)
        assert page.inner_text("#report") == text
    page.click("#steps li:nth-child(2) button")
    assert page.locator("#stage fieldset input").first.is_disabled()


def main():
    source = (ROOT/"take-part.html").read_text(encoding="utf8")
    studies = json.loads(re.search(r"const checks=(\[.*\]);const issues", source).group(1))
    with sync_playwright() as pw, pw.chromium.launch() as browser:
        for width in (1320, 768, 375, 320):
            page = browser.new_page(viewport=dict(width=width, height=860))
            page.set_default_timeout(6000)
            page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{window.copied=t}}})")
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.route("**/*", serve)
            page.goto(HOST+"/take-part")
            fits(page)
            shot(page, "choose", width)
            for study in studies:
                check(page, study, width)
            page.click("#steps li:nth-child(5) button")
            page.click("#again")
            assert page.locator("#stage input:checked").input_value() == studies[0]["id"]
            page.goto(HOST+"/findings")
            fits(page)
            shot(page, "findings", width)
            cards = page.locator("article[data-kind]:visible")
            total = cards.count()
            for button in page.locator(".counts button:enabled").all():
                button.click()
                assert cards.count() == int(button.locator("b").inner_text())
                button.click()
            assert cards.count() == total and page.locator(".counts button:disabled").count() == 2
            page.click("article a[href='/take-part#astronomy']")
            page.wait_for_selector("#stage input[value=astronomy]:checked")
            page.goto(HOST+"/experiments")
            fits(page)
            page.click("nav a[href='/findings']")
            page.wait_for_selector("nav [aria-current=page]:has-text('Findings')")
            page.goto(HOST+"/")
            page.wait_for_selector("#takePart button")
            fits(page)
            if SHOTS:
                page.locator("#takePart").scroll_into_view_if_needed()
                page.screenshot(path=SHOTS/f"home-{width}.png")
            page.click("#takePart button:first-child")
            page.wait_for_selector("#stage h2")
            assert not errors, errors
            page.close()
            print("Participation and findings passed", width, flush=True)


if __name__ == "__main__":
    main()
