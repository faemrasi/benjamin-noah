import pytest
from conftest import FORCE8

CORES = lambda c: f"Object.defineProperty(navigator,'hardwareConcurrency',{{get:()=>{c}}});"

def espera_bn(pg):
    pg.wait_for_function("window.BN && BN.Espaco && BN.Abertura")

# ---------- camadas e quantidade adaptativa ----------
@pytest.mark.parametrize("cores,w,esperado", [
    (2, 390, dict(longe=36, media=12, grande=4, poeira=0)),
    (8, 390, dict(longe=70, media=24, grande=7, poeira=12)),
    (8, 1440, dict(longe=120, media=40, grande=10, poeira=22)),
])
def test_camadas_adaptativas(make_page, site_url, cores, w, esperado):
    pg = make_page(w, 844); pg.add_init_script(CORES(cores)); pg.goto(site_url); espera_bn(pg)
    assert pg.evaluate("BN.Espaco.camadas()") == esperado

def test_cinco_camadas_de_profundidade(aberto):
    pg = aberto()
    c = pg.evaluate("BN.Espaco.camadas()")
    assert all(c[k] > 0 for k in ("longe", "media", "grande", "poeira")), c      # distantes, médias, grandes douradas, poeira
    assert pg.evaluate("document.querySelectorAll('#fundo .neb').length") >= 3          # nebulosas
    assert pg.evaluate("document.querySelectorAll('#orbes .planeta').length") == 3      # planetas

def test_ceu_desenha_pixels_claros(aberto):
    pg = aberto(); pg.wait_for_timeout(400)
    n = pg.evaluate("""()=>{const c=document.getElementById('sky');const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let k=0;for(let i=3;i<d.length;i+=4)if(d[i]>120)k++;return k}""")
    assert n > 150, n          # estrelas de fato desenhadas (não só pontos quase invisíveis)

def test_reduced_motion_ceu_estatico(make_page, site_url):
    pg = make_page(390, 844, reduced_motion="reduce"); pg.add_init_script(FORCE8); pg.goto(site_url); espera_bn(pg)
    pg.wait_for_timeout(300)
    assert pg.evaluate("BN.Espaco.running()") is False and pg.evaluate("BN.Espaco.estatico()") is True
    n = pg.evaluate("""()=>{const c=document.getElementById('sky');const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let k=0;for(let i=3;i<d.length;i+=4)if(d[i]>60)k++;return k}""")
    assert n > 150, n          # o céu existe, só não se mexe
    assert pg.evaluate("BN.Espaco.foguete({forcar:true})") is False
    assert pg.evaluate("BN.Espaco.cadente()") is False

def test_pausa_com_aba_oculta(aberto):
    pg = aberto(); assert pg.evaluate("BN.Espaco.running()") is True
    pg.evaluate("BN.Espaco.foguete({forcar:true})")
    assert pg.evaluate("document.querySelectorAll('.foguete').length") == 1
    pg.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});document.dispatchEvent(new Event('visibilitychange'))")
    assert pg.evaluate("BN.Espaco.running()") is False
    assert pg.evaluate("document.querySelectorAll('.foguete').length") == 0      # nada fica voando escondido
    assert pg.evaluate("BN.Espaco.agendado()") is False                          # sem timers pendentes
    pg.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>false});document.dispatchEvent(new Event('visibilitychange'))")
    assert pg.evaluate("BN.Espaco.running()") is True and pg.evaluate("BN.Espaco.agendado()") is True

# ---------- planetas: lateralidade, riqueza e não interferência ----------
def test_planetas_ricos_e_laterais(aberto):
    pg = aberto(390, 844)
    info = pg.evaluate("""()=>[...document.querySelectorAll('#orbes .planeta')].map(p=>{const r=p.getBoundingClientRect(),W=innerWidth;const fora=Math.max(0,-r.left)+Math.max(0,r.right-W);
      const b=p.querySelector('.bola');return {w:r.width,fora:fora/r.width,bola:getComputedStyle(b).backgroundImage.split('gradient').length-1,pe:getComputedStyle(p).pointerEvents}})""")
    assert len(info) == 3
    for i in info:
        assert i["fora"] >= .3, info              # predominantemente nas laterais (parcialmente fora da tela)
        assert i["bola"] >= 3, info               # luz + textura + sombra: não é um círculo chapado
        assert i["pe"] == "none"
    assert pg.evaluate("!!document.querySelector('#orbes .planeta .anel')")

def test_camadas_decorativas_nao_capturam_toque(aberto):
    pg = aberto()
    pg.evaluate("BN.Espaco.foguete({forcar:true})")
    r = pg.evaluate("""()=>['#fundo','#sky','#orbes','.foguete'].map(s=>{const e=document.querySelector(s);return [s,getComputedStyle(e).pointerEvents,+getComputedStyle(e).zIndex||0]})""")
    for s, pe, z in r: assert pe == "none" and z < 5, r      # abaixo de #page (z-index 5)

# ---------- parallax ----------
def test_parallax_discreto_um_unico_listener(make_page, site_url):
    pg = make_page(390, 844)
    pg.add_init_script(FORCE8 + "window.__sc=[];const _a=window.addEventListener;window.addEventListener=function(t,f,o){if(t==='scroll')window.__sc.push(o&&o.passive===true);return _a.apply(this,arguments)};")
    pg.goto(site_url); espera_bn(pg); pg.click("#pular"); pg.wait_for_function("document.body.hasAttribute('data-aberto')")
    assert pg.evaluate("window.__sc") == [True]          # exatamente um, passivo
    p0 = pg.evaluate("getComputedStyle(document.querySelector('#orbes .p1')).getPropertyValue('--py')")
    pg.evaluate("document.documentElement.style.scrollBehavior='auto';window.scrollTo(0,900)"); pg.wait_for_timeout(200)
    p1 = pg.evaluate("getComputedStyle(document.querySelector('#orbes .p1')).getPropertyValue('--py')")
    assert p0 != p1 and abs(float(p1.replace('px', ''))) <= 150          # discreto: no máximo ~150 px

def test_sem_parallax_em_movimento_reduzido(make_page, site_url):
    pg = make_page(390, 844, reduced_motion="reduce")
    pg.add_init_script(FORCE8 + "window.__sc=0;const _a=window.addEventListener;window.addEventListener=function(t){if(t==='scroll')window.__sc++;return _a.apply(this,arguments)};")
    pg.goto(site_url); espera_bn(pg); pg.keyboard.press("Escape"); pg.wait_for_timeout(300)
    assert pg.evaluate("window.__sc") == 0

# ---------- foguetes ----------
def voo(pg, n=8):
    """Amostra posição/tamanho do foguete ao longo do voo."""
    pg.evaluate("window.__am=[];window.__bl=null")
    pontos = []
    for _ in range(n):
        pg.wait_for_timeout(450)
        pontos.append(pg.evaluate("""()=>{const f=document.querySelector('.foguete');if(!f)return null;const r=f.getBoundingClientRect();
          const q=[...document.querySelectorAll('.nome,.aninho,#benjamin,#um,.msg,.info,#count,.prazo-txt,.btn-principal,.acoes,.titulo,.sub,.fim,.assin,#frase,#contador,#orbita .mes text,#orbita .mes circle,#terra')];
          const col=q.filter(e=>{const b=e.getBoundingClientRect();return b.width&&b.height&&!(r.right<b.left||r.left>b.right||r.bottom<b.top||r.top>b.bottom)}).map(e=>e.className||e.id||e.tagName);
          return {cx:r.left+r.width/2,cy:r.top+r.height/2,w:r.width,op:+getComputedStyle(f).opacity,col}}"""))
    return [p for p in pontos if p]

def test_foguete_voa_nas_laterais_sem_tocar_no_conteudo(aberto):
    pg = aberto(1440, 900); pg.evaluate("document.documentElement.style.scrollBehavior='auto';document.getElementById('benjamin-sec').scrollIntoView({block:'center'})"); pg.wait_for_timeout(200)
    assert pg.evaluate("BN.Espaco.foguete()") is True
    assert pg.evaluate("BN.Espaco.foguete()") is False          # um por vez
    pts = voo(pg, 8); assert len(pts) >= 4
    W = 1440
    for p in pts:
        assert p["cx"] < .20 * W or p["cx"] > .80 * W, p      # faixa lateral
        assert p["col"] == [], p                              # nunca sobre texto, botão ou imagem
    assert any(p["op"] > .5 for p in pts)

def test_foguete_celular_respeita_lacunas(aberto):
    pg = aberto(390, 844); pg.evaluate("document.documentElement.style.scrollBehavior='auto';document.getElementById('benjamin-sec').scrollIntoView({block:'center'})"); pg.wait_for_timeout(250)
    assert pg.evaluate("BN.Espaco.foguete()") is True
    pts = voo(pg, 6)
    for p in pts:
        assert p["cx"] < 390 * .12 or p["cx"] > 390 * .88, p
        assert p["col"] == [], p

def test_foguete_nao_lanca_quando_a_faixa_esta_ocupada(aberto):
    pg = aberto(390, 844)
    # conteúdo importante ocupando a tela inteira (como o card de informações + botões): nenhuma faixa livre
    pg.evaluate("""()=>{const d=document.createElement('div');d.className='info';d.id='bloqueio';d.style.cssText='position:fixed;left:0;right:0;top:-80px;bottom:-80px;z-index:6;pointer-events:none';document.body.appendChild(d)}""")
    assert pg.evaluate("BN.Espaco.foguete()") is False
    assert pg.evaluate("document.querySelectorAll('.foguete').length") == 0
    pg.evaluate("document.getElementById('bloqueio').remove()")

def test_foguete_na_festa_so_voa_em_lacunas(aberto):
    pg = aberto(390, 844)
    pg.evaluate("document.documentElement.style.scrollBehavior='auto';document.getElementById('festa').scrollIntoView({block:'center'})"); pg.wait_for_timeout(250)
    if pg.evaluate("BN.Espaco.foguete()"):
        for p in voo(pg, 6): assert p["col"] == [], p

def test_foguete_some_ao_terminar_e_trajetorias_variam(aberto):
    pg = aberto(1440, 900); pg.evaluate("document.documentElement.style.scrollBehavior='auto';document.getElementById('benjamin-sec').scrollIntoView({block:'center'})")
    rotas = set()
    for _ in range(6):
        pg.evaluate("window.__rt=null")
        assert pg.evaluate("BN.Espaco.foguete({duracao:700})") is True
        rotas.add(pg.evaluate("BN.Espaco.ultimaRota()"))
        pg.wait_for_function("document.querySelectorAll('.foguete').length===0", timeout=4000)
    assert len(rotas) >= 3, rotas          # lado/sentido/curva variam

def test_foguete_agenda_naturalmente(aberto):
    pg = aberto(1440, 900, init="window.__fogMs=[300,500];")
    pg.evaluate("document.documentElement.style.scrollBehavior='auto';document.getElementById('benjamin-sec').scrollIntoView({block:'center'})")
    pg.wait_for_function("BN.Espaco.lancados()>=1", timeout=6000)

# ---------- estrelas cadentes ----------
def test_estrela_cadente_aparece_e_some(aberto):
    pg = aberto(); assert pg.evaluate("BN.Espaco.cadente()") is True
    assert pg.evaluate("document.querySelectorAll('.cad').length") == 1
    pg.wait_for_function("document.querySelectorAll('.cad').length===0", timeout=4000)

# ---------- robustez (navegador interno do WhatsApp, aparelhos antigos) ----------
def test_sem_web_animations_o_convite_segue_completo(make_page, site_url):
    pg = make_page(390, 844); erros = []; pg.on("pageerror", lambda e: erros.append(str(e)))
    pg.add_init_script(FORCE8 + "delete Element.prototype.animate;window.__orbMs=1500;")
    pg.goto(site_url); espera_bn(pg); pg.click("#pular"); pg.wait_for_function("BN.Orbita.estado()==='fim'", timeout=9000); pg.wait_for_timeout(300)
    assert pg.evaluate("BN.Espaco.foguete({forcar:true})") is False          # sem WAAPI não lança foguete
    assert pg.evaluate("document.querySelectorAll('#celebra *').length") == 0
    assert pg.inner_text("#frase").strip() == "Minha primeira volta ao Sol" and pg.locator("#wa").is_visible()
    assert erros == [], erros

def test_sem_canvas_o_convite_segue_completo(make_page, site_url):
    pg = make_page(390, 844); erros = []; pg.on("pageerror", lambda e: erros.append(str(e)))
    pg.add_init_script(FORCE8 + "HTMLCanvasElement.prototype.getContext=function(){return null};window.__orbMs=1500;")
    pg.goto(site_url); espera_bn(pg); pg.click("#pular"); pg.wait_for_function("BN.Orbita.estado()==='fim'", timeout=9000)
    assert pg.locator("#wa").is_visible() and erros == [], erros

def test_ceu_acompanha_redimensionamento_sem_embaralhar(aberto):
    pg = aberto(390, 844)
    a = pg.evaluate("JSON.stringify(BN.Espaco.camadas())"); pg.set_viewport_size({"width": 390, "height": 760}); pg.wait_for_timeout(400)
    assert pg.evaluate("JSON.stringify(BN.Espaco.camadas())") == a and pg.evaluate("document.getElementById('sky').height") == 760

def test_botoes_nunca_sao_cobertos_pela_decoracao(aberto):
    pg = aberto(390, 844)
    pg.evaluate("BN.Espaco.foguete({forcar:true,duracao:8000});BN.Espaco.cadente()")
    pg.evaluate("document.documentElement.style.scrollBehavior='auto';document.getElementById('festa').scrollIntoView({block:'center'})"); pg.wait_for_timeout(300)
    for s in ("#wa", "#map", "#cal", "#som"):
        ok = pg.evaluate("""s=>{const e=document.querySelector(s),r=e.getBoundingClientRect();
          return [[.5,.5],[.15,.5],[.85,.5],[.5,.2],[.5,.8]].every(([a,b])=>{const t=document.elementFromPoint(r.left+r.width*a,r.top+r.height*b);return t&&(t===e||e.contains(t))})}""", s)
        assert ok, s
    pg.click("#cal", trial=True)         # o toque chega ao botão mesmo com foguete/cadente em cena
