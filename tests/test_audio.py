import base64, io, wave
import numpy as np
FORCE = "Object.defineProperty(navigator,'hardwareConcurrency',{get:()=>8});"
SPY = ("window.__ac=0;window.__ctxs=[];const _AC=window.AudioContext;window.AudioContext=class extends _AC{constructor(...a){super(...a);window.__ac++;window.__ctxs.push(this)}};"
       "window.webkitAudioContext=window.AudioContext;")
BLOCK = ("window.__ac=0;const _AC=window.AudioContext;window.AudioContext=class extends _AC{constructor(...a){super(...a);window.__ac++}"
         "get state(){return 'suspended'} resume(){return new Promise(()=>{})}};window.webkitAudioContext=window.AudioContext;")

def abre(make_page, site_url, init="", abrir=True, **kw):
    pg = make_page(390, 844, **kw); pg.add_init_script(FORCE + (init or SPY)); pg.goto(site_url)
    pg.wait_for_function("window.BN && BN.Som && BN.Abertura")
    if abrir:
        pg.click("#pular"); pg.wait_for_function("document.body.hasAttribute('data-aberto')"); pg.wait_for_timeout(300)
    return pg

estado = lambda pg: pg.evaluate("BN.Som.estado()")

def test_default_off_no_audiocontext(make_page, site_url):
    pg = abre(make_page, site_url)
    assert pg.evaluate("window.__ac") == 0 and estado(pg) == "desligado"
    assert pg.get_attribute("#som-mini", "aria-pressed") == "false"

def test_toggle_on_plays_after_click(make_page, site_url):
    pg = abre(make_page, site_url)
    pg.click("#som-mini"); pg.wait_for_function("BN.Som.estado()==='tocando'")
    assert pg.get_attribute("#som-mini", "aria-pressed") == "true" and pg.get_attribute("#som", "aria-pressed") == "true"
    assert pg.evaluate("localStorage.getItem('bn.som')") == "on"
    t0 = pg.evaluate("window.__ctxs[0].currentTime"); pg.wait_for_timeout(900)
    assert pg.evaluate("window.__ctxs[0].state") == "running" and pg.evaluate("window.__ctxs[0].currentTime") > t0 + .3
    pg.click("#som-mini"); assert estado(pg) == "desligado" and pg.evaluate("localStorage.getItem('bn.som')") == "off"

def test_preference_persists_but_needs_gesture(make_page, site_url):
    pg = abre(make_page, site_url, init=SPY + "localStorage.setItem('bn.som','on');", abrir=False)
    pg.wait_for_timeout(500)
    assert pg.evaluate("window.__ac") == 0 and estado(pg) != "tocando"   # sem gesto, nada toca
    pg.click("#pular"); pg.wait_for_function("BN.Som.estado()==='tocando'")  # 1º toque libera o áudio

def test_blocked_state_when_context_suspended(make_page, site_url):
    pg = abre(make_page, site_url, init=BLOCK)
    pg.click("#som-mini"); pg.wait_for_function("BN.Som.estado()==='bloqueado'", timeout=4000)
    assert pg.get_attribute("#som-mini", "aria-pressed") == "false"

def test_stops_when_hidden(make_page, site_url):
    pg = abre(make_page, site_url)
    pg.click("#som-mini"); pg.wait_for_function("BN.Som.estado()==='tocando'")
    pg.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});document.dispatchEvent(new Event('visibilitychange'))")
    pg.wait_for_function("BN.Som.estado()!=='tocando'"); pg.wait_for_function("window.__ctxs[0].state==='suspended'")
    pg.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>false});document.dispatchEvent(new Event('visibilitychange'))")
    pg.wait_for_function("BN.Som.estado()==='tocando'")

def test_no_clipping_offline_render(make_page, site_url):
    pg = abre(make_page, site_url, abrir=False); pg.set_default_timeout(180000)
    b64 = pg.evaluate("BN.Som.offline()")
    w = wave.open(io.BytesIO(base64.b64decode(b64)))
    n, ch, sr = w.getnframes(), w.getnchannels(), w.getframerate()
    x = np.frombuffer(w.readframes(n), dtype="<i2").astype(np.float64).reshape(-1, ch) / 32768
    assert n / sr >= 30 and ch == 2 and np.isfinite(x).all()
    assert np.abs(x).max() <= .9 + 1e-3, np.abs(x).max()
    assert np.sqrt((x ** 2).mean()) > .02                      # não é silêncio
    m = x.mean(axis=1)[: int(30 * sr)]; S = np.abs(np.fft.rfft(m)); f = np.fft.rfftfreq(len(m), 1 / sr)
    cen = (S * f).sum() / S.sum(); assert 600 <= cen <= 4000, cen
    seg = np.abs(m[: sr * 2]); assert seg.max() > .02   # começa logo, sem 2 s de vazio

def test_sfx_silent_when_off(make_page, site_url):
    pg = abre(make_page, site_url)
    pg.evaluate("['boot','trinco','bip','iris','whoosh','tap'].forEach(n=>BN.Som.sfx(n))")
    assert pg.evaluate("window.__ac") == 0
    pg.click("#som-mini"); pg.wait_for_function("BN.Som.estado()==='tocando'")
    assert pg.evaluate("(()=>{try{['boot','trinco','bip','iris','whoosh','tap'].forEach(n=>BN.Som.sfx(n));return true}catch(e){return String(e)}})()") is True

def test_controls_accessible(make_page, site_url):
    pg = abre(make_page, site_url)
    for sel in ("#som", "#som-mini"):
        assert pg.evaluate("s=>document.querySelector(s).tagName", sel) == "BUTTON"
        assert "som" in pg.get_attribute(sel, "aria-label").lower()
    bb = pg.locator("#som-mini").bounding_box(); assert bb["width"] >= 44 and bb["height"] >= 44
    pg.focus("#som-mini"); pg.keyboard.press("Space"); pg.wait_for_function("BN.Som.estado()==='tocando'")
    assert pg.get_attribute("#som-mini", "aria-label") == "Desligar som" and pg.get_attribute("#som", "aria-label") == "Desligar som"
    assert "ligado" in pg.inner_text("#som").lower() and "desligado" not in pg.inner_text("#som").lower()
