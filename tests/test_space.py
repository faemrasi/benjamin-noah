import pytest
from conftest import FORCE8

@pytest.mark.parametrize("cores,w,maxn", [(8, 390, 40), (8, 1440, 70), (2, 390, 20)])
def test_few_stars(make_page, site_url, cores, w, maxn):
    pg = make_page(w, 844); pg.add_init_script(f"Object.defineProperty(navigator,'hardwareConcurrency',{{get:()=>{cores}}});")
    pg.goto(site_url); pg.wait_for_function("window.BN && BN.Espaco"); n = pg.evaluate("BN.Espaco.n"); assert 0 < n <= maxn

def test_reduced_motion_no_particles(make_page, site_url):
    pg = make_page(390, 844, reduced_motion="reduce"); pg.goto(site_url); pg.wait_for_function("window.BN && BN.Espaco")
    assert pg.evaluate("BN.Espaco.n") == 0 and pg.evaluate("BN.Espaco.running()") is False

def test_stars_pause_when_hidden(aberto):
    pg = aberto(); assert pg.evaluate("BN.Espaco.running()") is True
    pg.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});document.dispatchEvent(new Event('visibilitychange'))")
    assert pg.evaluate("BN.Espaco.running()") is False
    pg.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>false});document.dispatchEvent(new Event('visibilitychange'))")
    assert pg.evaluate("BN.Espaco.running()") is True

def test_no_scroll_listeners_for_decoration(make_page, site_url):
    pg = make_page(390, 844); pg.add_init_script(FORCE8 + "window.__sc=0;const _a=window.addEventListener;window.addEventListener=function(t){if(t==='scroll')window.__sc++;return _a.apply(this,arguments)};")
    pg.goto(site_url); pg.wait_for_function("window.BN && BN.Abertura"); pg.click("#pular"); pg.wait_for_function("document.body.hasAttribute('data-aberto')")
    assert pg.evaluate("window.__sc") == 0      # sem parallax nem órbita presa à rolagem
