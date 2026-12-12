"""Rodada 5 — capturas lado a lado (base d3a5512 x HEAD) das três queixas + presentes.
Uso: python3 r5_shots.py <porta>"""
import sys, json, pathlib, io
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

PORT = sys.argv[1]; OUT = pathlib.Path(__file__).parent
URL = {"base": f"http://127.0.0.1:{PORT}/wt/base/benjamin-noah/", "head": f"http://127.0.0.1:{PORT}/benjamin-noah/"}
FORCE8 = "Object.defineProperty(navigator,'hardwareConcurrency',{get:()=>8});window.__fogMs=[600000,600000];"
log = {}

def stub(ctx):
    ctx.route("**/fonts.googleapis.com/**", lambda r: r.fulfill(status=200, content_type="text/css", body=""))
    ctx.route("**/fonts.gstatic.com/**", lambda r: r.fulfill(status=200, body=""))

def img(pg): return Image.open(io.BytesIO(pg.screenshot(type="png"))).convert("RGB")

def lado(imgs, rot, nome, larg=None):
    w = sum(i.width for i in imgs) + 12 * (len(imgs) - 1); h = max(i.height for i in imgs) + 26
    s = Image.new("RGB", (w, h), (255, 255, 255)); d = ImageDraw.Draw(s); x = 0
    for i, r in zip(imgs, rot):
        s.paste(i, (x, 26)); d.text((x + 4, 6), r, fill=(0, 0, 0)); x += i.width + 12
    if larg and s.width > larg: s = s.resize((larg, int(s.height * larg / s.width)))
    s.save(OUT / nome, quality=72); return nome

def abre(b, ver, w, h, pular=True, init=""):
    ctx = b.new_context(viewport={"width": w, "height": h}); stub(ctx); pg = ctx.new_page()
    pg.add_init_script(FORCE8 + init); pg.goto(URL[ver]); pg.wait_for_function("window.BN && BN.Abertura")
    if pular:
        pg.click("#pular"); pg.wait_for_function("document.body.hasAttribute('data-aberto') && !document.getElementById('intro')", timeout=9000)
        pg.wait_for_timeout(400)
    return ctx, pg

def voo(pg, ver, traj, fracs=(.3, .5, .7)):
    """lança um foguete (forçado) e captura quadros em frações do voo; devolve imagens + caixa/opacidade medidas"""
    arg = "{traj:'%s',forcar:true}" % traj if ver == "head" else "{forcar:true}"
    ok = pg.evaluate(f"BN.Espaco.foguete({arg})")
    dur = pg.evaluate("(()=>{const a=document.getAnimations().find(a=>a.effect&&a.effect.target&&a.effect.target.classList&&a.effect.target.classList.contains('foguete'));return a?a.effect.getComputedTiming().duration:0})()")
    out, med = [], []
    for f in fracs:
        pg.evaluate(f"document.getAnimations().filter(a=>a.effect&&a.effect.target&&a.effect.target.classList&&a.effect.target.classList.contains('foguete')).forEach(a=>{{a.pause();a.currentTime={dur}*{f}}})")
        pg.wait_for_timeout(60)
        m = pg.evaluate("(()=>{const e=document.querySelector('.foguete');if(!e)return null;const r=e.getBoundingClientRect();return {x:Math.round(r.x+r.width/2),y:Math.round(r.y+r.height/2),op:+getComputedStyle(e).opacity}})()")
        med.append(m); out.append(img(pg))
    pg.evaluate("document.getAnimations().forEach(a=>{if(a.effect&&a.effect.target&&a.effect.target.classList&&a.effect.target.classList.contains('foguete'))a.play()})")
    return ok, dur, out, med

with sync_playwright() as pw:
    b = pw.chromium.launch()
    # ---- 1) foguete: 390x844 e 360x800, topo e meio, base x HEAD
    for (w, h) in ((390, 844), (360, 800)):
        for pos, y in (("topo", 0), ("meio", None)):
            linhas = []
            for ver in ("base", "head"):
                ctx, pg = abre(b, ver, w, h)
                yy = y if y is not None else pg.evaluate("Math.round((document.documentElement.scrollHeight-innerHeight)/2)")
                pg.evaluate(f"window.scrollTo(0,{yy})"); pg.wait_for_timeout(300)
                trajs = ["A", "B", "C"] if ver == "head" else ["-"]
                for t in trajs:
                    ok, dur, ims, med = voo(pg, ver, t)
                    log[f"foguete-{w}x{h}-{pos}-{ver}-{t}"] = {"ok": ok, "dur_ms": dur, "quadros": med,
                        "ultimoVoo": pg.evaluate("BN.Espaco.ultimoVoo ? BN.Espaco.ultimoVoo() : null")}
                    linhas.append((ims, [f"{ver} {t} {int(f*100)}% op={m['op'] if m else '-'}" for f, m in zip((.3, .5, .7), med)]))
                    pg.wait_for_timeout(50); pg.evaluate("document.getAnimations().filter(a=>a.effect&&a.effect.target&&a.effect.target.classList&&a.effect.target.classList.contains('foguete')).forEach(a=>a.finish())"); pg.wait_for_timeout(120)
                    pg.evaluate("(()=>{})()")
                ctx.close()
            ims = [i for l in linhas for i in l[0]]; rot = [r for l in linhas for r in l[1]]
            # agrupa em uma folha: base (3 quadros) + HEAD A/B/C (9 quadros) => 12 quadros, 2 linhas de 6
            q = [i.resize((i.width // 2, i.height // 2)) for i in ims]
            l1 = lado(q[:6], rot[:6], f"_tmp1.png"); l2 = lado(q[6:], rot[6:], f"_tmp2.png")
            a, c = Image.open(OUT / l1), Image.open(OUT / l2)
            s = Image.new("RGB", (max(a.width, c.width), a.height + c.height + 8), (255, 255, 255)); s.paste(a, (0, 0)); s.paste(c, (0, a.height + 8))
            s.save(OUT / f"r5-foguete-{w}x{h}-{pos}.jpg", quality=72)
    # foguete no envelope (HEAD: voo natural planejado em torno do envelope; base: forçado)
    for (w, h) in ((390, 844), (360, 800)):
        linhas = []
        for ver in ("base", "head"):
            ctx, pg = abre(b, ver, w, h, pular=False); pg.wait_for_timeout(600)
            for t in (["A", "B", "C"] if ver == "head" else ["-"]):
                ok, dur, ims, med = voo(pg, ver, t)
                log[f"foguete-{w}x{h}-envelope-{ver}-{t}"] = {"ok": ok, "dur_ms": dur, "quadros": med}
                linhas.append((ims, [f"{ver} env {t} {int(f*100)}% op={m['op'] if m else '-'}" for f, m in zip((.3, .5, .7), med)]))
                pg.evaluate("document.getAnimations().filter(a=>a.effect&&a.effect.target&&a.effect.target.classList&&a.effect.target.classList.contains('foguete')).forEach(a=>a.finish())"); pg.wait_for_timeout(120)
            ctx.close()
        ims = [i.resize((i.width // 2, i.height // 2)) for l in linhas for i in l[0]]; rot = [r for l in linhas for r in l[1]]
        a = Image.open(OUT / lado(ims[:6], rot[:6], "_tmp1.png")); c = Image.open(OUT / lado(ims[6:], rot[6:], "_tmp2.png"))
        s = Image.new("RGB", (max(a.width, c.width), a.height + c.height + 8), (255, 255, 255)); s.paste(a, (0, 0)); s.paste(c, (0, a.height + 8))
        s.save(OUT / f"r5-foguete-{w}x{h}-envelope.jpg", quality=72)
    # foguete natural (agenda real, sem forçar) em 390x844: primeiro voo ocorre ~4,5 s após abrir
    ctx = b.new_context(viewport={"width": 390, "height": 844}); stub(ctx); pg = ctx.new_page()
    pg.add_init_script("Object.defineProperty(navigator,'hardwareConcurrency',{get:()=>8});"); pg.goto(URL["head"]); pg.wait_for_function("window.BN && BN.Abertura")
    pg.click("#envelope"); pg.wait_for_function("document.body.hasAttribute('data-aberto')", timeout=9000)
    pg.wait_for_function("document.querySelector('#voo .foguete')", timeout=20000)
    nat = []
    for k in range(4): pg.wait_for_timeout(1300); nat.append(img(pg))
    log["foguete-natural-390"] = pg.evaluate("BN.Espaco.ultimoVoo()")
    lado([i.resize((i.width // 2, i.height // 2)) for i in nat], [f"natural +{1.3*(k+1):.1f}s" for k in range(4)], "r5-foguete-390x844-natural.jpg"); ctx.close()

    # ---- 2) nome: base x HEAD (390 e 1440)
    for (w, h) in ((390, 844), (1440, 900)):
        ims = []
        for ver in ("base", "head"):
            ctx, pg = abre(b, ver, w, h, init="")
            pg.evaluate("document.getAnimations().filter(a=>a.effect&&a.effect.target&&a.effect.target.classList&&a.effect.target.classList.contains('foguete')).forEach(a=>a.finish())"); pg.wait_for_timeout(120)
            pg.evaluate("document.getElementById('nome').scrollIntoView({block:'center'})"); pg.wait_for_timeout(2600)
            bb = pg.evaluate("(()=>{const r=document.querySelector('.titulo-nome').getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()")
            pad = 40; x0, y0 = max(0, bb[0] - pad), max(0, bb[1] - pad)
            ims.append(Image.open(io.BytesIO(pg.screenshot(type="png", clip={"x": x0, "y": y0, "width": min(w - x0, bb[2] + 2 * pad), "height": bb[3] + 2 * pad + 60}))).convert("RGB"))
            log[f"nome-{w}-{ver}"] = pg.evaluate("(()=>{const n=document.getElementById('nome');return {texto:n.textContent.replace(/\\s+/g,' ').trim(),label:n.getAttribute('aria-label'),w:n.getBoundingClientRect().width}})()")
            ctx.close()
        lado(ims, ["base d3a5512", "HEAD"], f"r5-nome-{w}.jpg")

    # ---- 3) envelope após 15 s (sem tocar): base x HEAD em 390x844
    ims = []
    for ver in ("base", "head"):
        ctx = b.new_context(viewport={"width": 390, "height": 844}); stub(ctx); pg = ctx.new_page()
        pg.add_init_script("Object.defineProperty(navigator,'hardwareConcurrency',{get:()=>8});"); pg.goto(URL[ver]); pg.wait_for_timeout(15000)
        ims.append(img(pg))
        log[f"envelope15-{ver}"] = pg.evaluate("(()=>{const e=document.getElementById('envelope');const r=e&&e.getBoundingClientRect();return {intro:!!document.getElementById('intro'),aberto:document.body.hasAttribute('data-aberto'),env:r&&[Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height)],transform:e&&getComputedStyle(e).transform,pular:!!document.getElementById('pular'),foguetes:(window.BN&&BN.Espaco&&BN.Espaco.lancados)?BN.Espaco.lancados():null,anims_env:document.getAnimations().filter(a=>a.effect&&a.effect.target&&(a.effect.target===e)).length}})()")
        # estática? mede posição de novo 1 s depois
        r2 = pg.evaluate("(()=>{const r=document.getElementById('envelope').getBoundingClientRect();return [Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height)]})()")
        log[f"envelope15-{ver}"]["env_1s_depois"] = r2
        if ver == "head":
            t0 = pg.evaluate("performance.now()"); pg.click("#envelope")
            pg.wait_for_function("!document.getElementById('intro')", timeout=9000)
            log["abertura_ms"] = round(pg.evaluate("performance.now()") - t0)
        ctx.close()
    lado(ims, ["base: envelope 15 s", "HEAD: envelope 15 s"], "r5-envelope-15s.jpg")
    # Pular preservado
    ctx, pg = abre(b, "head", 390, 844, pular=False); t0 = pg.evaluate("performance.now()"); pg.click("#pular")
    pg.wait_for_function("!document.getElementById('intro')", timeout=9000); log["pular_ms"] = round(pg.evaluate("performance.now()") - t0); ctx.close()

    # ---- 4) presentes fechada / aberta (390x844 e 360x800)
    for (w, h) in ((390, 844), (360, 800)):
        ctx, pg = abre(b, "head", w, h); pg.evaluate("document.getAnimations().filter(a=>a.effect&&a.effect.target&&a.effect.target.classList&&a.effect.target.classList.contains('foguete')).forEach(a=>a.finish())"); pg.wait_for_timeout(120)
        d = pg.locator("details.presentes"); d.scroll_into_view_if_needed(); pg.evaluate("window.scrollBy(0,-200)"); pg.wait_for_timeout(300)
        fech = img(pg); st0 = pg.evaluate("document.querySelector('details.presentes').open")
        pg.click("details.presentes summary"); pg.wait_for_timeout(1200)
        pg.evaluate("document.querySelector('details.presentes').scrollIntoView({block:'start'})"); pg.wait_for_timeout(300)
        ab1 = img(pg); pg.evaluate("window.scrollBy(0,innerHeight*.85)"); pg.wait_for_timeout(200); ab2 = img(pg)
        pg.evaluate("window.scrollBy(0,innerHeight*.85)"); pg.wait_for_timeout(200); ab3 = img(pg)
        txt = pg.inner_text("details.presentes")
        log[f"presentes-{w}"] = {"aberto_por_padrao": st0, "aberto_apos_clique": pg.evaluate("document.querySelector('details.presentes').open"),
                                 "tem_2ou3": "2 ou 3" in txt, "tem_GouGG": "G ou GG" in txt, "tem_17_18": "17/18 ou superior" in txt,
                                 "tem_R$": "R$" in txt, "links_dentro": pg.evaluate("document.querySelectorAll('details.presentes a').length")}
        pg.click("details.presentes summary"); pg.wait_for_timeout(900)
        log[f"presentes-{w}"]["fecha_de_novo"] = not pg.evaluate("document.querySelector('details.presentes').open")
        lado([i.resize((i.width * 2 // 3, i.height * 2 // 3)) for i in (fech, ab1, ab2, ab3)], ["fechada", "aberta (topo)", "aberta (meio)", "aberta (fim)"], f"r5-presentes-{w}x{h}.jpg")
        ctx.close()
    b.close()
for f in ("_tmp1.png", "_tmp2.png"):
    p = OUT / f
    if p.exists(): p.unlink()
(OUT / "r5_shots.json").write_text(json.dumps(log, ensure_ascii=False, indent=1))
print(json.dumps(log, ensure_ascii=False)[:6000])
