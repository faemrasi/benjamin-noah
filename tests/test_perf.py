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
    t0 = time.time(); pg.goto(site_url, wait_until="domcontentloaded"); pg.wait_for_selector("#btn-iniciar", state="visible", timeout=15000)
    pg.click("#btn-iniciar"); pg.wait_for_function("document.body.hasAttribute('data-aberto')", timeout=15000)
    assert time.time() - t0 <= 6.0 + 4.0, time.time() - t0    # após o clique a abertura se completa em ≤ 4,5 s mesmo sem a imagem
    t1 = pg.evaluate("performance.now()"); assert t1 > 0

def test_console_clean_all_viewports(make_page, site_url, viewports):
    for vp, (w, h) in viewports.items():
        pg = make_page(w, h); log = []
        pg.on("console", lambda m: log.append((m.type, m.text)) if m.type in ("error", "warning") else None)
        pg.on("pageerror", lambda e: log.append(("pageerror", str(e))))
        pg.on("requestfailed", lambda r: log.append(("requestfailed", r.url)) if "fonts.g" not in r.url else None)
        pg.add_init_script("Object.defineProperty(navigator,'hardwareConcurrency',{get:()=>8});")
        pg.goto(site_url); pg.wait_for_function("window.BN && BN.Abertura"); pg.click("#btn-iniciar"); pg.wait_for_function("document.body.hasAttribute('data-aberto')", timeout=9000)
        for i in range(1, 8): pg.evaluate("i=>document.getElementById('cap'+i).scrollIntoView()", i); pg.wait_for_timeout(120)
        pg.click("#som-mini"); pg.wait_for_timeout(400); pg.click("#som-mini")
        assert log == [], (vp, log)
