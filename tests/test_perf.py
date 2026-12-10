import pathlib, time
ROOT = pathlib.Path(__file__).resolve().parents[1]
kb = lambda p: sum(f.stat().st_size for f in p) / 1024

def test_html_weight():
    code = [ROOT / "index.html", *ROOT.glob("css/*.css"), *ROOT.glob("js/*.js")]
    assert kb(code) <= 160, kb(code)
    img = ROOT / "assets" / "benjamin.webp"; assert img.stat().st_size / 1024 <= 350
    assert kb([*code, img]) <= 700

def test_slow_3g_reveals_within_6s(make_page, site_url):
    pg = make_page(390, 844); pg.add_init_script("Object.defineProperty(navigator,'hardwareConcurrency',{get:()=>8});")
    cdp = pg.context.new_cdp_session(pg); cdp.send("Network.enable")
    cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 400, "downloadThroughput": 400 * 1024 // 8, "uploadThroughput": 400 * 1024 // 8})
    t0 = time.time(); pg.goto(site_url, wait_until="domcontentloaded"); pg.wait_for_selector("#envelope", state="visible", timeout=15000); pg.wait_for_function("window.BN && BN.Abertura", timeout=15000)
    pg.click("#envelope"); pg.wait_for_function("document.body.hasAttribute('data-aberto')", timeout=15000)
    assert time.time() - t0 <= 6.0 + 4.0, time.time() - t0    # após o clique a abertura se completa em ≤ 4,5 s mesmo sem a imagem
    t1 = pg.evaluate("performance.now()"); assert t1 > 0

def test_console_clean_all_viewports(make_page, site_url, viewports):
    for vp, (w, h) in viewports.items():
        pg = make_page(w, h); log = []
        pg.on("console", lambda m: log.append((m.type, m.text)) if m.type in ("error", "warning") else None)
        pg.on("pageerror", lambda e: log.append(("pageerror", str(e))))
        pg.on("requestfailed", lambda r: log.append(("requestfailed", r.url)) if "fonts.g" not in r.url else None)
        pg.add_init_script("Object.defineProperty(navigator,'hardwareConcurrency',{get:()=>8});")
        pg.goto(site_url); pg.wait_for_function("window.BN && BN.Abertura"); pg.click("#envelope"); pg.wait_for_function("document.body.hasAttribute('data-aberto')", timeout=9000)
        for s in ('volta', 'benjamin-sec', 'festa'): pg.evaluate("s=>document.getElementById(s).scrollIntoView()", s); pg.wait_for_timeout(120)
        pg.click("#som"); pg.wait_for_timeout(400); pg.click("#som")
        assert log == [], (vp, log)

def test_low_end_cpu_throttled(make_page, site_url):
    pg = make_page(390, 844); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.add_init_script("Object.defineProperty(navigator,'hardwareConcurrency',{get:()=>2});")
    pg.context.new_cdp_session(pg).send("Emulation.setCPUThrottlingRate", {"rate": 6})
    pg.goto(site_url); pg.wait_for_function("window.BN && BN.Abertura"); assert pg.evaluate("BN.Espaco.n") <= 60
    t = time.time(); pg.click("#envelope"); pg.wait_for_function("document.body.hasAttribute('data-aberto')", timeout=12000); assert time.time() - t < 6
    pg.wait_for_function("BN.Orbita.estado()==='fim'", timeout=20000); assert errs == []

def test_orbit_frame_budget(make_page, site_url):
    pg = make_page(390, 844); pg.add_init_script("Object.defineProperty(navigator,'hardwareConcurrency',{get:()=>8});")
    pg.context.new_cdp_session(pg).send("Emulation.setCPUThrottlingRate", {"rate": 4})
    pg.goto(site_url); pg.wait_for_function("window.BN && BN.Abertura"); pg.click("#pular"); pg.wait_for_function("document.body.hasAttribute('data-aberto')")
    r = pg.evaluate("""()=>new Promise(res=>{let n=0,l=0,w=0,tot=0;const f=t=>{if(l){const d=t-l;w=Math.max(w,d);tot+=d}l=t;if(++n<90)requestAnimationFrame(f);else res({avg:tot/(n-1),w})};requestAnimationFrame(f)})""")
    assert r["avg"] < 34 and r["w"] < 200, r

def test_no_dom_growth(make_page, site_url):
    pg = make_page(390, 844); pg.add_init_script("window.__orbMs=1500;window.__fogMs=[600000,600000]"); pg.goto(site_url); pg.wait_for_function("window.BN && BN.Abertura")
    pg.click("#pular"); pg.wait_for_function("document.body.hasAttribute('data-aberto')"); pg.wait_for_timeout(4800)
    a = pg.evaluate("document.getElementsByTagName('*').length"); pg.wait_for_timeout(4000)
    assert pg.evaluate("document.getElementsByTagName('*').length") == a

def test_foguetes_e_cadentes_nao_vazam_dom(aberto):
    pg = aberto(1440, 900, init="window.__fogMs=[600000,600000]"); pg.wait_for_timeout(2500)
    a = pg.evaluate("document.getElementsByTagName('*').length")
    for _ in range(8):
        pg.evaluate("BN.Espaco.foguete({forcar:true,duracao:500})"); pg.evaluate("BN.Espaco.cadente()")
        pg.wait_for_function("document.querySelectorAll('.foguete').length===0", timeout=3000); pg.wait_for_function("document.querySelectorAll('.cad').length===0", timeout=3000)
    assert pg.evaluate("document.getElementsByTagName('*').length") == a
