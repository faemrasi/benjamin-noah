"""Rodada 5 — gate final: verificações mecânicas (dados/links vs base, recursos, console, rolagem, sem JS).
Uso: python3 r5_checks.py <porta>   (http.server servindo /home/claude)"""
import sys, json, re, pathlib, html.parser, urllib.request
from playwright.sync_api import sync_playwright

PORT = sys.argv[1]
OUT = pathlib.Path(__file__).parent
HEAD_URL = f"http://127.0.0.1:{PORT}/benjamin-noah/"
BASE_URL = f"http://127.0.0.1:{PORT}/wt/base/benjamin-noah/"
ROOT = pathlib.Path("/home/claude/benjamin-noah")
res = {}

def stub(ctx):
    ctx.route("**/fonts.googleapis.com/**", lambda r: r.fulfill(status=200, content_type="text/css", body=""))
    ctx.route("**/fonts.gstatic.com/**", lambda r: r.fulfill(status=200, body=""))

LINKS_JS = """()=>{const q=s=>document.querySelector(s);return {
  evento: JSON.stringify(window.BN&&BN.EVENTO),
  wa: q('#wa')&&q('#wa').href, map: q('#map')&&q('#map').href, cal: q('#cal')&&q('#cal').href,
  wa_target: q('#wa')&&q('#wa').target, map_target: q('#map')&&q('#map').target,
  prazo_txt: q('.prazo-txt')&&q('.prazo-txt').textContent,
  info: [...document.querySelectorAll('.info li, .info p, .info')].map(e=>e.textContent.replace(/\\s+/g,' ').trim()).join(' | ')}}"""

class P(html.parser.HTMLParser):
    def __init__(s): super().__init__(); s.refs = []; s.static = {}
    def handle_starttag(s, t, a):
        a = dict(a)
        for k in ("src", "href"):
            if k in a and a[k] and not a[k].startswith("#"):
                s.refs.append((t, k, a[k]))
        if t == "a" and a.get("id") in ("wa", "map", "cal"):
            s.static[a["id"]] = a.get("href")
        if t == "meta" and (a.get("property", "") or a.get("name", "")).startswith(("og:", "twitter:")):
            s.refs.append(("meta", a.get("property") or a.get("name"), a.get("content")))

def parse(path):
    p = P(); p.feed(path.read_text(encoding="utf-8")); return p

with sync_playwright() as pw:
    b = pw.chromium.launch()
    # 1) dados e links: base x HEAD (runtime, após JS)
    for nome, url in (("base", BASE_URL), ("head", HEAD_URL)):
        ctx = b.new_context(viewport={"width": 390, "height": 844}); stub(ctx); pg = ctx.new_page()
        pg.goto(url); pg.wait_for_function("window.BN && BN.Abertura")
        res[f"links_{nome}"] = pg.evaluate(LINKS_JS); ctx.close()
    # 2) console / rolagem horizontal / requisições com falha em 6 viewports (abrindo pelo envelope)
    vps = [(320, 640), (360, 800), (390, 844), (430, 932), (768, 1024), (1440, 900), (844, 390)]
    res["vp"] = {}
    for w, h in vps:
        ctx = b.new_context(viewport={"width": w, "height": h}); stub(ctx); pg = ctx.new_page()
        errs, falhas = [], []
        pg.on("console", lambda m: errs.append(m.type + ": " + m.text) if m.type in ("error", "warning") else None)
        pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
        pg.on("requestfailed", lambda r: falhas.append(r.url))
        pg.on("response", lambda r: falhas.append(f"{r.status} {r.url}") if r.status >= 400 else None)
        pg.goto(HEAD_URL); pg.wait_for_function("window.BN && BN.Abertura")
        pg.click("#envelope"); pg.wait_for_function("document.body.hasAttribute('data-aberto') && !document.getElementById('intro')", timeout=9000)
        pg.evaluate("document.querySelector('details.presentes summary').click()"); pg.wait_for_timeout(700)
        for y in range(0, 6000, 400):
            pg.evaluate(f"window.scrollTo(0,{y})"); pg.wait_for_timeout(40)
        pg.evaluate("BN.Espaco.foguete({traj:'B',forcar:true})"); pg.wait_for_timeout(1500)
        hs = pg.evaluate("({sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth, bw:document.body.scrollWidth})")
        res["vp"][f"{w}x{h}"] = {"erros": errs, "falhas": falhas, "scroll": hs, "horizontal": hs["sw"] > hs["cw"]}
        ctx.close()
    # 3) sem JS
    ctx = b.new_context(viewport={"width": 390, "height": 844}, java_script_enabled=False); stub(ctx); pg = ctx.new_page()
    pg.goto(HEAD_URL)
    res["sem_js"] = pg.evaluate if False else None
    t = pg.inner_text("body")
    res["sem_js"] = {"tem_data": "22/01/2027" in t or "22 de janeiro" in t.lower(), "tem_local": "Alcântara" in t,
                     "wa_href": pg.get_attribute("#wa", "href"), "map_href": pg.get_attribute("#map", "href"),
                     "intro_visivel": pg.is_visible("#intro"), "page_visivel": pg.is_visible("#page"),
                     "presentes_visivel": pg.is_visible("details.presentes"),
                     "aria_snapshot_len": len(pg.locator("body").aria_snapshot())}
    pg.screenshot(path=str(OUT / "r5-semjs-390.jpg"), quality=70, full_page=True); ctx.close()
    b.close()

# 4) diff mecânico de config.js/EVENTO e hrefs estáticos
bp, hp = parse(pathlib.Path("/home/claude/wt/base/benjamin-noah/index.html")), parse(ROOT / "index.html")
res["static_href_base"], res["static_href_head"] = bp.static, hp.static
res["static_href_iguais"] = bp.static == hp.static
lb, lh = res["links_base"], res["links_head"]
res["runtime_iguais"] = {k: lb[k] == lh[k] for k in lb}
# 5) recursos: todos os src/href locais existem? metas absolutos apontam para arquivos existentes?
falt = []
for t, k, v in hp.refs:
    if v is None: continue
    if v.startswith("https://faemrasi.github.io/benjamin-noah/"):
        rel = v.split("https://faemrasi.github.io/benjamin-noah/", 1)[1]
        if rel and not (ROOT / rel).exists(): falt.append((t, k, v))
    elif re.match(r"^(https?:|mailto:|tel:|data:)", v): continue
    elif not (ROOT / v.split("?")[0].split("#")[0]).exists(): falt.append((t, k, v))
for css in (ROOT / "css").glob("*.css"):
    for u in re.findall(r"url\(\s*['\"]?([^'\")]+)", css.read_text()):
        if u.startswith(("data:", "#", "http")): continue
        if not (css.parent / u).resolve().exists(): falt.append(("css", css.name, u))
res["recursos_faltando"] = falt
res["refs"] = hp.refs
# js: caminhos literais usados no JS
jsrefs = []
for js in (ROOT / "js").glob("*.js"):
    for u in re.findall(r"['\"]((?:assets|css|js)/[^'\"]+)['\"]", js.read_text()):
        jsrefs.append((js.name, u, (ROOT / u).exists()))
res["js_refs"] = jsrefs
(OUT / "r5_checks.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
print(json.dumps({k: v for k, v in res.items() if k not in ("refs",)}, ensure_ascii=False, indent=1)[:9000])
