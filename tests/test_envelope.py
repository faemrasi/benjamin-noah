import time
from conftest import FORCE8
def carrega(make_page, site_url, w=390, h=844, init="", **kw):
    pg = make_page(w, h, **kw); pg.errs = []; pg.on("pageerror", lambda e: pg.errs.append(str(e)))
    pg.add_init_script(FORCE8 + init); pg.goto(site_url); pg.wait_for_function("window.BN && BN.Abertura"); return pg
aberto = lambda pg, t=9000: pg.wait_for_function("document.body.hasAttribute('data-aberto')", timeout=t)

def test_envelope_is_the_opening(make_page, site_url):
    pg = carrega(make_page, site_url)
    assert pg.locator("#envelope").is_visible() and pg.locator("#intro").get_by_text("Toque para abrir seu convite").is_visible()
    assert pg.locator("#envelope .selo").inner_text().strip() == "BN"
    assert pg.evaluate("getComputedStyle(document.getElementById('page')).visibility") == "hidden"
    h = pg.content()
    for gone in ("hatch", "escotilha", "MISSÃO BN-01", "INICIAR MISSÃO", "TRANSMISSÃO"): assert gone not in h, gone
    assert pg.evaluate("document.getElementById('envelope').tagName") == "BUTTON"

def test_envelope_has_paper_texture_and_gold(make_page, site_url):
    pg = carrega(make_page, site_url)
    r = pg.evaluate("""()=>{const c=getComputedStyle(document.querySelector('#envelope .papel'));return {bg:c.backgroundImage,
      bc:getComputedStyle(document.querySelector('#envelope .filete')).borderTopColor}}""")
    assert "feTurbulence" in r["bg"] or "data:image/svg" in r["bg"], r
    assert r["bc"].startswith("rgba(255, 200, 61") or r["bc"].startswith("rgb(255, 200, 61") or "255, 224, 138" in r["bc"], r

def test_open_takes_about_two_seconds(make_page, site_url):
    pg = carrega(make_page, site_url); t = time.time(); pg.click("#envelope"); aberto(pg)
    d = time.time() - t; assert 1.2 <= d <= 2.8, d
    pg.wait_for_timeout(900); assert pg.locator("#intro").count() == 0 and pg.errs == []

def test_skip_and_escape_are_immediate(make_page, site_url):
    for how in ("pular", "esc", "durante"):
        pg = carrega(make_page, site_url); t = time.time()
        if how == "pular": pg.click("#pular")
        elif how == "esc": pg.keyboard.press("Escape")
        else: pg.click("#envelope"); pg.wait_for_timeout(300); pg.click("#pular", force=True)
        aberto(pg); assert time.time() - t < (1.0 if how != "durante" else 1.4), how
        pg.wait_for_timeout(700); assert pg.locator("#intro").count() == 0 and pg.errs == [], how

def test_only_transform_opacity_keyframes(make_page, site_url):
    pg = carrega(make_page, site_url)
    bad = pg.evaluate("""()=>{const b=[];for(const s of document.styleSheets){let r;try{r=s.cssRules}catch(e){continue}
      for(const k of r){if(k.type===CSSRule.KEYFRAMES_RULE){for(const f of k.cssRules)for(let i=0;i<f.style.length;i++){const p=f.style[i];if(!['transform','opacity'].includes(p))b.push(k.name+':'+p)}}}}return b}""")
    # únicas exceções, ambas de uma só execução: a revelação dourada da frase (desfoque + varredura de brilho)
    assert sorted({b.split(':')[0] for b in bad}) in ([], ['brilha', 'revela']), bad
    once = pg.evaluate("""()=>[...document.styleSheets].flatMap(s=>{try{return [...s.cssRules]}catch(e){return []}}).filter(r=>r.selectorText&&/#frase/.test(r.selectorText)&&r.style.animation).map(r=>r.style.animation)""")
    assert all('infinite' not in a for a in once), once

def test_page_appears_if_js_fails(make_page, site_url):
    pg = make_page(390, 844); pg.add_init_script("window.__safeMs=300"); pg.route("**/js/*.js", lambda r: r.abort()); pg.goto(site_url)
    pg.wait_for_timeout(900)
    assert pg.evaluate("document.documentElement.classList.contains('safe')")
    assert pg.locator("#festa").get_by_text("Alcântara's Festas & Eventos").first.is_visible() and not pg.locator("#intro").is_visible()

def test_envelope_not_auto_skipped_while_waiting(make_page, site_url):
    pg = carrega(make_page, site_url, init="window.__safeMs=400"); pg.wait_for_timeout(1200)
    assert pg.locator("#envelope").is_visible() and not pg.evaluate("document.documentElement.classList.contains('safe')")

def test_slow_image_does_not_block(make_page, site_url):
    pg = make_page(390, 844); pg.add_init_script(FORCE8); pg.route("**/benjamin.webp", lambda r: None)
    pg.goto(site_url, wait_until="domcontentloaded"); pg.wait_for_function("window.BN && BN.Abertura")
    t = time.time(); pg.click("#envelope"); aberto(pg); assert time.time() - t < 4.6

def test_focus_moves_into_page(make_page, site_url):
    pg = carrega(make_page, site_url); pg.focus("#envelope"); pg.keyboard.press("Enter"); aberto(pg); pg.wait_for_timeout(900)
    assert pg.evaluate("!!document.activeElement.closest('#page')")
    assert pg.evaluate("document.getElementById('page').getAttribute('aria-hidden')") is None

def test_fits_small_and_landscape(make_page, site_url):
    for w, h in ((320, 568), (360, 640), (844, 390), (667, 375), (1920, 1080)):
        pg = carrega(make_page, site_url, w, h)
        for sel in ("#envelope", "#pular", "#som"):
            b = pg.locator(sel).bounding_box(); assert b and b["x"] >= -1 and b["y"] >= -1 and b["x"] + b["width"] <= w + 1 and b["y"] + b["height"] <= h + 1, ((w, h), sel, b)
        t = pg.get_by_text("Toque para abrir seu convite").bounding_box(); assert t["y"] + t["height"] <= h + 1, ((w, h), t)

def test_reduced_motion_opens_quickly(make_page, site_url):
    pg = carrega(make_page, site_url, reduced_motion="reduce"); t = time.time(); pg.click("#envelope"); aberto(pg); assert time.time() - t < 1.0
