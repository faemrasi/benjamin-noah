FORCE = "Object.defineProperty(navigator,'hardwareConcurrency',{get:()=>8});"
def novo(make_page, site_url, w=390, h=844, **kw):
    pg = make_page(w, h, **kw); pg.add_init_script(FORCE); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto(site_url); pg.wait_for_function("window.BN && BN.Abertura"); pg.errs = errs; return pg
aberta = lambda pg: pg.wait_for_function("document.body.hasAttribute('data-aberto')", timeout=9000)

def test_escape_skips_intro(make_page, site_url):
    pg = novo(make_page, site_url); pg.keyboard.press("Escape"); aberta(pg)

def test_focus_lands_in_page_after_open(make_page, site_url):
    pg = novo(make_page, site_url); pg.focus("#btn-iniciar"); pg.keyboard.press("Enter"); aberta(pg); pg.wait_for_timeout(1200)
    assert pg.evaluate("!!document.activeElement.closest('#page')"), pg.evaluate("document.activeElement.tagName")

def test_double_click_and_skip_race(make_page, site_url):
    pg = novo(make_page, site_url); pg.dblclick("#btn-iniciar"); pg.click("#pular", force=True); aberta(pg); pg.wait_for_timeout(1500)
    assert pg.errs == [] and pg.locator("#intro").count() == 0 and pg.evaluate("document.querySelectorAll('.cad').length") <= 1

def test_replay_runs_full_sequence(make_page, site_url):
    pg = novo(make_page, site_url); pg.click("#pular"); aberta(pg); pg.wait_for_timeout(600)
    pg.reload(); pg.wait_for_function("window.BN && BN.Abertura"); aberta(pg)      # visitante recorrente: abertura curta
    assert pg.locator("#rever").is_visible()
    pg.click("#rever"); pg.wait_for_function("window.BN && BN.Abertura")
    assert pg.evaluate("document.body.hasAttribute('data-aberto')") is False and pg.locator("#btn-iniciar").is_visible()   # sequência completa de novo

def test_small_and_landscape_viewports(make_page, site_url):
    for w, h in ((320, 568), (844, 390), (667, 375), (360, 640)):
        pg = novo(make_page, site_url, w, h)
        b = pg.locator("#btn-iniciar").bounding_box(); assert b and 0 <= b["y"] and b["y"] + b["height"] <= h + 1 and b["x"] >= 0 and b["x"] + b["width"] <= w + 1, ((w, h), b)
        h2 = pg.locator("#hatch").bounding_box(); assert h2["y"] >= -1 and h2["y"] + h2["height"] <= h + 1, ((w, h), h2)
        pg.click("#btn-iniciar"); aberta(pg); pg.wait_for_timeout(2000)
        assert pg.evaluate("document.documentElement.scrollWidth-innerWidth") <= 1, (w, h)
        nb = pg.locator("#nome").bounding_box(); assert nb["x"] >= -1 and nb["x"] + nb["width"] <= w + 1, ((w, h), nb)
        assert pg.errs == []

def test_rotation_keeps_orbit_working(make_page, site_url):
    pg = novo(make_page, site_url); pg.click("#pular"); aberta(pg)
    pg.set_viewport_size({"width": 844, "height": 390}); pg.wait_for_timeout(400)
    pg.evaluate("()=>{const s=document.getElementById('cap2');scrollTo({top:s.getBoundingClientRect().top+scrollY+.5*(s.offsetHeight-innerHeight),behavior:'instant'})}"); pg.wait_for_timeout(400)
    import re; assert 170 <= int(re.search(r"DIA (\d+)", pg.inner_text("#dia")).group(1)) <= 195 and pg.errs == []
