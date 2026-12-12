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
    r = pg.evaluate("""()=>['#fundo','#sky','#orbes','#voo','.foguete'].map(s=>{const e=document.querySelector(s);return [s,getComputedStyle(e).pointerEvents,+getComputedStyle(e).zIndex||0]})""")
    for s, pe, z in r:
        assert pe == "none", r
        if s in ("#fundo", "#sky", "#orbes"): assert z < 5, r      # céu e planetas: abaixo de #page (z-index 5)
    assert dict((a, c) for a, b, c in r)["#voo"] == 6 and pg.evaluate("document.querySelector('#voo').parentNode===document.body")   # foguete: acima da página, abaixo do envelope (50)

# ---------- parallax ----------
def test_parallax_discreto_um_unico_listener(make_page, site_url):
    pg = make_page(390, 844)
    pg.add_init_script(FORCE8 + "window.__sc=[];const _a=window.addEventListener;window.addEventListener=function(t,f,o){if(t==='scroll')window.__sc.push(o&&o.passive===true);return _a.apply(this,arguments)};")
    pg.goto(site_url); espera_bn(pg); pg.click("#pular"); pg.wait_for_function("document.body.hasAttribute('data-aberto')")
    assert pg.evaluate("window.__sc") == [True]          # exatamente um, passivo
    p0 = pg.evaluate("getComputedStyle(document.querySelector('#orbes .p1')).getPropertyValue('--py')")
    pg.evaluate("document.documentElement.style.scrollBehavior='auto';window.scrollTo(0,900)")
    pg.wait_for_function("getComputedStyle(document.querySelector('#orbes .p1')).getPropertyValue('--py')!==''")
    p1 = pg.evaluate("getComputedStyle(document.querySelector('#orbes .p1')).getPropertyValue('--py')")
    assert p0 != p1 and abs(float(p1.replace('px', ''))) <= 150          # discreto: no máximo ~150 px

def test_sem_parallax_em_movimento_reduzido(make_page, site_url):
    pg = make_page(390, 844, reduced_motion="reduce")
    pg.add_init_script(FORCE8 + "window.__sc=0;const _a=window.addEventListener;window.addEventListener=function(t){if(t==='scroll')window.__sc++;return _a.apply(this,arguments)};")
    pg.goto(site_url); espera_bn(pg); pg.keyboard.press("Escape"); pg.wait_for_timeout(300)
    assert pg.evaluate("window.__sc") == 0

# ---------- foguetes: trajetórias determinísticas A/B/C ----------
import math
VPS = [(320, 568), (360, 800), (390, 844), (768, 1024), (1024, 768), (1440, 900), (1920, 1080)]
TRAJ = ("A", "B", "C")
SCROLL_TOP = "document.documentElement.style.scrollBehavior='auto';"
BLOQ_JS = "'.nome,.aninho,#benjamin,#um,.msg,.info,#count,.prazo-txt,.btn-principal,.acoes,.titulo,.sub,.fim,.assin,#frase,#contador,#orbita .mes text,#orbita .mes circle,#terra,.kicker'"

def traj(pg, nome):
    return pg.evaluate("n=>BN.Espaco.trajetoria(n)", nome)

def cobertura_visivel(pts, w, h):
    vis = [p for p in pts if -1 <= p["x"] <= w + 1 and -1 <= p["y"] <= h + 1]
    if not vis: return 0, 0
    xs = [min(max(p["x"], 0), w) for p in vis]; ys = [min(max(p["y"], 0), h) for p in vis]
    return (max(xs) - min(xs)) / w, (max(ys) - min(ys)) / h

def dang(a, b):
    d = (a - b + 180) % 360 - 180
    return abs(d)

@pytest.fixture
def espaco(make_page, site_url):
    def _e(w=390, h=844, **kw):
        pg = make_page(w, h, **kw); pg.add_init_script(FORCE8); pg.goto(site_url); espera_bn(pg)
        pg.wait_for_function("BN.Espaco.running()"); return pg
    return _e

@pytest.mark.parametrize("w,h", VPS)
@pytest.mark.parametrize("nome", TRAJ)
def test_trajetoria_cobre_a_tela(espaco, w, h, nome):
    pg = espaco(w, h); t = traj(pg, nome); pts = t["pontos"]
    assert len(pts) >= 12
    cx, cy = cobertura_visivel(pts, w, h)
    assert max(cx, cy) >= .6, (cx, cy)                                   # atravessa >=60% da largura ou da altura
    assert abs(t["cobertura"]["x"] - cx) < .05 and abs(t["cobertura"]["y"] - cy) < .05, (t["cobertura"], cx, cy)
    # determinística: duas chamadas iguais
    assert traj(pg, nome) == t

@pytest.mark.parametrize("w,h", VPS)
def test_trajetorias_extremos_e_formato(espaco, w, h):
    pg = espaco(w, h)
    A, B, C = (traj(pg, n)["pontos"] for n in TRAJ)
    # A: diagonal ascendente, embaixo-esquerda -> cima-direita (começa e termina fora da tela)
    assert A[0]["x"] < 0 and A[0]["y"] > h and A[-1]["x"] > w and A[-1]["y"] < 0
    assert all(A[i + 1]["y"] < A[i]["y"] and A[i + 1]["x"] > A[i]["x"] for i in range(len(A) - 1))      # sobe e avança sempre
    # B: travessia horizontal esq -> dir, com pequenas variações de altitude (sem sair da faixa média)
    assert B[0]["x"] < 0 and B[-1]["x"] > w
    ys = [p["y"] for p in B]; assert .2 * h < min(ys) and max(ys) < .85 * h and max(ys) - min(ys) > .02 * h
    assert all(B[i + 1]["x"] > B[i]["x"] for i in range(len(B) - 1))
    # C: entra pela lateral direita e sobe até o alto-esquerdo
    assert C[0]["x"] > w and C[-1]["x"] < 0 and C[-1]["y"] < .4 * h and C[0]["y"] > C[-1]["y"] + .3 * h
    assert all(C[i + 1]["x"] < C[i]["x"] for i in range(len(C) - 1))

@pytest.mark.parametrize("nome", TRAJ)
def test_trajetoria_rotacao_tangente_e_curva_suave(espaco, nome):
    pg = espaco(1440, 900); pts = traj(pg, nome)["pontos"]
    passos = []
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        esperado = math.degrees(math.atan2(b["y"] - a["y"], b["x"] - a["x"])) + 90      # nariz do SVG aponta para cima
        assert dang(pts[i]["ang"], esperado) < 14 or dang(pts[i + 1]["ang"], esperado) < 14, (i, pts[i]["ang"], esperado)
        passos.append(dang(pts[i]["ang"], pts[i + 1]["ang"]))
    assert max(passos) < 18, max(passos)          # sem quinas: a direção muda aos poucos

def test_orientacao_cardinal(espaco):
    pg = espaco(1440, 900)
    B = traj(pg, "B")["pontos"]; assert all(dang(p["ang"], 90) < 35 for p in B)       # voando para a direita: nariz para a direita
    A = traj(pg, "A")["pontos"]; assert all(0 < (p["ang"] % 360) < 90 for p in A)     # para cima e à direita
    C = traj(pg, "C")["pontos"]; assert all(250 < (p["ang"] % 360) < 360 for p in C)       # para a esquerda/cima e à esquerda

def test_trajetoria_acompanha_o_viewport_real(espaco):
    pg = espaco(390, 844); a = traj(pg, "B")
    pg.set_viewport_size({"width": 1440, "height": 900}); pg.wait_for_timeout(450)
    b = traj(pg, "B")
    assert a != b and b["pontos"][-1]["x"] > 1440 and a["pontos"][-1]["x"] < 1440      # recalculada a partir de W/H reais

# ---------- foguetes: variantes por lançamento ----------
@pytest.mark.parametrize("w,h", [(360, 800), (390, 844), (1440, 900)])
@pytest.mark.parametrize("nome", TRAJ)
def test_variantes_mantem_forma_cobertura_e_rotacao(espaco, w, h, nome):
    pg = espaco(w, h)
    vs = pg.evaluate("n=>Array.from({length:12},(_, i)=>BN.Espaco.trajetoria(n, 0, 0, i+1))", nome)
    assert len({tuple((p["x"], p["y"]) for p in v["pontos"][::16]) for v in vs}) >= 8          # variantes realmente diferentes
    assert vs == pg.evaluate("n=>Array.from({length:12},(_, i)=>BN.Espaco.trajetoria(n, 0, 0, i+1))", nome)      # determinísticas
    for v in vs:
        pts = v["pontos"]; assert len(pts) >= 12
        cx, cy = cobertura_visivel(pts, w, h); assert max(cx, cy) >= .6, (nome, cx, cy)
        a, z = pts[0], pts[-1]
        if nome == "A": assert (a["x"] < 0 or a["y"] > h) and (z["x"] > w or z["y"] < 0) and a["x"] < .5 * w and z["x"] > .5 * w
        if nome == "B": assert a["x"] < 0 and z["x"] > w and abs(a["y"] - z["y"]) <= .36 * h + 2 and all(dang(p["ang"], 90) < 60 for p in pts)
        if nome == "C": assert a["x"] > w and (z["x"] < 0 or z["y"] < 0) and z["x"] < .5 * w
        for i in range(len(pts) - 1):
            esperado = math.degrees(math.atan2(pts[i + 1]["y"] - pts[i]["y"], pts[i + 1]["x"] - pts[i]["x"])) + 90
            assert dang(pts[i]["ang"], esperado) < 16 or dang(pts[i + 1]["ang"], esperado) < 16     # rotação tangente
        assert max(dang(pts[i]["ang"], pts[i + 1]["ang"]) for i in range(len(pts) - 1)) < 12          # curva suave

def test_foguete_maior_no_celular_e_no_desktop(aberto):
    pg = aberto(390, 844); pg.evaluate("BN.Espaco.foguete({traj:'B'})")
    assert 44 <= pg.evaluate("parseFloat(document.querySelector('.foguete').style.width)") <= 48
    pg2 = aberto(1440, 900); pg2.evaluate("BN.Espaco.foguete({traj:'B'})")
    assert 44 <= pg2.evaluate("parseFloat(document.querySelector('.foguete').style.width)") <= 60 and pg2.evaluate("parseFloat(document.querySelector('.foguete').style.width)") > 44

# ---------- foguetes: voo real ----------
def amostra(pg, n=8, passo=420):
    """Amostra posição, rotação e opacidade reais do foguete ao longo do voo."""
    pts = []
    for _ in range(n):
        pg.wait_for_timeout(passo)
        pts.append(pg.evaluate("""()=>{const f=document.querySelector('.foguete');if(!f)return null;const r=f.getBoundingClientRect(),m=new DOMMatrix(getComputedStyle(f).transform);
          return {cx:r.left+r.width/2,cy:r.top+r.height/2,op:+getComputedStyle(f).opacity,rot:Math.atan2(m.b,m.a)*180/Math.PI}}"""))
    return [p for p in pts if p]

LEITURA_KF = """bq=>{const f=document.querySelector('.foguete');const a=f.getAnimations()[0],kf=a.effect.getKeyframes(),tam=parseFloat(f.style.width),hgt=tam*130/60,W=innerWidth,H=innerHeight;
  const blocos=[...document.querySelectorAll(bq.t)].map(e=>({r:e.getBoundingClientRect(),n:e.id||e.className})).filter(o=>o.r.width&&o.r.height);
  const ocultos=[...document.querySelectorAll(bq.o)].map(e=>({r:e.getBoundingClientRect(),n:e.id||e.className||e.tagName})).filter(o=>o.r.width&&o.r.height);
  const pts=kf.map(k=>{const m=/translate3d\\(([-\\d.]+)px,\\s*([-\\d.]+)px/.exec(k.transform);return {x:+m[1]+tam/2,y:+m[2]+hgt/2,op:+k.opacity,t:+k.computedOffset}});
  return {pts,W,H,dur:a.effect.getTiming().duration,easing:a.effect.getTiming().easing,tam,blocos:blocos.map(o=>[o.r.left,o.r.top,o.r.right,o.r.bottom]),ocultos:ocultos.map(o=>[o.r.left,o.r.top,o.r.right,o.r.bottom,o.n])}}"""
SEL = dict(t=".nome,.aninho,.msg,.info,#count,.prazo-txt,.sub,.fim,.assin,#frase,#contador,#orbita .mes text,.titulo,.kicker", o="#benjamin,#um,.btn-principal,.acoes,#wa,#map,#cal,#som")

def le_voo(pg, nome, pode_recusar=False):
    ok = pg.evaluate("n=>BN.Espaco.foguete({traj:n})", nome)
    if pode_recusar and not ok: return None          # R2-02: no fim da página o foguete só é lançado se for ser visto
    assert ok is True
    d = pg.evaluate(LEITURA_KF, SEL); pg.evaluate("BN.Espaco.stop();BN.Espaco.start()"); return d

def visivel(d):
    """Fração do voo (tempo; easing linear) com o foguete dentro da tela e opacidade >= .7, e maior trecho contínuo em segundos."""
    P = d["pts"]; assert d["easing"] == "linear"
    ok = lambda p: p["op"] >= .7 and 0 < p["x"] < d["W"] and 0 < p["y"] < d["H"]
    tot = run = mx = 0
    for a, b in zip(P, P[1:]):
        dt = b["t"] - a["t"]
        if ok(a) and ok(b): tot += dt; run += dt; mx = max(mx, run)
        else: run = 0
    return tot, mx * d["dur"] / 1000

def rola_para(pg, pos):
    pg.evaluate("p=>{document.documentElement.style.scrollBehavior='auto';const m=document.documentElement.scrollHeight-innerHeight;scrollTo(0,p==='topo'?0:p==='meio'?Math.round(m/2):m)}", pos); pg.wait_for_timeout(300)

@pytest.mark.parametrize("w,h", [(390, 844), (360, 800)])
def test_foguete_fica_bem_visivel_no_celular_em_qualquer_ponto_da_pagina(aberto, w, h):
    pg = aberto(w, h); fr = []; falhas = []; lancou = {'topo': 0, 'meio': 0, 'fim': 0}
    for pos in ("topo", "meio", "fim"):
        rola_para(pg, pos)
        for nome in TRAJ:
            d = le_voo(pg, nome, pode_recusar=True)
            if d is None: continue
            lancou[pos] += 1; f, trecho = visivel(d); fr.append(f)
            assert 4000 <= d["dur"] <= 7000
            if trecho < 1.0: falhas.append((pos, nome, round(f, 2), round(trecho, 2)))
            # rosto e botões nunca cobertos: opacidade 0 com o centro sobre eles; texto <= .35
            for p in d["pts"]:
                for (l, t, r, b, n) in d["ocultos"]:
                    if l < p["x"] < r and t < p["y"] < b: assert p["op"] <= .01, (pos, nome, n, p)
                for (l, t, r, b) in d["blocos"]:
                    if l < p["x"] < r and t < p["y"] < b: assert p["op"] <= .36, (pos, nome, p)
    assert lancou['topo'] >= 2 and lancou['meio'] >= 1, lancou          # R2-02: em cada posição ao menos uma trajetória é visível o bastante para lançar
    assert falhas == [], falhas                                        # todo voo tem um trecho contínuo >= 1,2 s com opacidade >= .7
    assert sum(fr) / len(fr) >= .45, (sum(fr) / len(fr), fr)         # fração visível média >= 45%

@pytest.mark.parametrize("nome", TRAJ)
def test_foguete_voa_pelo_meio_da_tela_na_orientacao_certa(espaco, nome):
    pg = espaco(1440, 900)          # envelope: sem blocos, cruza livre
    assert pg.evaluate("n=>BN.Espaco.foguete({traj:n,duracao:5000,forcar:true})", nome) is True
    assert pg.evaluate("document.querySelectorAll('#voo .foguete').length") == 1
    pts = amostra(pg, 10, 450); assert len(pts) >= 6
    assert any(.25 * 1440 < p["cx"] < .75 * 1440 and .2 * 900 < p["cy"] < .8 * 900 for p in pts), pts      # passa pelo meio da tela
    assert max(p["op"] for p in pts) > .85
    ok = 0
    for a, b in zip(pts, pts[1:]):
        if math.hypot(b["cx"] - a["cx"], b["cy"] - a["cy"]) < 20: continue
        ok += dang(math.degrees(math.atan2(b["cy"] - a["cy"], b["cx"] - a["cx"])) + 90, (a["rot"] + b["rot"]) / 2) < 28
    assert ok >= 3, pts
    assert pg.evaluate("BN.Espaco.ultimaRota()") == nome

def test_foguete_duracao_e_um_por_vez(aberto):
    pg = aberto(390, 844)
    assert pg.evaluate("BN.Espaco.foguete({traj:'A'})") is True
    assert pg.evaluate("BN.Espaco.foguete({traj:'B'})") is False          # um por vez
    assert pg.evaluate("BN.Espaco.foguete()") is False
    assert pg.evaluate("document.querySelectorAll('.foguete').length") == 1
    d = pg.evaluate("document.querySelector('.foguete').getAnimations()[0].effect.getTiming().duration")
    assert 4000 <= d <= 7000, d
    assert pg.evaluate("document.querySelector('.foguete').getAnimations()[0].effect.getKeyframes().length") >= 12

def test_foguete_alterna_e_nao_repete_a_mesma(aberto):
    pg = aberto(1440, 900); vistas = []
    for _ in range(9):
        assert pg.evaluate("BN.Espaco.foguete({duracao:350})") is True
        vistas.append(pg.evaluate("BN.Espaco.ultimaRota()"))
        pg.wait_for_function("document.querySelectorAll('.foguete').length===0", timeout=4000)
    assert all(a != b for a, b in zip(vistas, vistas[1:])), vistas          # nunca a mesma duas vezes seguidas
    assert set(vistas) == set(TRAJ), vistas

def test_foguete_escolhe_variante_diferente_conforme_o_conteudo(aberto):
    pg = aberto(390, 844); vs = set()
    for pos in ("topo", "meio", "fim"):
        rola_para(pg, pos); pg.evaluate("BN.Espaco.foguete({traj:'B',duracao:300})"); vs.add(pg.evaluate("BN.Espaco.ultimoVoo().variante"))
        pg.wait_for_function("document.querySelectorAll('.foguete').length===0", timeout=4000)
    assert len(vs) >= 2, vs          # o planejador acompanha o scroll atual

def test_foguete_entra_e_sai_naturalmente(aberto):
    pg = aberto(390, 844)
    pg.evaluate("BN.Espaco.foguete({traj:'A',duracao:5000})")
    kf = pg.evaluate("document.querySelector('.foguete').getAnimations()[0].effect.getKeyframes().map(k=>({o:+k.opacity,t:k.transform}))")
    assert kf[0]["o"] == 0 and kf[-1]["o"] == 0          # nasce e some por fade
    assert "scale" in kf[0]["t"] and kf[0]["t"] != kf[len(kf) // 2]["t"]

def test_foguete_rosto_nunca_coberto_em_tempo_real(aberto):
    pg = aberto(390, 844)
    pg.evaluate(SCROLL_TOP + "document.getElementById('benjamin-sec').scrollIntoView({block:'center'})"); pg.wait_for_timeout(250)
    assert pg.evaluate("BN.Espaco.foguete({traj:'A',duracao:7000,forcar:true})") is True
    r = pg.evaluate("document.querySelector('#benjamin').getBoundingClientRect().toJSON()")
    n = 0
    for _ in range(14):
        pg.wait_for_timeout(450)
        p = pg.evaluate("""()=>{const f=document.querySelector('.foguete');if(!f)return null;const r=f.getBoundingClientRect();return {cx:r.left+r.width/2,cy:r.top+r.height/2,op:+getComputedStyle(f).opacity}}""")
        if p and r["left"] < p["cx"] < r["right"] and r["top"] < p["cy"] < r["bottom"]:
            n += 1; assert p["op"] <= .05, p
    assert pg.evaluate("document.elementFromPoint(195, 330).closest('#benjamin')!==null")          # o toque continua chegando à arte

def test_foguete_sem_blocos_no_envelope_cruza_com_opacidade_plena(make_page, site_url):
    pg = make_page(390, 844); pg.add_init_script(FORCE8); pg.goto(site_url); espera_bn(pg); pg.wait_for_function("BN.Espaco.running()")
    assert pg.evaluate("document.body.hasAttribute('data-aberto')") is False
    assert pg.evaluate("BN.Espaco.foguete({traj:'B',duracao:6000})") is True
    ops = pg.evaluate("document.querySelector('.foguete').getAnimations()[0].effect.getKeyframes().map(k=>+k.opacity)")
    assert max(ops) >= .9 and min(ops[6:-6]) >= .9, ops          # sem blocos: opacidade plena do começo ao fim (exceto fade de entrada/saída)

def test_foguete_tem_rastro_dourado_que_some(aberto):
    pg = aberto(390, 844); pg.evaluate("BN.Espaco.foguete({traj:'A',duracao:5000})")
    r = pg.evaluate("""()=>{const t=document.querySelector('.foguete .rastro-f'),s=getComputedStyle(t);return {bg:s.backgroundImage,h:t.getBoundingClientRect().height,pe:s.pointerEvents}}""")
    assert "linear-gradient" in r["bg"] and "255, 224, 138" in r["bg"] and "rgba(255, 200, 61, 0)" in r["bg"], r          # dourado/alaranjado que se dissolve em transparente
    assert r["pe"] == "none"
    assert r["h"] > 60

def test_foguete_pausa_com_aba_oculta_sem_vazar(aberto):
    pg = aberto(390, 844); pg.evaluate("BN.Espaco.foguete({traj:'C'})")
    pg.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});document.dispatchEvent(new Event('visibilitychange'))")
    assert pg.evaluate("document.querySelectorAll('.foguete').length") == 0
    assert pg.evaluate("document.getAnimations().filter(a=>a.effect&&a.effect.target&&a.effect.target.classList.contains('foguete')).length") == 0
    assert pg.evaluate("BN.Espaco.foguete({traj:'A'})") is False          # oculta: nenhum lançamento
    assert pg.evaluate("BN.Espaco.agendado()") is False
    pg.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>false});document.dispatchEvent(new Event('visibilitychange'))")
    assert pg.evaluate("BN.Espaco.agendado()") is True

def test_foguete_sem_vazamento_de_dom(aberto):
    pg = aberto(390, 844)
    n0 = pg.evaluate("document.getElementsByTagName('*').length")
    for n in TRAJ * 2:
        assert pg.evaluate("n=>BN.Espaco.foguete({traj:n,duracao:300})", n) is True
        pg.wait_for_function("document.querySelectorAll('.foguete').length===0", timeout=4000)
    assert pg.evaluate("document.getElementById('orbes').children.length") == 3          # só os 3 planetas
    assert pg.evaluate("document.getElementById('voo').children.length") == 0
    assert pg.evaluate("document.getElementsByTagName('*').length") <= n0
    assert pg.evaluate("document.getAnimations().filter(a=>a.effect&&a.effect.target&&a.effect.target.classList.contains('foguete')).length") == 0

def test_foguete_reavalia_blocos_quando_a_pagina_rola(aberto):
    pg = aberto(390, 844); pg.evaluate(SCROLL_TOP + "window.scrollTo(0,0)"); pg.wait_for_timeout(200)
    pg.evaluate("BN.Espaco.foguete({traj:'C',duracao:7000})")
    k0 = pg.evaluate("document.querySelector('.foguete').getAnimations()[0].effect.getKeyframes().map(k=>+k.opacity)")
    pg.evaluate("window.scrollTo(0,700)"); pg.wait_for_timeout(400)
    k1 = pg.evaluate("document.querySelector('.foguete').getAnimations()[0].effect.getKeyframes().map(k=>+k.opacity)")
    assert k0 != k1 and len(k0) == len(k1)           # opacidade acompanha a rolagem durante o voo

def test_foguete_intervalos_entre_8_e_15_segundos(aberto):
    pg = aberto(390, 844)
    v = pg.evaluate("Array.from({length:400},()=>BN.Espaco.intervalo())")
    assert min(v) >= 8000 and max(v) <= 15000 and max(v) - min(v) > 3000

def test_foguete_agenda_naturalmente(aberto):
    pg = aberto(1440, 900, init="window.__fogMs=[300,500];")
    pg.wait_for_function("BN.Espaco.lancados()>=2", timeout=8000)

def test_foguete_reduced_motion_nenhum(make_page, site_url):
    pg = make_page(390, 844, reduced_motion="reduce"); pg.add_init_script(FORCE8 + "window.__fogMs=[100,100];"); pg.goto(site_url); espera_bn(pg)
    pg.wait_for_timeout(600)
    for n in TRAJ: assert pg.evaluate("n=>BN.Espaco.foguete({traj:n})", n) is False
    assert pg.evaluate("document.querySelectorAll('.foguete').length") == 0 and pg.evaluate("BN.Espaco.lancados()") == 0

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


def test_rodada1_barra_do_navegador_nao_cancela_o_foguete(aberto):
    """R1-04: só a mudança de LARGURA cancela o voo; recolher a barra (altura) não faz o foguete sumir."""
    pg = aberto(390, 844)
    assert pg.evaluate("BN.Espaco.foguete({forcar:true,traj:'B'})")
    pg.set_viewport_size({"width": 390, "height": 780}); pg.wait_for_timeout(500)
    assert pg.evaluate("document.querySelectorAll('.foguete').length") == 1


def test_rodada1_foguete_nao_voa_nitido_sobre_o_conteudo_dos_presentes(aberto):
    """R1-03: com o accordion aberto e à vista, nenhum ponto do voo com opacidade ≥.5 cai dentro do texto dos cards."""
    pg = aberto(390, 844)
    pg.evaluate("document.querySelector('.presentes').open = true"); pg.wait_for_timeout(700)
    pg.evaluate("document.querySelector('.pr-cont').scrollIntoView({block:'center'})"); pg.wait_for_timeout(300)
    pg.add_style_tag(content='#page *{visibility:hidden!important}#page .pr-cont,#page .pr-cont *{visibility:visible!important}')  # só o conteúdo dos presentes conta como bloco
    for _ in range(8):
        pg.evaluate("BN.Espaco.foguete({forcar:true,traj:'B'})")
        dentro = pg.evaluate("""() => { const el = document.querySelector('.foguete'); if (!el) return 0;
            const r = document.querySelector('.pr-cont').getBoundingClientRect(), w = el.offsetWidth; let n = 0;
            el.getAnimations()[0].effect.getKeyframes().forEach(k => { const m = /translate3d\\(([-\\d.]+)px,\\s*([-\\d.]+)px/.exec(k.transform || '');
              if (m && +k.opacity >= .5) { const x = +m[1] + w / 2, y = +m[2] + w; if (x > r.left && x < r.right && y > r.top && y < r.bottom) n++; } }); return n; }""")
        pg.evaluate("document.querySelectorAll('.foguete').forEach(e => e.getAnimations().forEach(a => a.finish()))"); pg.wait_for_timeout(120)
        assert dentro == 0


def test_rodada2_so_lanca_foguete_que_sera_visto_no_fim_da_pagina(aberto):
    """R2-02: no fim da página (360×800) o foguete não é lançado com visibilidade <30% (a agenda tenta de novo)."""
    pg = aberto(360, 800)
    pg.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)"); pg.wait_for_timeout(300)
    for traj in ("A", "B", "C"):
        for _ in range(3):
            pg.evaluate("document.querySelectorAll('.foguete').forEach(e=>e.getAnimations().forEach(a=>a.finish()))"); pg.wait_for_timeout(80)
            if pg.evaluate(f"BN.Espaco.foguete({{traj:'{traj}',duracao:300}})"):
                assert pg.evaluate("BN.Espaco.ultimoVoo().visivel") >= .3, traj


def test_rodada4_planejamento_do_foguete_nao_trava_a_thread(aberto):
    """R4-01: o lançamento avalia poucas variantes (≤24; ≤12 em aparelho fraco) em vez de 120."""
    pg = aberto(390, 844)
    for traj in ("A", "B", "C"):
        pg.evaluate("document.querySelectorAll('.foguete').forEach(e=>e.getAnimations().forEach(a=>a.finish()))"); pg.wait_for_timeout(80)
        assert pg.evaluate(f"BN.Espaco.foguete({{traj:'{traj}',forcar:true}})")
        assert pg.evaluate("BN.Espaco.ultimoVoo().avaliadas") <= 24
