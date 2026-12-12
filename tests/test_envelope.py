import time
from conftest import FORCE8
def carrega(make_page, site_url, w=390, h=844, init="", **kw):
    pg = make_page(w, h, **kw); pg.errs = []; pg.on("pageerror", lambda e: pg.errs.append(str(e)))
    pg.add_init_script(FORCE8 + init); pg.goto(site_url); pg.wait_for_function("window.BN && BN.Abertura"); return pg
aberto = lambda pg, t=9000: pg.wait_for_function("document.body.hasAttribute('data-aberto')", timeout=t)

def test_envelope_is_the_opening(make_page, site_url):
    pg = carrega(make_page, site_url)
    assert pg.locator("#envelope").is_visible() and pg.locator("#intro").get_by_text("Toque para abrir seu convite").is_visible()
    assert pg.locator("#envelope .selo").inner_text().strip() == "BN"
    assert pg.evaluate("getComputedStyle(document.getElementById('page')).visibility") == "hidden"
    h = pg.content()
    for gone in ("hatch", "escotilha", "MISSÃO BN-01", "INICIAR MISSÃO", "TRANSMISSÃO"): assert gone not in h, gone
    assert pg.evaluate("document.getElementById('envelope').tagName") == "BUTTON"

def test_envelope_has_paper_texture_and_gold(make_page, site_url):
    pg = carrega(make_page, site_url)
    r = pg.evaluate("""()=>{const c=getComputedStyle(document.querySelector('#envelope .papel'));return {bg:c.backgroundImage,
      bc:getComputedStyle(document.querySelector('#envelope .filete')).borderTopColor}}""")
    assert "feTurbulence" in r["bg"] or "data:image/svg" in r["bg"], r
    assert r["bc"].startswith("rgba(255, 200, 61") or r["bc"].startswith("rgb(255, 200, 61") or "255, 224, 138" in r["bc"], r

MEDE = """(()=>{document.addEventListener('click',e=>{if(e.target.closest&&e.target.closest('#envelope')&&!window.__t0)window.__t0=performance.now()},true);
  document.addEventListener('bn:aberto',()=>{window.__t1=performance.now()});
  document.addEventListener('DOMContentLoaded',()=>new MutationObserver(()=>{if(!document.getElementById('intro')&&!window.__t2)window.__t2=performance.now()}).observe(document.body,{childList:true,subtree:true}))})();"""

def test_open_takes_about_two_seconds(make_page, site_url):
    pg = carrega(make_page, site_url, init=MEDE); pg.click("#envelope"); aberto(pg)
    pg.wait_for_function("window.__t2", timeout=4000)
    d = pg.evaluate("[window.__t1-window.__t0, window.__t2-window.__t0]")
    assert 1.2 <= d[0]/1000 <= 2.3 and d[1]/1000 <= 2.5, d  # página aberta ≤2,3 s; envelope fora da árvore ≤2,5 s
    pg.wait_for_timeout(400); assert pg.locator("#intro").count() == 0 and pg.errs == []

def test_intro_background_is_transparent_and_sky_shows(make_page, site_url):
    pg = carrega(make_page, site_url); pg.wait_for_timeout(1200)
    r = pg.evaluate(r"""()=>{const c=getComputedStyle(document.getElementById('intro'));
      const stops=(c.backgroundImage.match(/rgba?\([^)]*\)/g)||[]).map(x=>{const n=x.match(/[\d.]+/g).map(Number);return n.length>3?n[3]:1});
      return {bg:c.backgroundColor,stops:stops,z:c.zIndex,orb:getComputedStyle(document.getElementById('orbes')).zIndex}}""")
    assert r["bg"] in ("rgba(0, 0, 0, 0)", "transparent"), r
    assert all(a < .5 for a in r["stops"]), r  # luz ambiental só sutil (alfa baixo), nunca fundo opaco
    assert int(r["z"]) == 50 and int(r["orb"]) == 2, r
    import io
    from PIL import Image
    im = Image.open(io.BytesIO(pg.screenshot())).convert("L"); w, h = im.size
    box = pg.locator("#envelope").bounding_box(); bright = 0
    px = im.load()
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            if box["x"] - 4 <= x <= box["x"] + box["width"] + 4 and box["y"] - 4 <= y <= box["y"] + box["height"] + 4: continue
            if px[x, y] > 150: bright += 1
    assert bright >= 12, bright  # estrelas da camada compartilhada aparecem fora do envelope
    pl = pg.evaluate("""()=>[...document.querySelectorAll('#orbes .planeta')].map(e=>{const b=e.getBoundingClientRect();return [b.right>0&&b.left<innerWidth&&b.bottom>0&&b.top<innerHeight, b.left<0||b.right>innerWidth]})""")
    assert any(v and cortado for v, cortado in pl), pl  # planeta parcialmente visível atrás do envelope

def test_envelope_is_static_after_15s(make_page, site_url):
    pg = carrega(make_page, site_url); pg.wait_for_timeout(15000)
    q = """()=>['#envelope','#envelope .selo','#envelope .carta','#envelope .aba','.toque'].map(s=>{const b=document.querySelector(s).getBoundingClientRect();return [b.x,b.y,b.width,b.height].map(v=>Math.round(v*100)/100)})"""
    a = pg.evaluate(q); pg.wait_for_timeout(1400); b = pg.evaluate(q); assert a == b, (a, b)
    pg.hover("#envelope"); pg.wait_for_timeout(500); c = pg.evaluate(q); assert a == c, (a, c)
    assert pg.evaluate("getComputedStyle(document.getElementById('envelope')).transform") == "none"
    assert pg.evaluate("document.getElementById('envelope').getAnimations().length") == 0
    assert pg.evaluate("getComputedStyle(document.getElementById('envelope')).transitionProperty.includes('transform')") is False

def test_seal_metal_pulse_and_touch_feedback(make_page, site_url):
    pg = carrega(make_page, site_url)
    r = pg.evaluate("""()=>{const s=document.querySelector('#envelope .selo'),c=getComputedStyle(s);
      const an=s.getAnimations({subtree:true});return {bg:c.backgroundImage,sh:c.boxShadow,n:an.length}}""")
    assert ("conic-gradient" in r["bg"] or r["bg"].count("gradient") >= 2) and r["sh"] != "none" and r["n"] >= 1, r  # metal em relevo + pulso
    m0 = pg.evaluate("getComputedStyle(document.querySelector('#envelope .selo')).transform")
    box = pg.locator("#envelope").bounding_box(); pg.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] * .58); pg.mouse.down()
    pg.wait_for_timeout(200)
    m1 = pg.evaluate("getComputedStyle(document.querySelector('#envelope .selo')).transform")
    assert m1 != m0 and pg.evaluate("document.getElementById('intro').classList.contains('tocado')"), (m0, m1)
    pg.mouse.move(2, 2); pg.mouse.up()
    pg.wait_for_timeout(200); assert not pg.evaluate("document.getElementById('intro').classList.contains('tocado')")

def test_intro_animations_only_transform_opacity(make_page, site_url):
    pg = carrega(make_page, site_url); pg.wait_for_timeout(800)
    r = pg.evaluate("""()=>{const out=[];let n=0;for(const a of document.getElementById('intro').getAnimations({subtree:true})){n++;
      for(const k of a.effect.getKeyframes())for(const p of Object.keys(k))if(!['offset','easing','composite','computedOffset','transform','opacity'].includes(p))out.push((a.animationName||a.id)+':'+p)}
      return {n:n,out:out}}""")
    assert r["n"] >= 2 and r["out"] == [], r  # pulso do selo + dica; nada de layout/paint animado

def test_sequence_has_stages_and_particles_are_cleaned(make_page, site_url):
    pg = carrega(make_page, site_url); pg.click("#envelope"); seen = set(); mx = 0
    for _ in range(26):
        pg.wait_for_timeout(80)
        c = pg.evaluate("[...(document.getElementById('intro')||{classList:[]}).classList]"); seen |= set(c)
        mx = max(mx, pg.evaluate("document.querySelectorAll('.lum').length"))
    assert {"abrindo", "carta-sobe"} <= seen and mx >= 8, (seen, mx)
    aberto(pg); pg.wait_for_timeout(900)
    assert pg.evaluate("document.querySelectorAll('.lum, #intro').length") == 0 and pg.errs == []

def test_particles_fewer_on_low_end_and_skip_cleans(make_page, site_url):
    def conta(low):
        pg = make_page(390, 844); pg.errs = []; pg.on("pageerror", lambda e: pg.errs.append(str(e)))
        pg.add_init_script("Object.defineProperty(navigator,'hardwareConcurrency',{get:()=>%d});" % (2 if low else 8)); pg.goto(site_url); pg.wait_for_function("window.BN && BN.Abertura")
        pg.click("#envelope"); mx = 0
        for _ in range(20): pg.wait_for_timeout(80); mx = max(mx, pg.evaluate("document.querySelectorAll('.lum').length"))
        return pg, mx
    _, hi = conta(False); pg, lo = conta(True)
    assert 0 < lo < hi, (lo, hi)
    pg2 = carrega(make_page, site_url); pg2.click("#envelope"); pg2.wait_for_timeout(1100); pg2.keyboard.press("Escape"); aberto(pg2); pg2.wait_for_timeout(700)
    assert pg2.evaluate("document.querySelectorAll('.lum, #intro').length") == 0 and pg2.errs == []

def test_skip_and_escape_are_immediate(make_page, site_url):
    for how in ("pular", "esc", "durante"):
        pg = carrega(make_page, site_url); t = time.time()
        if how == "pular": pg.click("#pular")
        elif how == "esc": pg.keyboard.press("Escape")
        else: pg.click("#envelope"); pg.wait_for_timeout(300); pg.click("#pular", force=True)
        aberto(pg); assert time.time() - t < (1.0 if how != "durante" else 1.4), how
        pg.wait_for_timeout(700); assert pg.locator("#intro").count() == 0 and pg.errs == [], how

def test_only_transform_opacity_keyframes(make_page, site_url):
    pg = carrega(make_page, site_url)
    bad = pg.evaluate("""()=>{const b=[];for(const s of document.styleSheets){let r;try{r=s.cssRules}catch(e){continue}
      for(const k of r){if(k.type===CSSRule.KEYFRAMES_RULE){for(const f of k.cssRules)for(let i=0;i<f.style.length;i++){const p=f.style[i];if(!['transform','opacity'].includes(p))b.push(k.name+':'+p)}}}}return b}""")
    # únicas exceções, ambas de uma só execução: a revelação dourada da frase (desfoque + varredura de brilho)
    assert sorted({b.split(':')[0] for b in bad}) in ([], ['brilha', 'revela']), bad
    once = pg.evaluate("""()=>[...document.styleSheets].flatMap(s=>{try{return [...s.cssRules]}catch(e){return []}}).filter(r=>r.selectorText&&/#frase/.test(r.selectorText)&&r.style.animation).map(r=>r.style.animation)""")
    assert all('infinite' not in a for a in once), once

def test_page_appears_if_js_fails(make_page, site_url):
    pg = make_page(390, 844); pg.add_init_script("window.__safeMs=300"); pg.route("**/js/*.js", lambda r: r.abort()); pg.goto(site_url)
    pg.wait_for_timeout(900)
    assert pg.evaluate("document.documentElement.classList.contains('safe')")
    assert pg.locator("#festa").get_by_text("Alcântara's Festas & Eventos").first.is_visible() and not pg.locator("#intro").is_visible()

def test_envelope_not_auto_skipped_while_waiting(make_page, site_url):
    pg = carrega(make_page, site_url, init="window.__safeMs=400"); pg.wait_for_timeout(1200)
    assert pg.locator("#envelope").is_visible() and not pg.evaluate("document.documentElement.classList.contains('safe')")

def test_slow_image_does_not_block(make_page, site_url):
    pg = make_page(390, 844); pg.add_init_script(FORCE8); pg.route("**/benjamin.webp", lambda r: None)
    pg.goto(site_url, wait_until="domcontentloaded"); pg.wait_for_function("window.BN && BN.Abertura")
    t = time.time(); pg.click("#envelope"); aberto(pg); assert time.time() - t < 4.6

def test_focus_moves_into_page(make_page, site_url):
    pg = carrega(make_page, site_url); pg.focus("#envelope"); pg.keyboard.press("Enter"); aberto(pg); pg.wait_for_timeout(900)
    assert pg.evaluate("!!document.activeElement.closest('#page')")
    assert pg.evaluate("document.getElementById('page').getAttribute('aria-hidden')") is None

def test_fits_small_and_landscape(make_page, site_url):
    for w, h in ((320, 568), (360, 640), (844, 390), (667, 375), (1920, 1080)):
        pg = carrega(make_page, site_url, w, h)
        for sel in ("#envelope", "#pular", "#som"):
            b = pg.locator(sel).bounding_box(); assert b and b["x"] >= -1 and b["y"] >= -1 and b["x"] + b["width"] <= w + 1 and b["y"] + b["height"] <= h + 1, ((w, h), sel, b)
        t = pg.get_by_text("Toque para abrir seu convite").bounding_box(); assert t["y"] + t["height"] <= h + 1, ((w, h), t)

def test_reduced_motion_opens_quickly(make_page, site_url):
    pg = carrega(make_page, site_url, reduced_motion="reduce"); t = time.time(); pg.click("#envelope"); aberto(pg); assert time.time() - t < 1.0
    assert pg.evaluate("document.querySelectorAll('.lum').length") == 0

def test_reduced_motion_envelope_is_fully_still(make_page, site_url):
    pg = carrega(make_page, site_url, reduced_motion="reduce"); pg.wait_for_timeout(500)
    assert pg.evaluate("document.getElementById('intro').getAnimations({subtree:true}).length") == 0
    assert pg.locator("#envelope .selo").is_visible() and pg.get_by_text("Toque para abrir seu convite").is_visible()
    assert pg.evaluate("parseFloat(getComputedStyle(document.querySelector('.toque')).opacity)") > .9


def test_rodada2_particulas_da_abertura_aparecem(make_page, site_url):
    """R2-03: o contêiner das partículas não pode herdar o estilo opacity:0 de 12 px das faíscas da celebração."""
    pg = carrega(make_page, site_url); pg.click("#envelope"); pg.wait_for_timeout(1100)
    r = pg.evaluate("""() => { const c = document.querySelector('.fx-ab'); if (!c) return null; const s = getComputedStyle(c); const f = c.firstElementChild;
        return { w: c.getBoundingClientRect().width, op: s.opacity, filhos: c.children.length, fop: f ? getComputedStyle(f).opacity : null }; }""")
    assert r and r["w"] >= 300 and float(r["op"]) == 1 and r["filhos"] >= 4, r


def test_rodada2_foguete_do_envelope_nao_passa_atras_dele(make_page, site_url):
    """R2-01: com o envelope fechado, ≥50% dos pontos do voo que estão na tela ficam fora do envelope/legenda."""
    pg = carrega(make_page, site_url, init="window.__fogMs=[99999,99999]")
    for traj in ("A", "B", "C"):
        for _ in range(3):
            pg.evaluate("document.querySelectorAll('.foguete').forEach(e=>e.getAnimations().forEach(a=>a.finish()))"); pg.wait_for_timeout(80)
            assert pg.evaluate(f"BN.Espaco.foguete({{traj:'{traj}',duracao:400}})")
            frac = pg.evaluate("""() => { const el = document.querySelector('.foguete'), w = el.offsetWidth, H = innerHeight, W = innerWidth;
                const R = ['#envelope', '.toque'].map(s => document.querySelector(s).getBoundingClientRect()); let ok = 0, n = 0;
                el.getAnimations()[0].effect.getKeyframes().forEach(k => { const m = /translate3d\\(([-\\d.]+)px,\\s*([-\\d.]+)px/.exec(k.transform || ''); if (!m) return;
                  const x = +m[1] + w / 2, y = +m[2] + w; const dentroTela = x > 0 && x < W && y > 0 && y < H; if (dentroTela) n++; const atras = R.some(r => x > r.left && x < r.right && y > r.top && y < r.bottom);
                  if (dentroTela && !atras) ok++; }); return n ? ok / n : 0; }""")
            assert frac >= .5, (traj, frac)


def test_rodada3_se_o_ceu_falhar_o_convite_abre_mesmo_assim(make_page, site_url):
    """R3-01: js/space.js indisponível não pode prender o convite no envelope (Pular e toque funcionam)."""
    pg = make_page(390, 844); pg.errs = []; pg.on("pageerror", lambda e: pg.errs.append(str(e)))
    pg.route("**/js/space.js", lambda r: r.abort()); pg.add_init_script(FORCE8); pg.goto(site_url)
    pg.wait_for_function("window.BN && BN.Abertura"); pg.click("#pular"); aberto(pg); pg.wait_for_timeout(700)
    assert pg.locator("#intro").count() == 0 or not pg.locator("#intro").is_visible()
    assert pg.locator("#wa").is_visible()


def test_rodada3_pagina_aberta_em_aba_oculta_inicia_o_ceu_ao_ficar_visivel(make_page, site_url):
    """R3-03: carregada em segundo plano, a página não fica sem céu quando a aba aparece."""
    pg = make_page(390, 844); pg.add_init_script(FORCE8 + "window.__h = true; Object.defineProperty(document, 'hidden', {get: () => window.__h});")
    pg.goto(site_url); pg.wait_for_function("window.BN && BN.Espaco"); pg.wait_for_timeout(300)
    assert pg.evaluate("BN.Espaco.running()") is False
    pg.evaluate("window.__h = false; document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_timeout(500)
    assert pg.evaluate("BN.Espaco.running()") is True


def test_rodada3_safe_area_lateral_em_paisagem(make_page, site_url):
    """R3-04: com recorte lateral (notch em paisagem), Pular e o chip de som ficam fora da zona insegura."""
    pg = make_page(844, 390); pg.add_init_script(FORCE8)
    cdp = pg.context.new_cdp_session(pg); cdp.send("Emulation.setSafeAreaInsetsOverride", {"insets": {"top": 0, "right": 47, "bottom": 0, "left": 47}})
    pg.goto(site_url); pg.wait_for_function("window.BN && BN.Abertura"); pg.wait_for_timeout(300)
    r = pg.evaluate("() => ({ p: document.getElementById('pular').getBoundingClientRect().right, s: document.getElementById('som').getBoundingClientRect().right })")
    assert r["p"] <= 844 - 47 + 1 and r["s"] <= 844 - 47 + 1, r
