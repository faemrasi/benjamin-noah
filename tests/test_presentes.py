import re
from urllib.parse import urlparse
from conftest import FORCE8

D = ".presentes"
TITULO, SUB = "Sugestões de presentes", "Algumas dicas para presentear o Benjamin"
ABERTO = "Presentes para o pequeno astronauta"
INTRO = "Sua presença já é um presente muito especial! Mas, caso queira presentear o Benjamin, preparamos algumas sugestões com carinho."
FIM = "Independentemente do presente, o que mais desejamos é ter você conosco nessa missão tão especial! 🚀"
NOTA = "Priorize brinquedos adequados à faixa etária, certificados pelo Inmetro quando aplicável e sem peças pequenas que possam oferecer riscos."
CATS = {
    "Roupinhas": ["Conjuntos infantis", "Camisetas", "Shorts e bermudas", "Macacões", "Pijamas", "Roupas de passeio", "Bodys infantis"],
    "Calçados": ["Tênis infantis", "Sandálias", "Sapatinhos confortáveis"],
    "Brinquedos": ["Brinquedos educativos", "Brinquedos sensoriais", "Blocos grandes de montar", "Brinquedos musicais", "Carrinhos infantis", "Brinquedos de encaixe",
                   "Brinquedos de empilhamento", "Cubos de atividades", "Bolas infantis", "Brinquedos de banho", "Brinquedos que estimulem a coordenação motora"],
    "Livrinhos infantis": ["Livros sensoriais", "Livros interativos", "Livros ilustrados", "Livros cartonados", "Livros de tecido", "Livros de banho"],
    "Outras sugestões": ["Toalhas infantis", "Mochilinhas", "Copos de treinamento", "Acessórios para alimentação", "Itens infantis personalizados"],
}
ABERTA = f"document.querySelector('{D}').open && document.querySelector('{D}').classList.contains('on')"
FECHADA = f"!document.querySelector('{D}').open && !document.querySelector('{D}').classList.contains('on')"
norm = lambda s: re.sub(r"\s+", " ", s).strip()

def abrir(pg):
    pg.locator(f"{D} > summary").click(); pg.wait_for_function(ABERTA); pg.wait_for_timeout(700)

def test_between_actions_and_closing_and_closed_by_default(aberto):
    pg = aberto()
    assert pg.locator(D).count() == 1 and pg.locator("details.presentes").count() == 1
    assert pg.evaluate(f"document.querySelector('{D}').open") is False
    assert pg.evaluate(f"(()=>{{const d=document.querySelector('{D}');return d.previousElementSibling.classList.contains('acoes')&&d.nextElementSibling.classList.contains('fim')&&d.parentElement.id==='festa'}})()")
    t = norm(pg.inner_text(D)); assert TITULO in t and SUB in t
    assert ABERTO not in t and INTRO not in t and "Camisetas" not in t        # corpo oculto enquanto fechado
    assert pg.locator("#festa .presentes .pr-t").inner_text() == TITULO and pg.locator("#festa .presentes .pr-s").inner_text() == SUB

def test_header_in_html_matches_config(aberto):
    pg = aberto()
    c = pg.evaluate("({t:BN.PRESENTES.titulo,s:BN.PRESENTES.subtitulo})")
    assert c == {"t": TITULO, "s": SUB}
    assert pg.locator(".pr-t").inner_text() == c["t"] and pg.locator(".pr-s").inner_text() == c["s"]

def test_open_close_by_click(aberto):
    pg = aberto(); abrir(pg)
    assert pg.is_visible(".pr-titulo")
    pg.locator(f"{D} > summary").click(); pg.wait_for_function(FECHADA, timeout=3000)
    assert not pg.is_visible(".pr-titulo")

def test_open_close_by_keyboard_enter_and_space(aberto):
    pg = aberto()
    pg.locator(f"{D} > summary").focus()
    for tecla in ("Enter", "Space"):
        pg.keyboard.press(tecla); pg.wait_for_function(ABERTA); pg.wait_for_timeout(650)
        assert pg.is_visible(".pr-titulo"), tecla
        pg.locator(f"{D} > summary").focus()        # a rolagem automática não tira o foco, mas garantimos
        pg.keyboard.press(tecla); pg.wait_for_function(FECHADA, timeout=3000)

def test_exact_official_texts_when_open(aberto):
    pg = aberto(); abrir(pg); t = norm(pg.inner_text(D))
    for s in (ABERTO, INTRO, FIM, NOTA, "Tamanho 2 ou 3 | G ou GG", "Numeração 17/18 ou superior", "Adequados para crianças de 12 meses ou mais"):
        assert s in t, s
    assert pg.evaluate("[...document.querySelectorAll('.pr-nome')].map(e=>e.textContent)") == list(CATS)
    for nome, itens in CATS.items():
        got = pg.evaluate("n=>[...[...document.querySelectorAll('.pr-cat')].find(c=>c.querySelector('.pr-nome').textContent===n).querySelectorAll('.pr-itens li')].map(l=>l.textContent)", nome)
        assert got == itens, (nome, got)
    assert pg.locator(".pr-cat").count() == 5 and pg.locator(".pr-cat svg").count() == 5      # um ícone por categoria
    assert pg.evaluate("[...document.querySelectorAll('.presentes svg')].filter(s=>s.closest('[aria-hidden=true]')===null).length") == 0

def test_sizes_are_gold_chips(aberto):
    pg = aberto(); abrir(pg)
    chips = pg.evaluate("[...document.querySelectorAll('.pr-chip')].map(e=>[e.textContent,getComputedStyle(e).backgroundImage,getComputedStyle(e).color])")
    assert [c[0] for c in chips] == ["2 ou 3", "G ou GG", "17/18 ou superior"], chips
    for _, bg, cor in chips:
        assert "255, 200, 61" in bg and cor == "rgb(26, 18, 4)"                      # dourado vibrante, texto escuro (contraste ≥7)
    f = lambda s: pg.evaluate("s=>parseFloat(getComputedStyle(document.querySelector(s)).fontSize)", s)
    assert f(".pr-chip") > f(".pr-itens li")                                            # tamanho tem mais peso que os itens comuns

def test_no_links_prices_inputs_or_modal(aberto):
    pg = aberto(); abrir(pg)
    assert pg.evaluate(f"document.querySelectorAll('{D} a,{D} input,{D} textarea,{D} select,{D} button,{D} [role=dialog],{D} a[href]').length") == 0
    t = pg.inner_text(D)
    assert not re.search(r"R\$|\d+[.,]\d{2}\b|https?:|www\.|reserv|comprar|pix", t, re.I), t
    assert pg.locator("dialog,[aria-modal=true]:visible").count() <= 1                 # só o #intro (já fechado) existe como diálogo

def test_closed_page_does_not_grow(aberto, viewports):
    for vp in ("320x568", "360x800", "390x844", "430x932", "1440x900"):
        w, h = viewports.get(vp) or tuple(int(x) for x in vp.split("x")); pg = aberto(w, h)
        a = pg.evaluate("document.documentElement.scrollHeight")
        pg.evaluate(f"document.querySelector('{D}').style.display='none'"); pg.wait_for_timeout(100)
        b = pg.evaluate("document.documentElement.scrollHeight")
        assert 0 < a - b <= 90, (vp, a - b)

def test_no_horizontal_scroll_closed_and_open(aberto):
    for w, h in ((320, 568), (360, 800), (390, 844), (430, 932), (768, 1024), (1440, 900), (1920, 1080)):
        pg = aberto(w, h); assert pg.evaluate("document.documentElement.scrollWidth-innerWidth") <= 1, (w, "fechado")
        abrir(pg); assert pg.evaluate("document.documentElement.scrollWidth-innerWidth") <= 1, (w, "aberto")
        over = pg.evaluate(f"[...document.querySelectorAll('{D} *')].filter(e=>e.getBoundingClientRect().right>innerWidth+1||e.getBoundingClientRect().left<-1).map(e=>e.className.baseVal??e.className)")
        assert over == [], (w, over)
        assert pg.errs == []

def test_touch_target_focus_visible_and_icon(aberto):
    pg = aberto(320, 568); b = pg.locator(f"{D} > summary").bounding_box(); assert b["height"] >= 44 and b["width"] >= 44
    for _ in range(12):
        pg.keyboard.press("Tab")
        if pg.evaluate(f"document.activeElement===document.querySelector('{D} > summary')"): break
    assert pg.evaluate(f"document.activeElement===document.querySelector('{D} > summary')")          # alcançável por Tab
    assert pg.evaluate(f"getComputedStyle(document.querySelector('{D} > summary')).outlineStyle") != "none"
    assert pg.evaluate(f"getComputedStyle(document.querySelector('{D} > summary'),null).outlineWidth") == "3px"
    assert pg.locator(f"{D} summary .pr-med.g svg").count() == 1 and pg.locator("#gPres").count() == 1      # presente dourado inline

def test_expansion_is_smooth_without_layout_jump(aberto):
    pg = aberto(390, 844); pg.locator(D).scroll_into_view_if_needed(); pg.wait_for_timeout(300)
    topo = lambda: pg.evaluate("(()=>{const r=document.querySelector('.presentes > summary').getBoundingClientRect();const a=document.getElementById('wa').getBoundingClientRect();return [Math.round(r.top-a.top),Math.round(r.height)]})()")
    antes = topo()
    pg.locator(f"{D} > summary").click()
    hs = []
    for _ in range(6): hs.append(pg.evaluate("document.querySelector('.pr-corpo').getBoundingClientRect().height")); pg.wait_for_timeout(70)
    assert hs == sorted(hs) and len(set(round(x) for x in hs)) >= 3, hs            # cresce gradualmente (não salta de 0 ao total)
    pg.wait_for_timeout(700); assert topo() == antes                                  # o cabeçalho não se move em relação ao botão
    trans = pg.evaluate("[...document.querySelectorAll('.pr-corpo,.pr-cont,.pr-seta')].map(e=>getComputedStyle(e).transitionProperty)")
    assert all(set(x.split(", ")) <= {"grid-template-rows", "opacity", "transform"} for x in trans), trans

def test_reduced_motion_has_no_animation(make_page, site_url):
    pg = make_page(390, 844, reduced_motion="reduce"); pg.errs = []
    pg.add_init_script(FORCE8); pg.goto(site_url); pg.wait_for_function("window.BN && BN.Abertura"); pg.click("#pular"); pg.wait_for_function("document.body.hasAttribute('data-aberto')")
    pg.wait_for_timeout(300)
    assert pg.evaluate("[...document.querySelectorAll('.pr-corpo,.pr-cont,.pr-seta')].every(e=>parseFloat(getComputedStyle(e).transitionDuration)===0)")
    pg.locator(f"{D} > summary").click(); pg.wait_for_function(ABERTA, timeout=300)            # imediato
    assert pg.evaluate("document.querySelector('.pr-corpo').getBoundingClientRect().height") > 300
    pg.locator(f"{D} > summary").click(); pg.wait_for_function(FECHADA, timeout=300)

def test_rsvp_maps_calendar_untouched(aberto):
    pg = aberto(); pg.locator("#wa").scroll_into_view_if_needed(); abrir(pg)
    assert pg.get_attribute("#map", "href") == "https://maps.app.goo.gl/3s75SvYQvBAu6dHVA?g_st=ac"
    assert urlparse(pg.get_attribute("#wa", "href")).path == "/5592991528911" and "calendar.google.com" in pg.get_attribute("#cal", "href")
    pg.evaluate("window.scrollTo(0,0)"); pg.locator("#wa").scroll_into_view_if_needed(); pg.wait_for_timeout(300)
    wa, sec = pg.locator("#wa").bounding_box(), pg.locator(f"{D} > summary").bounding_box()
    assert wa["height"] >= 56 and wa["width"] >= sec["width"] * .6 and "255, 200, 61" in pg.evaluate("getComputedStyle(document.getElementById('wa')).backgroundImage")
    assert "255, 200, 61)" not in pg.evaluate(f"getComputedStyle(document.querySelector('{D}')).backgroundImage").split("),")[0]    # o cartão não imita o botão dourado

def test_hidden_without_js(make_page, site_url):
    pg = make_page(390, 844, java_script_enabled=False); pg.goto(site_url)
    assert not pg.locator(D).is_visible() and pg.locator("#wa").is_visible()           # seção opcional: sem JS não aparece vazia


def test_rodada1_categorias_nao_ficam_sozinhas_em_768(make_page, site_url):
    """R1-01: em ≥600px 'Livrinhos' e 'Outras sugestões' dividem a mesma linha."""
    from conftest import FORCE8
    pg = make_page(768, 1024); pg.add_init_script(FORCE8); pg.goto(site_url)
    pg.click("#pular"); pg.wait_for_function("document.body.hasAttribute('data-aberto')"); pg.wait_for_timeout(500)
    pg.evaluate("document.querySelector('.presentes').open = true"); pg.wait_for_timeout(700)
    r = pg.evaluate("""() => { const t = n => document.querySelector('.pr-cat[data-cat='+n+']'); const a = t('livros') || t('livrinhos'), b = t('outras');
        const A = a.getBoundingClientRect(), B = b.getBoundingClientRect(); return [Math.abs(A.top - B.top), A.width, B.width]; }""")
    assert r[0] < 4 and r[1] < 600 and r[2] < 600
