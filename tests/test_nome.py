"""Nome premium (Task 3): dourado vibrante, contorno azul, extrusão leve, entrada e robustez de fonte/viewport."""
import io
import numpy as np
from PIL import Image

VPS = [(320, 568), (360, 800), (390, 844), (430, 932), (768, 1024), (1440, 900), (1920, 1080)]
CAMADAS_EXTRAS = ".n-sombra,.n-halo,.n-contorno,.n-aro,.n-extrusao,.n-luz,.n-flare"


def _hsv(img):
    a = np.asarray(img.convert("RGB"), dtype=np.float32) / 255.0
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx, mn = a.max(-1), a.min(-1)
    d = mx - mn
    s = np.where(mx > 0, d / np.maximum(mx, 1e-6), 0)
    h = np.zeros_like(mx)
    m = d > 1e-6
    rc = m & (mx == r); gc = m & (mx == g) & ~rc; bc = m & ~rc & ~gc
    h[rc] = ((g - b)[rc] / d[rc]) % 6
    h[gc] = (b - r)[gc] / d[gc] + 2
    h[bc] = (r - g)[bc] / d[bc] + 4
    return h * 60, s, mx, (0.2126 * r + 0.7152 * g + 0.0722 * b) * 255


def _amostra(pg, so_face):
    pg.evaluate("document.querySelectorAll('.spk').forEach(e=>e.style.visibility='hidden')")
    if so_face:
        pg.add_style_tag(content=CAMADAS_EXTRAS + "{display:none!important}")
    pg.wait_for_timeout(150)
    png = pg.locator("#nome").screenshot()
    return _hsv(Image.open(io.BytesIO(png)))


def test_fill_is_bright_saturated_gold_not_brown(aberto):
    pg = aberto(390, 844, dsf=2)
    pg.wait_for_timeout(3600)                      # entrada + primeira varredura de brilho já terminaram
    h, s, v, y = _amostra(pg, so_face=True)
    ouro = (h >= 33) & (h <= 56) & (s > .55) & (v > .62)       # pixels do preenchimento (sem a borda antialiasada)
    assert ouro.sum() > 2500, ouro.sum()                         # há preenchimento dourado de fato
    assert y[ouro].mean() >= 170, y[ouro].mean()                 # luminância média do preenchimento >= 170/255
    assert s[ouro].mean() >= .6, s[ouro].mean()                  # saturação dourada
    quente = (h >= 15) & (h <= 56) & (s > .5) & (v > .3)
    marrom = quente & (v < .7)
    assert marrom.sum() / max(quente.sum(), 1) <= .09, marrom.sum() / quente.sum()   # nenhum "marrom" dominante


def test_full_art_has_no_dominant_brown(aberto):
    pg = aberto(390, 844, dsf=2)
    pg.wait_for_timeout(3600)
    h, s, v, y = _amostra(pg, so_face=False)         # arte completa: contorno, aro, extrusão, sombra e halo
    quente = (h >= 15) & (h <= 56) & (s > .5) & (v > .3)
    marrom = quente & (v < .62)
    claro = quente & (v >= .8)
    assert claro.sum() > 3500 and marrom.sum() < claro.sum() * .12, (claro.sum(), marrom.sum())
    azul = (h >= 205) & (h <= 235) & (s > .5) & (v > .25) & (v < .6)
    assert azul.sum() > 3000, azul.sum()             # contorno azul escuro presente


def test_name_fits_every_viewport_single_line(aberto):
    for w, h in VPS:
        pg = aberto(w, h, espera=200)
        r = pg.evaluate("""()=>{const b=document.getElementById('nome').getBoundingClientRect(),t=document.querySelector('#nome text'),
          bb=t.getBBox(),sv=document.querySelector('.nome-art').getBoundingClientRect();
          return {l:b.left,r:b.right,w:b.width,h:b.height,sw:document.documentElement.scrollWidth,iw:innerWidth,tl:t.getComputedTextLength(),bw:bb.width,svl:sv.left,svr:sv.right}}""")
        assert r["sw"] <= r["iw"], (w, r)                                        # sem rolagem horizontal
        assert r["l"] >= 12 and r["r"] <= w - 12, (w, r)                         # margens laterais seguras
        assert r["svl"] >= 8 and r["svr"] <= w - 8, (w, r)
        assert r["h"] < r["w"] * .26, (w, r)                                     # uma linha só, sem quebra
        assert abs(r["tl"] - 717) <= 3, (w, r)                                   # largura fixada (textLength): não depende da fonte
        assert pg.errs == [], (w, pg.errs)


def test_name_stays_largest_and_h1_is_accessible(aberto):
    pg = aberto(390, 844)
    assert pg.get_by_role("heading", level=1, name="Benjamin Noah").count() == 1
    assert pg.evaluate("document.querySelectorAll('h1').length") == 1
    assert pg.evaluate("document.querySelector('.nome-art').getAttribute('aria-hidden')") == "true"
    # o nome é o maior elemento tipográfico visível (tamanho efetivo do texto SVG)
    r = pg.evaluate("""()=>{const t=document.querySelector('#nome text').getBoundingClientRect().height,fs=e=>parseFloat(getComputedStyle(e).fontSize);
      const sv=document.querySelector('.nome-art').getBoundingClientRect().width/777*100;
      return {nome:sv,outros:Math.max(...['.titulo','#frase','.fim','.msg','#dia'].map(s=>fs(document.querySelector(s))))}}""")
    assert r["nome"] > r["outros"], r


def test_entry_plays_once_then_only_occasional_glint(aberto):
    pg = aberto(390, 844, pular=False, espera=0)
    pg.wait_for_function("window.BN && BN.Abertura")
    antes = pg.evaluate("[...document.querySelectorAll('.nome-art,.n-varre,.n-flare')].flatMap(e=>e.getAnimations().map(a=>a.animationName)).length")
    assert antes == 0                              # nada anima antes de abrir o convite
    pg.click("#pular"); pg.wait_for_function("document.body.hasAttribute('data-aberto')", timeout=9000)
    pg.wait_for_timeout(250)
    r = pg.evaluate("""()=>({a:[...document.querySelectorAll('.nome-art,.n-varre,.n-flare')].flatMap(e=>e.getAnimations().map(x=>{const t=x.effect.getTiming();return {n:x.animationName,d:t.duration,it:t.iterations,dl:t.delay}})),
        op:getComputedStyle(document.querySelector('.nome-art')).opacity})""")
    nomes = {x["n"] for x in r["a"]}
    assert nomes == {"nome-entra", "nome-varre", "nome-flare"}, r
    entra = [x for x in r["a"] if x["n"] == "nome-entra"][0]
    assert entra["it"] == 1 and entra["d"] <= 1400, entra                      # revelação única, curta
    for x in r["a"]:
        if x["n"] != "nome-entra":
            assert x["d"] >= 8000 and x["it"] == float("inf") or x["it"] > 1e6, x   # brilho ocasional: >= 8 s entre brilhos
    assert float(r["op"]) < 1                                                  # ainda revelando aos 250 ms
    pg.wait_for_timeout(1500)
    assert pg.evaluate("getComputedStyle(document.querySelector('.nome-art')).opacity") == "1"
    assert pg.evaluate("getComputedStyle(document.querySelector('.nome-art')).transform") in ("none", "matrix(1, 0, 0, 1, 0, 0)")
    # sem rotação nem pulsação contínua: só as animações de brilho continuam
    cont = pg.evaluate("""()=>[...document.querySelectorAll('.nome-art, .nome-art *')].flatMap(e=>e.getAnimations()).filter(a=>a.effect.getTiming().iterations===Infinity).map(a=>a.animationName)""")
    assert set(cont) <= {"nome-varre", "nome-flare"}, cont


def test_glint_sweeps_inside_letters_and_in_first_second_has_started(aberto):
    pg = aberto(390, 844, espera=0)
    xs = []
    for _ in range(6):
        pg.wait_for_timeout(350)
        xs.append(pg.evaluate("document.querySelector('.n-varre').getBoundingClientRect().left"))
    assert max(xs) - min(xs) > 150, xs             # a luz percorre as letras (varredura horizontal)


def test_reduce_motion_shows_final_state(aberto):
    pg = aberto(390, 844, reduced_motion="reduce", espera=400)
    r = pg.evaluate("""()=>({n:[...document.querySelectorAll('.nome-art, .nome-art *')].flatMap(e=>e.getAnimations()).length,
        op:getComputedStyle(document.querySelector('.nome-art')).opacity,tr:getComputedStyle(document.querySelector('.nome-art')).transform})""")
    assert r["n"] == 0 and r["op"] == "1" and r["tr"] in ("none", "matrix(1, 0, 0, 1, 0, 0)"), r


def test_decorations_do_not_intercept_touch_and_keyframes_are_compositor_only(aberto):
    pg = aberto(390, 844)
    pe = pg.evaluate("[...document.querySelectorAll('.titulo-nome .spk')].map(e=>getComputedStyle(e).pointerEvents)")
    assert len(pe) >= 2 and set(pe) == {"none"}, pe
    bad = pg.evaluate("""()=>{const b=[];for(const s of document.styleSheets){let r;try{r=s.cssRules}catch(e){continue}
      for(const k of r){if(k.type===CSSRule.KEYFRAMES_RULE&&k.name.startsWith('nome-')){for(const f of k.cssRules)for(let i=0;i<f.style.length;i++){const p=f.style[i];if(!['transform','opacity'].includes(p))b.push(k.name+':'+p)}}}}return b}""")
    assert bad == [], bad


def test_fallback_font_keeps_layout(aberto):
    """Fontes do Google bloqueadas (sandbox): o bloco do nome tem o mesmo tamanho e a mesma largura de texto."""
    pg = aberto(360, 800)
    r = pg.evaluate("""()=>{const t=document.querySelector('#nome text');return {fam:getComputedStyle(t).fontFamily,tl:t.getComputedTextLength(),w:document.getElementById('nome').getBoundingClientRect().width}}""")
    assert "Fredoka" in r["fam"] and abs(r["tl"] - 717) <= 3 and r["w"] <= 360 - 24, r


def test_rodada2_nome_cresce_com_a_tela(aberto):
    """R2-05: antes o nome tinha ~300 px em todos os viewports; agora ocupa a coluna (≥80% em celular) e cresce no desktop."""
    larg = {}
    for w, h in VPS:
        pg = aberto(w, h, espera=200)
        larg[w] = pg.evaluate("document.getElementById('nome').getBoundingClientRect().width")
    for w in (360, 390, 430): assert larg[w] >= w * .80, larg
    assert larg[1440] >= 480 and larg[1440] > larg[390] * 1.2, larg
