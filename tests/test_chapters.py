import re
from urllib.parse import urlparse, parse_qs
FORCE = "Object.defineProperty(navigator,'hardwareConcurrency',{get:()=>8});"
def fake(iso):
    return FORCE + f"(()=>{{const R=Date,T=R.parse('{iso}');window.Date=class extends R{{constructor(...a){{if(a.length)super(...a);else super(T)}}static now(){{return T}}}}}})();"

def abre(make_page, site_url, w=390, h=844, now=None, **kw):
    pg = make_page(w, h, **kw); pg.add_init_script(fake(now) if now else FORCE); pg.goto(site_url)
    pg.wait_for_function("window.BN && BN.Abertura"); pg.click("#pular")
    pg.wait_for_function("document.body.hasAttribute('data-aberto')"); pg.wait_for_timeout(400); return pg

def test_hud_data_exact(make_page, site_url):
    pg = abre(make_page, site_url)
    got = pg.evaluate("[...document.querySelectorAll('#cap3 .hud-i')].map(e=>[e.querySelector('dt').textContent.trim(),e.querySelector('dd').textContent.trim(),!!e.querySelector('svg[aria-hidden=true]')])")
    assert got == [["Identificação","MISSÃO BN-01",True],["Tripulante","Benjamin Noah",True],["Objetivo","Celebrar seu primeiro aninho.",True],
        ["Data da decolagem","22 de janeiro de 2027, sexta-feira",True],["Horário","18h",True],["Base espacial","Alcântara's Festas & Eventos",True],
        ["Coordenadas da base","Av. João Liberato, 610 — Caranã, Boa Vista — RR, CEP 69311-107",True]], got
    assert "20h" not in pg.inner_text("#cap3") and "22h" not in pg.inner_text("#page")

def test_countdown_ui_states(make_page, site_url):
    pg = abre(make_page, site_url, now="2027-01-10T12:00:00-04:00")
    t = pg.inner_text("#count"); assert re.search(r"12\s*dias", t, re.I) and all(k in t.lower() for k in ("horas","min","seg")), t
    assert pg.evaluate("getComputedStyle(document.querySelector('#count .cd b')).fontFamily").startswith("Orbitron")
    pg = abre(make_page, site_url, now="2027-01-22T12:00:00-04:00"); assert "Hoje é o dia" in pg.inner_text("#count")
    pg = abre(make_page, site_url, now="2027-01-23T12:00:00-04:00"); assert "A decolagem já passou" in pg.inner_text("#count")

def test_countdown_ticks_smoothly(make_page, site_url):
    pg = make_page(390, 844)
    pg.add_init_script(FORCE + "(()=>{const R=Date,T=R.parse('2027-01-10T12:00:00-04:00'),S=R.now();window.Date=class extends R{constructor(...a){if(a.length)super(...a);else super(T+R.now()-S)}static now(){return T+R.now()-S}}})();")
    pg.goto(site_url); pg.wait_for_function("window.BN && BN.Abertura"); pg.click("#pular"); pg.wait_for_function("document.body.hasAttribute('data-aberto')")
    pg.evaluate("window.__n=document.querySelector('#count .cd-s'); window.__v=window.__n.querySelector('b').textContent"); pg.wait_for_timeout(2300)
    r = pg.evaluate("({same:window.__n===document.querySelector('#count .cd-s'),v:document.querySelector('#count .cd-s b').textContent!==window.__v,tick:document.querySelector('#count .cd-s b').classList.contains('tick')})")
    assert r == {"same": True, "v": True, "tick": True}, r  # número muda no mesmo nó, com animação, sem reconstruir

def test_rsvp_button_href_and_note(make_page, site_url):
    pg = abre(make_page, site_url, now="2027-01-05T10:00:00-04:00")
    assert not pg.locator("#prazo").is_visible() and pg.locator(".prazo-txt").is_visible()
    pg = abre(make_page, site_url, now="2027-01-13T10:00:00-04:00")
    assert pg.locator("#prazo").is_visible() and pg.locator("#prazo").inner_text().strip() == "O prazo regular de confirmação foi encerrado em 12/01/2027."
    b = pg.locator("#wa"); assert b.is_visible() and b.is_enabled()
    u = urlparse(b.get_attribute("href")); q = parse_qs(u.query)["text"][0]
    assert u.netloc == "wa.me" and u.path == "/5592991528911" and q == "Olá! Confirmo minha presença na missão especial de 1 aninho do Benjamin Noah! 🚀\nNome: \nQuantas pessoas: "
    fs = lambda s: pg.evaluate("s=>parseFloat(getComputedStyle(document.querySelector(s)).fontSize)", s)
    assert fs("#prazo") < fs("#wa")
    c = pg.evaluate("getComputedStyle(document.getElementById('prazo')).opacity"); assert float(c) >= .7

def test_wa_click_not_sent(make_page, site_url):
    pg = make_page(390, 844); pg.add_init_script(FORCE); seen = []
    pg.context.route("**/wa.me/**", lambda r: (seen.append(r.request.url), r.fulfill(status=200, body="stub", content_type="text/html")))
    pg.goto(site_url); pg.wait_for_function("window.BN && BN.Abertura"); pg.click("#pular"); pg.wait_for_function("document.body.hasAttribute('data-aberto')")
    assert seen == []  # a página nunca chama wa.me sozinha
    with pg.context.expect_page() as np: pg.locator("#wa").scroll_into_view_if_needed(); pg.locator("#wa").click()
    np.value.wait_for_load_state(); assert len(seen) == 1 and "wa.me/5592991528911" in seen[0]  # interceptado: nenhuma mensagem real

def test_maps_official_link(make_page, site_url):
    pg = abre(make_page, site_url)
    a = pg.locator("#map"); assert a.get_attribute("href") == "https://maps.app.goo.gl/3s75SvYQvBAu6dHVA?g_st=ac"
    assert a.get_attribute("target") == "_blank" and "noopener" in a.get_attribute("rel")
    assert pg.locator("#cap6").get_by_text("Av. João Liberato, 610 — Caranã, Boa Vista — RR, CEP 69311-107").is_visible()

def test_calendar_link(make_page, site_url):
    pg = abre(make_page, site_url); q = parse_qs(urlparse(pg.locator("#cal").get_attribute("href")).query)
    assert q["dates"] == ["20270122T180000/20270122T220000"] and q["ctz"] == ["America/Boa_Vista"] and q["action"] == ["TEMPLATE"]

def test_rocket_launches_on_scroll(make_page, site_url):
    pg = abre(make_page, site_url)
    assert "decola" not in (pg.get_attribute("#foguete", "class") or "")
    pg.evaluate("document.getElementById('cap7').scrollIntoView({block:'center'})"); pg.wait_for_timeout(1800)
    assert "decola" in pg.get_attribute("#foguete", "class")
    assert pg.evaluate("getComputedStyle(document.getElementById('foguete')).animationName") != "none"

def test_closing_copy(make_page, site_url):
    pg = abre(make_page, site_url); pg.evaluate("document.getElementById('cap7').scrollIntoView({block:'center'})"); pg.wait_for_timeout(1800)
    for t in ("Nosso universo ficará ainda mais especial com a sua presença!", "Nos encontramos nessa missão inesquecível!"):
        assert pg.locator("#cap7").get_by_text(t, exact=True).is_visible()
    assert "Com carinho," in pg.inner_text("#cap7") and "Família do Benjamin Noah." in pg.inner_text("#cap7")
    assert pg.locator("#cap7 .est").count() >= 5

def test_essential_info_visible_without_js(make_page, site_url):
    pg = make_page(390, 844, java_script_enabled=False); pg.goto(site_url)
    t = pg.inner_text("#page")
    for s in ("22 de janeiro de 2027, sexta-feira", "18h", "Alcântara's Festas & Eventos", "Av. João Liberato, 610", "Confirme sua presença até 12/01/2027.", "Confirmar meu embarque"):
        assert s.lower() in t.lower(), s
    assert pg.locator("#wa").is_visible() and pg.locator("#map").is_visible()

def test_chapters_no_overflow_all_viewports(make_page, site_url, viewports):
    for vp, (w, h) in viewports.items():
        pg = abre(make_page, site_url, w, h)
        assert pg.evaluate("document.documentElement.scrollWidth-innerWidth") <= 1, vp
        for i in range(2, 8):
            r = pg.evaluate("i=>{const e=document.getElementById('cap'+i);e.scrollIntoView();const b=e.getBoundingClientRect();return {w:b.width,sw:e.scrollWidth,cw:e.clientWidth}}", i)
            assert r["sw"] <= r["cw"] + 1, (vp, i, r)
