import re, pathlib, json
from urllib.parse import urlparse, parse_qs
ROOT = pathlib.Path(__file__).resolve().parents[1]
HTML = (ROOT / "index.html").read_text(encoding="utf8")

def load(make_page, site_url, **kw):
    pg = make_page(**kw); pg.goto(site_url); pg.wait_for_function("window.BN && BN.links && BN.Contagem && BN.Prazo"); return pg

def static_href(i):
    return re.search(r'id="%s"[^>]*href="([^"]+)"' % i, HTML).group(1).replace("&amp;", "&")

def test_evento_values_unchanged(make_page, site_url):
    e = load(make_page, site_url).evaluate("BN.EVENTO")
    assert e["inicio"] == "2027-01-22T18:00:00-04:00" and e["duracaoMin"] == 240
    assert e["whatsapp"] == "5592991528911" and e["local"] == "Alcântara's Festas & Eventos"
    assert e["endereco"] == "Av. João Liberato, 610 - Caranã, Boa Vista - RR, 69311-107"
    assert e["mapsUrl"] == "https://maps.app.goo.gl/3s75SvYQvBAu6dHVA?g_st=ac"
    assert e["prazoRsvp"] == "2027-01-12T23:59:59-04:00"
    assert "PENDENTE VALIDAÇÃO" in (ROOT / "js/config.js").read_text(encoding="utf8")

def test_wa_link_encodes_message_and_number(make_page, site_url):
    L = load(make_page, site_url).evaluate("BN.links.build(BN.EVENTO)")
    u = urlparse(L["wa"]); assert u.path == "/5592991528911"
    assert parse_qs(u.query)["text"][0] == "Olá! Confirmo minha presença na missão especial de 1 aninho do Benjamin Noah! 🚀\nNome: \nQuantas pessoas: "

def test_cal_link_boa_vista(make_page, site_url):
    q = parse_qs(urlparse(load(make_page, site_url).evaluate("BN.links.build(BN.EVENTO)")["cal"]).query)
    assert q["ctz"] == ["America/Boa_Vista"] and q["dates"] == ["20270122T180000/20270122T220000"]
    assert q["location"][0].startswith("Alcântara's Festas & Eventos") and "69311-107" in q["location"][0]
    assert "Benjamin Noah" in q["text"][0]

def test_static_hrefs_match_js_hrefs(make_page, site_url):
    L = load(make_page, site_url).evaluate("BN.links.build(BN.EVENTO)")
    assert L["maps"] == static_href("map")
    for k, i in (("wa", "wa"), ("cal", "cal")):
        a, b = urlparse(L[k]), urlparse(static_href(i))
        assert (a.netloc, a.path) == (b.netloc, b.path) and parse_qs(a.query) == parse_qs(b.query), k

def test_contagem_estados(make_page, site_url):
    pg = load(make_page, site_url)
    f = lambda iso: pg.evaluate("iso=>BN.Contagem.calc(new Date(iso),new Date(BN.EVENTO.inicio))", iso)
    r = f("2027-01-22T17:59:59-04:00"); assert (r["d"], r["h"], r["m"], r["s"], r["estado"]) == (0, 0, 0, 1, "hoje")
    r = f("2027-01-15T14:00:00-04:00"); assert (r["d"], r["h"], r["estado"]) == (7, 4, "antes")
    r = f("2027-01-21T23:59:59-04:00"); assert r["estado"] == "antes" and r["d"] == 0 and r["h"] == 18
    r = f("2027-01-22T18:00:00-04:00"); assert (r["d"], r["h"], r["m"], r["s"], r["estado"]) == (0, 0, 0, 0, "hoje")
    r = f("2027-01-22T23:59:59-04:00"); assert r["estado"] == "hoje" and min(r["d"], r["h"], r["m"], r["s"]) == 0
    r = f("2027-01-23T00:00:00-04:00"); assert r["estado"] == "passou" and (r["d"], r["h"], r["m"], r["s"]) == (0, 0, 0, 0)

def test_contagem_render_states(make_page, site_url):
    pg = load(make_page, site_url)
    out = pg.evaluate("""()=>{const el=document.createElement('div');const a=new Date(BN.EVENTO.inicio);
      const orig=Date;const mk=iso=>{const t=new orig(iso).getTime();globalThis.Date=class extends orig{constructor(...x){x.length?super(...x):super(t)}static now(){return t}};const r=BN.Contagem.render(el,a);globalThis.Date=orig;return [r.estado,el.textContent]};
      return [mk('2027-01-10T12:00:00-04:00'),mk('2027-01-22T18:00:00-04:00'),mk('2027-01-23T09:00:00-04:00')]}""")
    assert out[0][0] == "antes" and "dias" in out[0][1] and "seg" in out[0][1]
    assert out[1][0] == "hoje" and "Hoje é o dia" in out[1][1]
    assert out[2][0] == "passou" and "já passou" in out[2][1]

def test_prazo_limites(make_page, site_url):
    for tz in ("Asia/Tokyo", "America/Los_Angeles", "America/Boa_Vista"):
        pg = load(make_page, site_url, timezone_id=tz)
        f = lambda iso: pg.evaluate("iso=>BN.Prazo.encerrado(new Date(iso))", iso)
        assert f("2027-01-12T23:59:59-04:00") is False, tz
        assert f("2027-01-13T00:00:00-04:00") is True, tz
        assert f("2027-01-01T10:00:00-04:00") is False, tz

def test_store_works_when_localstorage_throws(make_page, site_url):
    pg = make_page()
    pg.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw new Error('bloqueado')}})")
    pg.goto(site_url); pg.wait_for_function("window.BN && BN.store")
    assert pg.evaluate("(()=>{BN.store.set('x','1');return BN.store.get('x','padrao')})()") == "padrao"
