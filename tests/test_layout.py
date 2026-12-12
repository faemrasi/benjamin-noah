import re
from urllib.parse import urlparse, parse_qs
from conftest import fake_now

def test_four_moments_only(aberto):
    pg = aberto()
    assert pg.evaluate("[...document.querySelectorAll('#page > section')].map(s=>s.id)") == ["volta", "benjamin-sec", "festa"]
    t = pg.inner_text("body")
    for gone in ("Capítulo", "CAPÍTULO", "MISSÃO", "Controle da missão", "Tripulante", "Coordenadas", "Rever abertura", "embarque"):
        assert gone not in t, gone
    assert pg.locator("#benjamin").count() == 1 and pg.locator("img").count() == 1      # personagem não se repete

def test_page_much_shorter(aberto, viewports):
    for vp in ("390x844", "360x800", "1440x900"):
        w, h = viewports[vp]; pg = aberto(w, h)
        r = pg.evaluate("document.documentElement.scrollHeight/innerHeight"); assert r <= 3.3, (vp, r)

def test_name_on_first_screen(aberto):
    pg = aberto(); b = pg.locator("#nome").bounding_box(); assert b["y"] < 844, b

def test_benjamin_img_intact(aberto):
    pg = aberto()
    r = pg.evaluate("""()=>{const im=document.getElementById('benjamin');const bad=[];let e=im;
      while(e&&e!==document.body){const c=getComputedStyle(e);if(c.filter!=='none')bad.push(e.className||e.id);if(c.mixBlendMode!=='normal')bad.push('blend');e=e.parentElement}
      return {src:im.getAttribute('src'),nw:im.naturalWidth,op:getComputedStyle(im).opacity,bad}}""")
    assert r["src"] == "assets/benjamin.webp" and r["nw"] >= 1200 and r["op"] == "1" and r["bad"] == [], r

def test_gold_one_and_name(aberto):
    pg = aberto()
    assert pg.locator("#um .ext").count() >= 6 and pg.locator("#um .brilho").count() == 1      # número 1 premium: extrusão + brilho ocasional
    r = pg.evaluate("(()=>{const n=document.getElementById('nome'),c=getComputedStyle(n),t=n.querySelector('text');return [c.fontFamily,t.getAttribute('fill')||getComputedStyle(t).fill,n.tagName,n.dataset.t,n.textContent.trim(),n.getAttribute('aria-label')]})()")
    assert r[0].startswith("Fredoka") and "nOuro" in r[1] and r[2] == "H1"      # degradê dourado (SVG em camadas, texto real)
    assert r[3] == r[4] == r[5] == "Benjamin Noah"                               # h1 semântico: texto real uma só vez, aria-label e data-t
    assert pg.locator("#benjamin-sec").get_by_text("Há quase um ano, uma pequena estrela chegou para iluminar o nosso universo.", exact=False).is_visible()

PERMITIDAS = {"flutua", "flutua2", "cintila", "deriva-neb", "giro", "respira", "gira", "chama", "sopro", "brilho", "varre", "nome-varre", "nome-flare"}

def test_motion_budget(aberto):
    pg = aberto(espera=1500)
    r = pg.evaluate("""()=>document.getAnimations().filter(a=>a.playState==='running'&&a.effect.getTiming().iterations===Infinity).map(a=>({n:a.animationName,t:a.effect.target&&a.effect.target.closest&&(a.effect.target.closest('.info,#count,.btn-sec,.msg,.assin,.fim,.titulo,.sub,.prazo-txt,#frase')?'texto':'ok'),p:a.effect.pseudoElement}))""")
    nomes = {x["n"] for x in r}
    assert nomes <= PERMITIDAS, nomes - PERMITIDAS
    assert len(r) <= 34, len(r)                                  # orçamento de animações contínuas
    assert all(x["t"] != "texto" or x["p"] for x in r), r       # texto e botões não se mexem (só o brilho do botão principal, em pseudo-elemento)
    assert pg.evaluate("document.querySelectorAll('.foguete,.cad').length") == 0   # foguete e cadente são ocasionais, não contínuos

def test_continuous_motion_stays_in_decor_and_benjamin(aberto):
    pg = aberto(espera=1200)
    alvos = pg.evaluate("""()=>[...new Set(document.getAnimations().filter(a=>a.effect.getTiming().iterations===Infinity).map(a=>{const t=a.effect.target;return t.closest('#fundo,#orbes')?'fundo':t.closest('.stage,.titulo-nome,.aninho')?'benjamin':t.closest('#orbita')?'orbita':t.closest('#wa')?'botao':'outro'}))].sort()""")
    assert set(alvos) <= {"fundo", "benjamin", "orbita", "botao"}, alvos

def test_orbitron_only_in_countdown(aberto):
    pg = aberto()
    bad = pg.evaluate("""()=>[...document.querySelectorAll('#page *')].filter(e=>e.childElementCount===0&&e.textContent.trim()&&getComputedStyle(e).fontFamily.startsWith('Orbitron')&&!e.closest('#count')&&!(e.classList.contains('u')&&e.textContent.trim().length<=5)).map(e=>e.textContent.trim().slice(0,20))""")
    assert bad == [], bad

def test_event_info_compact_and_complete(aberto):
    pg = aberto(); f = pg.locator("#festa"); t = f.inner_text()
    for s in ("22/01/2027", "sexta-feira", "18h", "Alcântara's Festas & Eventos", "Av. João Liberato, 610 — Caranã, Boa Vista — RR, CEP 69311-107",
              "Confirme sua presença até 12/01/2027."):
        assert s in t, s
    assert pg.locator("#count").bounding_box()["height"] <= 110

def test_rsvp_is_main_action(aberto):
    pg = aberto(); pg.locator("#wa").scroll_into_view_if_needed()
    wa, mp, cal = (pg.locator(s).bounding_box() for s in ("#wa", "#map", "#cal"))
    assert wa["width"] > mp["width"] and wa["height"] >= mp["height"] and abs(mp["y"] - cal["y"]) < 4, (wa, mp, cal)
    assert pg.evaluate("getComputedStyle(document.getElementById('wa')).backgroundImage") != "none"
    assert "255, 200, 61" in pg.evaluate("getComputedStyle(document.getElementById('wa')).backgroundImage")          # ouro maciço = ação principal
    assert "255, 200, 61)" not in pg.evaluate("getComputedStyle(document.getElementById('map')).backgroundImage").split("),")[0]   # secundários: vidro azul com filete
    u = urlparse(pg.get_attribute("#wa", "href")); q = parse_qs(u.query)["text"][0]
    assert u.netloc == "wa.me" and u.path == "/5592991528911" and q == "Olá! Confirmo minha presença na missão especial de 1 aninho do Benjamin Noah! 🚀\nNome: \nQuantas pessoas: "
    assert pg.get_attribute("#map", "href") == "https://maps.app.goo.gl/3s75SvYQvBAu6dHVA?g_st=ac"
    qc = parse_qs(urlparse(pg.get_attribute("#cal", "href")).query); assert qc["dates"] == ["20270122T180000/20270122T220000"] and qc["ctz"] == ["America/Boa_Vista"]
    for s in ("#wa", "#map", "#cal"): assert pg.get_attribute(s, "target") == "_blank" and "noopener" in pg.get_attribute(s, "rel")

def test_deadline_notice(aberto):
    pg = aberto(init=fake_now("2027-01-05T10:00:00-04:00")); assert not pg.locator("#prazo").is_visible()
    pg = aberto(init=fake_now("2027-01-13T10:00:00-04:00"))
    assert pg.locator("#prazo").is_visible() and pg.inner_text("#prazo").strip() == "O prazo regular de confirmação foi encerrado em 12/01/2027."
    assert pg.locator("#wa").is_enabled()
    fs = lambda s: pg.evaluate("s=>parseFloat(getComputedStyle(document.querySelector(s)).fontSize)", s); assert fs("#prazo") < fs("#wa")

def test_countdown_states(aberto):
    pg = aberto(init=fake_now("2027-01-10T12:00:00-04:00")); t = pg.inner_text("#count").lower()
    assert re.search(r"12\s*dias", t) and all(k in t for k in ("horas", "min", "seg")), t
    assert pg.evaluate("getComputedStyle(document.querySelector('#count .cd b')).fontFamily").startswith("Orbitron")
    pg = aberto(init=fake_now("2027-01-22T12:00:00-04:00")); assert "Hoje é o dia" in pg.inner_text("#count")
    pg = aberto(init=fake_now("2027-01-23T12:00:00-04:00")); assert "já passou" in pg.inner_text("#count")

def test_countdown_updates_in_place(aberto):
    pg = aberto(init=fake_now("2027-01-10T12:00:00-04:00", corre=True))
    pg.evaluate("window.__n=document.querySelector('#count .cd-s b');window.__v=window.__n.textContent"); pg.wait_for_timeout(2200)
    assert pg.evaluate("window.__n===document.querySelector('#count .cd-s b') && window.__n.textContent!==window.__v")

def test_wa_click_never_sends(make_page, site_url):
    from conftest import FORCE8
    pg = make_page(390, 844); seen = []
    pg.context.route("**/wa.me/**", lambda r: (seen.append(r.request.url), r.fulfill(status=200, body="stub", content_type="text/html")))
    pg.add_init_script(FORCE8); pg.goto(site_url); pg.wait_for_function("window.BN && BN.Abertura"); pg.click("#pular")
    pg.wait_for_function("document.body.hasAttribute('data-aberto')"); assert seen == []
    with pg.context.expect_page() as np: pg.locator("#wa").click()
    np.value.wait_for_load_state(); assert len(seen) == 1 and "wa.me/5592991528911" in seen[0]

def test_closing_copy(aberto):
    pg = aberto(); t = pg.inner_text("#festa")
    assert "Nosso universo ficará ainda mais especial com a sua presença!" in t and "Família do Benjamin Noah." in t

def test_essential_info_without_js(make_page, site_url):
    pg = make_page(390, 844, java_script_enabled=False); pg.goto(site_url); t = pg.inner_text("#page").lower()
    for s in ("22/01/2027", "18h", "alcântara's festas & eventos", "av. joão liberato, 610", "confirme sua presença até 12/01/2027.", "confirmar presença"):
        assert s in t, s
    assert pg.locator("#wa").is_visible() and not pg.locator("#intro").is_visible()

def test_no_overflow_all_viewports(aberto, viewports):
    for vp, (w, h) in viewports.items():
        pg = aberto(w, h); assert pg.evaluate("document.documentElement.scrollWidth-innerWidth") <= 1, vp
        r = pg.evaluate("[...document.querySelectorAll('#page *')].filter(e=>e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).overflowX!=='visible'&&e.clientWidth>0&&!e.classList.contains('bola')).map(e=>e.id||e.className)")
        assert r == [], (vp, r)

# ---------- v3: tipografia, composição e compacidade ----------
def test_typography_highlights_and_ornaments(aberto):
    pg = aberto()
    assert pg.locator(".dest").count() >= 4                                           # palavras-chave em destaque
    assert pg.inner_text(".aninho").strip() == "1 aninho" and pg.locator(".spk").count() >= 8     # ornamentos de 4 pontas
    assert pg.inner_text("#festa .titulo").strip() == "Prepare-se para uma aventura espacial!"
    assert pg.inner_text("#festa .fim").strip() == "Nosso universo ficará ainda mais especial com a sua presença!"
    for s in (".titulo", ".fim", ".msg"):
        assert pg.locator(s).count() == 1, s

def test_phrases_not_repeated(aberto):
    pg = aberto(); t = pg.evaluate("document.getElementById('page').innerText").lower()
    for f in ("minha primeira volta ao sol", "prepare-se para uma aventura espacial", "nosso universo ficará ainda mais especial", "1 aninho"):
        assert t.count(f) == 1, (f, t.count(f))          # nada de texto repetido (a mensagem diz "primeira volta ao Sol" em minúscula dentro de outra frase)

def test_name_is_the_biggest_text_and_accessible(aberto):
    pg = aberto(390, 844)
    r = pg.evaluate("""()=>{const fs=e=>parseFloat(getComputedStyle(e).fontSize);
      return {nome:fs(document.getElementById('nome')),outros:Math.max(...['.titulo','#frase','.fim','.msg','#dia'].map(s=>fs(document.querySelector(s)))),w:document.getElementById('nome').getBoundingClientRect().width}}""")
    assert r["nome"] >= r["outros"] and r["w"] <= 358 + 2, r
    assert pg.get_by_role("heading", level=1).inner_text().strip() == "Benjamin Noah"
    assert pg.get_by_role("heading", level=1, name="Benjamin Noah").count() == 1

def test_stage_has_two_small_planets_and_gold_stars(aberto):
    pg = aberto()
    assert pg.locator(".stage .mini").count() == 2 and pg.locator(".stage > .spk").count() == 4
    assert pg.evaluate("[...document.querySelectorAll('.stage .mini,.stage .spk')].every(e=>getComputedStyle(e).pointerEvents!=='x')")
    # nada decorativo cobre a imagem do Benjamin com opacidade: a imagem continua por cima das camadas de luz
    z = pg.evaluate("(()=>{const i=document.getElementById('benjamin').closest('.flutua');return [...document.querySelectorAll('.stage > .luz,.stage > .mini,.stage > .spk')].every(e=>e.compareDocumentPosition(i)&Node.DOCUMENT_POSITION_FOLLOWING)})()")
    assert z

def test_page_stays_compact_with_richer_art(aberto):
    pg = aberto(390, 844); r = pg.evaluate("document.documentElement.scrollHeight/innerHeight"); assert r <= 2.45, r
    pg = aberto(1440, 900); r = pg.evaluate("document.documentElement.scrollHeight/innerHeight"); assert r <= 2.6, r

def test_info_surfaces_are_themed_and_legible(aberto):
    pg = aberto(); pg.locator("#festa").scroll_into_view_if_needed()
    r = pg.evaluate("""()=>({med:document.querySelectorAll('.info .med').length,bg:getComputedStyle(document.querySelector('.info')).backgroundImage,cd:document.querySelectorAll('.cd').length})""")
    assert r["med"] == 2 and "linear-gradient" in r["bg"] and r["cd"] == 4, r
    # contraste do texto informativo sobre o card (azul escuro): claro (#FFF5DC) sobre ≤ #183880
    assert pg.evaluate("getComputedStyle(document.querySelector('.info b')).color") == "rgb(255, 245, 220)"
