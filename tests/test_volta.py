import re, time
dia = lambda pg: int(re.search(r"\d+", pg.inner_text("#dia")).group(0))

def test_math(aberto):
    pg = aberto()
    r = pg.evaluate("[BN.Orbita.dia(0),BN.Orbita.dia(.5),BN.Orbita.dia(1),BN.Orbita.dia(-1),BN.Orbita.dia(3),BN.Orbita.meses(0),BN.Orbita.meses(.26),BN.Orbita.meses(1),BN.Orbita.DUR]")
    assert r[0] == 1 and r[1] in (182, 183) and r[2] == 365 and r[3] == 1 and r[4] == 365 and r[5] == 0 and r[6] == 3 and r[7] == 12 and 8000 <= r[8] <= 12000, r

def test_orbit_is_at_top_and_compact(aberto):
    pg = aberto()
    r = pg.evaluate("""()=>{const s=document.getElementById('volta');return {first:document.querySelector('#page > section')===s,top:s.getBoundingClientRect().top,
       h:s.offsetHeight/innerHeight,pin:getComputedStyle(s.querySelector('#orbita')).position}}""")
    assert r["first"] and r["top"] < 60 and r["h"] < .75 and r["pin"] != "sticky", r

def test_starts_automatically_and_completes(aberto):
    pg = aberto(espera=0); t0 = time.time()
    pg.wait_for_timeout(1500); d1 = dia(pg); assert 1 < d1 < 120, d1
    pg.wait_for_timeout(3300); d2 = dia(pg); assert d1 < d2 < 330, d2                 # avança sozinha, sem rolar
    assert pg.evaluate("scrollY") == 0
    assert not pg.locator("#frase").is_visible() or float(pg.evaluate("getComputedStyle(document.getElementById('frase')).opacity")) < .5
    pg.wait_for_function("BN.Orbita.estado()==='fim'", timeout=12000); dt = time.time() - t0
    assert 8 <= dt <= 13, dt
    assert dia(pg) == 365 and pg.locator("#orbita .mes.on").count() == 12
    pg.wait_for_timeout(1300)
    assert pg.locator("#frase").inner_text().strip() == "Minha primeira volta ao Sol" and float(pg.evaluate("getComputedStyle(document.getElementById('frase')).opacity")) > .9

def test_months_synced_with_earth(aberto):
    pg = aberto(init="window.__orbMs=4000", espera=0)
    seen = []
    for _ in range(8):
        pg.wait_for_timeout(450)
        seen.append(pg.evaluate("""()=>{const p=BN.Orbita.progresso(),on=document.querySelectorAll('#orbita .mes.on').length,
          path=document.getElementById('trilha'),L=path.getTotalLength(),pt=path.getPointAtLength(p*L),
          m=new DOMMatrix(getComputedStyle(document.getElementById('terra')).transform);return {p,on,want:BN.Orbita.meses(p),dx:Math.abs(m.e-pt.x),dy:Math.abs(m.f-pt.y)}}"""))
    for s in seen: assert s["on"] == s["want"] and s["dx"] < 1.5 and s["dy"] < 1.5, s
    ps = [s["p"] for s in seen]; assert ps == sorted(ps) and ps[-1] > .8

def test_scroll_not_blocked(aberto):
    pg = aberto(espera=0); pg.mouse.wheel(0, 900); pg.wait_for_timeout(600)
    assert pg.evaluate("scrollY") > 300 and pg.evaluate("BN.Orbita.estado()") in ("girando", "fim")

def test_pauses_when_hidden(aberto):
    pg = aberto(espera=0); pg.wait_for_timeout(800)
    pg.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});document.dispatchEvent(new Event('visibilitychange'))")
    p1 = pg.evaluate("BN.Orbita.progresso()"); pg.wait_for_timeout(1500); p2 = pg.evaluate("BN.Orbita.progresso()")
    assert abs(p2 - p1) < .01 and pg.evaluate("BN.Orbita.estado()") == "pausado"
    pg.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>false});document.dispatchEvent(new Event('visibilitychange'))")
    pg.wait_for_timeout(700); assert pg.evaluate("BN.Orbita.progresso()") > p2

def test_reduced_motion_shows_final_state(aberto):
    pg = aberto(reduced_motion="reduce")
    assert pg.evaluate("BN.Orbita.estado()") == "fim" and dia(pg) == 365 and pg.locator("#orbita .mes.on").count() == 12
    assert pg.locator("#frase").is_visible()

def test_orbit_accessible(aberto):
    pg = aberto()
    assert pg.get_attribute("#orbita", "role") == "img" and "365" in pg.get_attribute("#orbita", "aria-label")
    assert pg.get_attribute("#contador", "aria-hidden") == "true"

def test_month_label_reads_naturally(aberto):
    pg = aberto(init="window.__orbMs=60000", espera=600)
    assert pg.inner_text("#meses").strip() == "mês 1"
    pg2 = aberto(reduced_motion="reduce"); assert pg2.inner_text("#meses").strip() == "12 meses"
