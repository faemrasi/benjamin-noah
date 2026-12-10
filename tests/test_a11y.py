import re, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
FORCE = "Object.defineProperty(navigator,'hardwareConcurrency',{get:()=>8});"

def lum(h):
    h = h.lstrip("#"); r, g, b = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    f = lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
    return .2126 * f(r) + .7152 * f(g) + .0722 * f(b)
def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True); return (la + .05) / (lb + .05)

def test_contrast_aa_text_tokens():
    t = (ROOT / "css/tokens.css").read_text(encoding="utf8"); tok = dict(re.findall(r"--(c-[a-z-]+):\s*(#[0-9a-fA-F]{6})", t))
    tok["c-texto"] = tok["c-lunar"]                                   # --c-texto: var(--c-lunar)
    m = re.search(r"--c-texto-2:\s*rgba\((\d+),(\d+),(\d+),([.\d]+)\)", t)                # mistura com o fundo antes de medir
    if m:
        fg = [int(x) for x in m.groups()[:3]]; a = float(m.group(4)); bgc = [int(tok["c-fundo"][i:i + 2], 16) for i in (1, 3, 5)]
        tok["c-texto-2"] = "#%02x%02x%02x" % tuple(round(f * a + b * (1 - a)) for f, b in zip(fg, bgc))
    for fg in ("c-texto", "c-lunar", "c-ouro", "c-ouro-claro"):
        for bg in ("c-fundo", "c-superficie"):
            assert ratio(tok[fg], tok[bg]) >= 4.5, (fg, bg, ratio(tok[fg], tok[bg]))
    assert ratio("#1a1204", tok["c-ouro"]) >= 7          # texto escuro do botão dourado
    t2 = tok.get("c-texto-2"); assert t2 is None or ratio(t2, tok["c-fundo"]) >= 4.5

def test_all_images_have_alt_or_aria_hidden(make_page, site_url):
    pg = make_page(390, 844); pg.goto(site_url)
    bad = pg.evaluate("""()=>[...document.images].filter(i=>!(i.getAttribute('alt')||'').trim()&&i.closest('[aria-hidden=true]')===null).map(i=>i.outerHTML.slice(0,80))
      .concat([...document.querySelectorAll('svg')].filter(s=>s.getAttribute('role')==='img'&&!s.getAttribute('aria-label')).map(s=>'svg-sem-label'))
      .concat([...document.querySelectorAll('svg')].filter(s=>s.getAttribute('role')!=='img'&&s.closest('[aria-hidden=true]')===null&&s.getAttribute('aria-hidden')!=='true').map(s=>'svg-exposto:'+(s.id||s.getAttribute('class'))))""")
    assert bad == [], bad

def test_landmarks_and_heading_order(make_page, site_url):
    pg = make_page(390, 844); pg.goto(site_url)
    r = pg.evaluate("""()=>({main:document.querySelectorAll('main').length,h1:document.querySelectorAll('h1').length,lang:document.documentElement.lang,
      hs:[...document.querySelectorAll('h1,h2,h3,h4')].map(h=>+h.tagName[1]),title:document.title})""")
    assert r["main"] == 1 and r["h1"] == 1 and r["lang"] == "pt-BR" and r["title"]
    hs = r["hs"]; assert hs[0] == 1 and all(b - a <= 1 for a, b in zip(hs, hs[1:])), hs

def test_keyboard_flow_envelope_to_page(make_page, site_url):
    pg = make_page(390, 844); pg.add_init_script(FORCE); pg.goto(site_url); pg.wait_for_function("window.BN && BN.Abertura")
    seen = []
    for _ in range(3): pg.keyboard.press("Tab"); seen.append(pg.evaluate("document.activeElement.id"))
    assert "envelope" in seen and set(seen) <= {"pular", "envelope", "som"}, seen
    pg.focus("#envelope"); assert pg.evaluate("getComputedStyle(document.activeElement).outlineStyle") != "none"
    pg.keyboard.press("Enter"); pg.wait_for_function("document.body.hasAttribute('data-aberto')", timeout=9000); pg.wait_for_timeout(400)
    seen = set()
    for _ in range(8): pg.keyboard.press("Tab"); seen.add(pg.evaluate("document.activeElement.id"))
    assert {"wa", "map", "cal"} <= seen, seen

def test_touch_targets(make_page, site_url):
    pg = make_page(390, 844); pg.add_init_script(FORCE); pg.goto(site_url); pg.wait_for_function("window.BN && BN.Abertura")
    for s in ("#pular", "#som", "#envelope"): b = pg.locator(s).bounding_box(); assert b["width"] >= 44 and b["height"] >= 44, s
    pg.click("#pular"); pg.wait_for_function("document.body.hasAttribute('data-aberto')")
    for s in ("#wa", "#map", "#cal"): pg.locator(s).scroll_into_view_if_needed(); b = pg.locator(s).bounding_box(); assert b["width"] >= 44 and b["height"] >= 44, s

def test_zoom_allowed_and_text_200(make_page, site_url):
    pg = make_page(390, 844); pg.add_init_script(FORCE); pg.goto(site_url); pg.wait_for_function("window.BN && BN.Abertura"); pg.click("#pular")
    vp = pg.evaluate("document.querySelector('meta[name=viewport]').content"); assert "user-scalable=no" not in vp and "maximum-scale" not in vp
    pg.evaluate("document.documentElement.style.fontSize='200%'"); pg.wait_for_timeout(300)
    assert pg.evaluate("document.documentElement.scrollWidth-innerWidth") <= 1
