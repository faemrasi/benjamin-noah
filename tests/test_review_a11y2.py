FORCE = "Object.defineProperty(navigator,'hardwareConcurrency',{get:()=>8});"
def abre(make_page, site_url, w=390, h=844, **kw):
    pg = make_page(w, h, **kw); pg.add_init_script(FORCE); pg.goto(site_url); pg.wait_for_function("window.BN && BN.Abertura"); pg.click("#pular")
    pg.wait_for_function("document.body.hasAttribute('data-aberto')", timeout=9000); pg.wait_for_timeout(1500); return pg

def test_reduced_motion_full_experience(make_page, site_url):
    pg = abre(make_page, site_url, reduced_motion="reduce")
    assert pg.evaluate("document.getAnimations().filter(a=>a.effect&&a.effect.getTiming().iterations===Infinity&&a.playState==='running').length") == 0
    for i in (3, 5, 7):
        pg.evaluate("i=>document.getElementById('cap'+i).scrollIntoView()", i)
        assert float(pg.evaluate("i=>getComputedStyle(document.querySelector('#cap'+i+' .rv, #cap'+i+' h2')).opacity", i)) == 1
    assert float(pg.evaluate("getComputedStyle(document.querySelector('#cap7 .est')).opacity")) == 1

def test_zoom_not_blocked_and_text_scales(make_page, site_url):
    pg = abre(make_page, site_url)
    vp = pg.evaluate("document.querySelector('meta[name=viewport]').content"); assert "user-scalable=no" not in vp and "maximum-scale" not in vp
    pg.evaluate("document.documentElement.style.fontSize='200%'"); pg.wait_for_timeout(300)
    assert pg.evaluate("document.documentElement.scrollWidth-innerWidth") <= 1

def test_links_and_buttons_named(make_page, site_url):
    pg = abre(make_page, site_url)
    bad = pg.evaluate("""()=>[...document.querySelectorAll('a,button')].filter(e=>!((e.getAttribute('aria-label')||e.textContent||'').trim())).map(e=>e.outerHTML.slice(0,60))""")
    assert bad == []
    assert pg.evaluate("[...document.querySelectorAll('a[target=_blank]')].every(a=>/noopener/.test(a.rel))")

def test_touch_targets_44px(make_page, site_url):
    pg = abre(make_page, site_url)
    for sel in ("#wa", "#map", "#cal", "#som-mini"):
        pg.locator(sel).scroll_into_view_if_needed(); b = pg.locator(sel).bounding_box(); assert b["height"] >= 44 and b["width"] >= 44, (sel, b)

def test_no_text_clipped_in_cards(make_page, site_url, viewports):
    for vp, (w, h) in viewports.items():
        pg = abre(make_page, site_url, w, h)
        r = pg.evaluate("""()=>[...document.querySelectorAll('.hud-i,.cartao,.cd,.btn-missao,.btn-sec')].filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>e.className)""")
        assert r == [], (vp, r)
