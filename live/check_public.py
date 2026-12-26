from pathlib import Path
from playwright.sync_api import sync_playwright
import json, sys, mimetypes
from urllib.parse import urlparse
root=Path(__file__).parent/'public'
sys.path.insert(0,str(root.parents[1]))
import qwxrk
registry=qwxrk.builtins()
studies=json.loads((root/'studies.json').read_bytes())
with sync_playwright() as pw:
    with pw.chromium.launch() as browser:
        for width in (1320,375):
            page=browser.new_page(viewport=dict(width=width,height=860))
            page.set_default_timeout(6500)
            page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async text=>window.copied=text}})")
            errors=[]
            def intercept(route):
                url=urlparse(route.request.url)
                path=root/(url.path.strip('/') or 'index.html')
                if url.path=='/experiments':
                    path=root/'experiments.html'
                if route.request.method!='GET':
                    if url.path=='/cdn-cgi/rum' and 'Check the missing cycle' not in (route.request.post_data or ''):
                        return route.abort()
                    errors.append(url.path)
                    return route.abort()
                if '--live' not in sys.argv and path.parent==root and path.is_file():
                    return route.fulfill(path=path,content_type='application/javascript' if path.suffix=='.js' else mimetypes.guess_type(str(path))[0])
                route.continue_()
            page.route('**/*',intercept)
            page.on('pageerror',lambda error: errors.append(str(error)))
            page.on('response',lambda r:print(r.status,r.url) if r.status>=400 else None)
            page.goto('https://lab.qwxrk.com/',wait_until='domcontentloaded',timeout=25000)
            def check(view):
                print(width,view,errors,flush=True)
                page.wait_for_selector('body[data-space='+view+']')
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            check('home')
            for key in ('rain','grid','transit'):
                page.click('#run-'+key)
                page.wait_for_selector('dialog[open]')
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                if key=='grid':
                    page.click('.board button')
                else:
                    page.locator('#tune').focus()
                    page.keyboard.press('Home')
                page.click('#how')
                assert page.is_visible('#handoff')
                with page.expect_download() as result:
                    page.click('#save')
                project=qwxrk.decode(result.value.path().read_bytes())
                assert project['revision']==2 and project['plugin']==key+'@1'
                assert registry.process(project,True)['status']=='match'
                page.click('#method summary')
                page.click('#protocol')
                page.wait_for_selector('#copyStudy')
                assert page.url.endswith('#work/research/'+key)
                assert page.locator('#portableLab select').input_value()==key
                page.reload(wait_until='domcontentloaded',timeout=25000)
                page.wait_for_selector('#copyStudy')
                assert page.locator('#portableLab select').input_value()==key
                page.goto('https://lab.qwxrk.com/',wait_until='domcontentloaded',timeout=25000)
            print('All three edited projects replayed',width)
            page.click('#tryForecast')
            check('research')
            page.click('#copyStudy')
            assert page.evaluate('window.copied')=='https://lab.qwxrk.com/#work/research/forecast'
            page.click('#portableLab .forward')
            check('analyze')
            page.wait_for_selector('#phaseChartPublic svg')
            page.click('#portableLab .forward')
            check('notebook')
            page.fill('#portableLab textarea','Check the missing cycle')
            page.click('#portableLab .forward')
            page.reload(wait_until='domcontentloaded',timeout=25000)
            page.wait_for_selector('#portableLab textarea')
            assert page.input_value('#portableLab textarea')=='Check the missing cycle'
            page.get_by_text('Prepare download',exact=True).click()
            check('publish')
            with page.expect_download() as download:
                page.get_by_text('Download study notes').click()
            assert 'Check the missing cycle' in download.value.path().read_text(encoding='utf8')
            page.click('#workNew')
            check('explore')
            assert page.locator('#studyTiles button').count()==len(studies)
            page.click('#interactiveOnly')
            assert page.locator('#studyTiles button').count()==3
            page.click('#interactiveOnly')
            if width==1320:
                page.click('#studyTiles button')
                for key in page.locator('#portableLab select option').evaluate_all('items=>items.map(i=>i.value)'):
                    page.select_option('#portableLab select',key)
                    page.click('#copyStudy')
                    assert page.evaluate('window.copied')=='https://lab.qwxrk.com/#work/research/'+key
                    assert page.url.endswith('#work/research/'+key)
                    assert 'undefined' not in page.inner_text('#portableLab')
                    assert 'Check the missing cycle' not in page.inner_text('#portableLab')
                page.click('#workNew')
            page.fill('#searchStudies','TESS')
            page.click('#studyTiles button')
            check('research')
            page.keyboard.press('Control+k')
            page.fill('#queryWork','Home')
            page.keyboard.press('Enter')
            page.click('#firstLesson')
            page.click('#wSkip')
            page.wait_for_selector('main')
            print(page.inner_text('#online'), errors)
            assert not errors
            page.close()
