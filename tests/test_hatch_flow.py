import time, pytest
LOG = """(()=>{window.__log=[];const go=()=>{const i=document.getElementById('intro');if(!i)return;let prev=new Set();
 new MutationObserver(()=>{const now=[...i.classList];now.filter(c=>!prev.has(c)).forEach(c=>window.__log.push([c,performance.now()]));prev=new Set(now)}).observe(i,{attributes:true,attributeFilter:['class']})};
 document.addEventListener('DOMContentLoaded',go)})()"""
VISTO = "try{localStorage.setItem('bn.visto','1')}catch(e){}"

def open_page(make_page, site_url, init=None, url_suffix="", **kw):
    pg = make_page(390, 844, **kw); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.add_init_script(LOG)
    if init: pg.add_init_script(init)
    pg.goto(site_url + url_suffix); pg.wait_for_function("window.BN && BN.Abertura"); pg.errs = errs; return pg

def aberto(pg, timeout):
    pg.wait_for_function("document.body.hasAttribute('data-aberto')", timeout=timeout)

def test_full_sequence_about_5s(make_page, site_url):
    pg = open_page(make_page, site_url); t0 = time.time()
    pg.click("#btn-iniciar"); aberto(pg, 7000); dt = time.time() - t0
    assert 3.0 <= dt <= 5.2, dt
    order = [c for c, _ in pg.evaluate("window.__log") if c.startswith("s-")]
    assert order == ["s-leds", "s-trinco", "s-iris", "s-luz", "s-camera"], order
    pg.wait_for_function("(()=>{const n=document.getElementById('nome');const c=getComputedStyle(n);return c.opacity==='1'&&c.visibility==='visible'&&getComputedStyle(document.getElementById('page')).opacity==='1'})()", timeout=3500)
    assert time.time() - t0 <= 6.6
    assert pg.get_attribute("#page", "aria-hidden") is None

def test_skip_immediate_from_start_and_mid_sequence(make_page, site_url):
    pg = open_page(make_page, site_url); t0 = time.time(); pg.click("#pular"); aberto(pg, 2000); assert time.time() - t0 <= 0.9
    pg2 = open_page(make_page, site_url); pg2.click("#btn-iniciar"); pg2.wait_for_timeout(1200)
    t1 = time.time(); pg2.click("#pular", force=True); aberto(pg2, 2000); assert time.time() - t1 <= 0.9

def test_returning_visitor_short_and_replay_link(make_page, site_url):
    pg = open_page(make_page, site_url, VISTO); t0 = time.time(); aberto(pg, 3000)
    assert time.time() - t0 <= 2.0
    assert pg.is_visible("#rever") and pg.evaluate("getComputedStyle(document.getElementById('intro')).visibility") in ("hidden", "visible")
    pg.click("#rever"); pg.wait_for_selector("#btn-iniciar", state="visible"); pg.wait_for_timeout(1500)
    assert not pg.evaluate("document.body.hasAttribute('data-aberto')") and pg.evaluate("location.hash") == "#abertura"

def test_hash_abertura_forces_full_for_returning(make_page, site_url):
    pg = open_page(make_page, site_url, VISTO, url_suffix="#abertura"); pg.wait_for_timeout(2200)
    assert not pg.evaluate("document.body.hasAttribute('data-aberto')") and pg.is_visible("#btn-iniciar")

def test_first_visit_is_marked_seen(make_page, site_url):
    pg = open_page(make_page, site_url); pg.click("#pular"); aberto(pg, 2000)
    assert pg.evaluate("localStorage.getItem('bn.visto')") == "1"

def test_localstorage_blocked_still_opens(make_page, site_url):
    pg = open_page(make_page, site_url, "Object.defineProperty(window,'localStorage',{get(){throw new Error('x')}})")
    pg.click("#btn-iniciar"); aberto(pg, 7000)
    assert pg.evaluate("document.body.hasAttribute('data-aberto')") and not [e for e in pg.errs if "Failed to load resource" not in e], pg.errs
    assert pg.evaluate("!!document.getElementById('nome')")

def test_reduced_motion_direct_swap(make_page, site_url):
    pg = open_page(make_page, site_url, reduced_motion="reduce"); t0 = time.time(); pg.click("#btn-iniciar"); aberto(pg, 2500)
    assert time.time() - t0 <= 1.2

def test_waits_for_slow_image_but_not_forever(make_page, site_url):
    pg = make_page(390, 844); pg.route("**/benjamin.webp", lambda r: None)   # requisição pendurada
    pg.goto(site_url, wait_until="domcontentloaded"); pg.wait_for_function("window.BN && BN.Abertura"); t0 = time.time(); pg.click("#btn-iniciar"); aberto(pg, 7000)
    assert time.time() - t0 <= 5.0
    assert pg.is_visible("#nome")

def test_safety_net_when_scripts_fail(make_page, site_url):
    pg = make_page(390, 844); pg.add_init_script("window.__safeMs=300"); pg.route("**/js/*.js", lambda r: r.abort())
    pg.goto(site_url); pg.wait_for_selector("html.safe", state="attached"); pg.wait_for_timeout(300)
    assert pg.evaluate("getComputedStyle(document.getElementById('intro')).display") == "none"
    assert pg.evaluate("getComputedStyle(document.getElementById('page')).visibility") == "visible"
    assert pg.get_attribute("#page", "aria-hidden") is None
    pg.evaluate("window.scrollTo(0,600)"); assert pg.evaluate("window.scrollY") > 200
    assert pg.is_visible("#wa") or pg.locator("#wa").count() == 1

def test_no_console_errors_during_flow(make_page, site_url):
    pg = open_page(make_page, site_url); pg.click("#btn-iniciar"); aberto(pg, 7000); pg.wait_for_timeout(500)
    assert pg.errs == [], pg.errs
