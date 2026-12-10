import pytest
def goto(make_page, site_url, w=390, h=844, **kw):
    pg = make_page(w, h, **kw); pg.goto(site_url); pg.wait_for_selector("#hatch .anel.a1", state="attached"); pg.wait_for_timeout(300); return pg

def test_hatch_texts_and_controls_visible(make_page, site_url):
    pg = goto(make_page, site_url)
    for t in ("TRANSMISSÃO ESPECIAL", "MISSÃO BN-01", "Você foi convocado para uma missão muito especial.", "INICIAR MISSÃO", "Pular", "Som desligado"):
        assert pg.get_by_text(t, exact=False).first.is_visible(), t
    assert pg.get_attribute("#som", "aria-pressed") == "false"
    assert pg.get_attribute("#page", "aria-hidden") == "true"

def test_hatch_has_depth_layers(make_page, site_url):
    pg = goto(make_page, site_url)
    r = pg.evaluate("""()=>({anelConic:[...document.querySelectorAll('.anel')].filter(e=>getComputedStyle(e).backgroundImage.includes('conic-gradient')).length,
      leds:document.querySelectorAll('.led').length, lam:document.querySelectorAll('.lamina').length, parafusos:document.querySelectorAll('.parafuso').length,
      multi:[...document.querySelectorAll('#hatch *')].filter(e=>(getComputedStyle(e).boxShadow.match(/rgba?\\(/g)||[]).length>=3).length,
      gold:getComputedStyle(document.querySelector('.a3')).boxShadow.includes('184, 128, 26')})""")
    assert r["anelConic"] >= 3 and r["leds"] == 8 and r["lam"] == 6 and r["parafusos"] >= 8 and r["multi"] >= 3 and r["gold"]

def test_touch_targets_48px(make_page, site_url):
    pg = goto(make_page, site_url)
    for sel in ("#btn-iniciar", "#pular", "#som"):
        b = pg.locator(sel).bounding_box(); assert b["width"] >= 48 and b["height"] >= 48, (sel, b)

@pytest.mark.parametrize("vp", ["360x800", "390x844", "430x932", "768x1024", "1440x900", "1920x1080"])
def test_hatch_fits_viewports(make_page, site_url, viewports, vp):
    w, h = viewports[vp]; pg = goto(make_page, site_url, w, h)
    hb, bb, sb = (pg.locator(s).bounding_box() for s in ("#hatch", "#btn-iniciar", "#som"))
    assert hb["y"] >= 0 and bb["y"] + bb["height"] <= h and hb["x"] >= 0 and hb["x"] + hb["width"] <= w
    assert sb["y"] + sb["height"] <= h
    assert not (bb["y"] < hb["y"] + hb["height"] and bb["y"] + bb["height"] > hb["y"]), "botão sobrepõe a escotilha"
    assert pg.evaluate("document.documentElement.scrollWidth - innerWidth") <= 1

def test_focus_visible_on_buttons(make_page, site_url):
    pg = goto(make_page, site_url); pg.keyboard.press("Tab")
    ids = []
    for _ in range(4):
        ids.append(pg.evaluate("document.activeElement.id"))
        if pg.evaluate("document.activeElement.id") in ("btn-iniciar", "pular", "som"):
            assert pg.evaluate("parseFloat(getComputedStyle(document.activeElement).outlineWidth)") >= 2
        pg.keyboard.press("Tab")
    assert {"btn-iniciar", "pular", "som"} <= set(ids), ids

def test_page_not_visible_behind_intro(make_page, site_url):
    pg = goto(make_page, site_url)
    assert pg.evaluate("getComputedStyle(document.getElementById('page')).visibility") == "hidden"
