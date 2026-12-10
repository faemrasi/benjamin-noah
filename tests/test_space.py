import pytest

def goto(make_page, site_url, w=390, h=844, init=None, **kw):
    pg = make_page(w, h, **kw)
    if init: pg.add_init_script(init)
    pg.goto(site_url); pg.wait_for_function("window.BN && BN.Espaco && BN.Revelar"); return pg

@pytest.mark.parametrize("vp", ["360x800", "390x844", "430x932", "768x1024", "1440x900", "1920x1080"])
def test_no_horizontal_scroll_all_viewports(make_page, site_url, viewports, vp):
    w, h = viewports[vp]
    pg = goto(make_page, site_url, w, h, "window.__safeMs=50")
    pg.wait_for_selector("html.safe", state="attached"); pg.wait_for_timeout(200)
    assert pg.evaluate("document.documentElement.scrollWidth - window.innerWidth") <= 1

def test_reduced_motion_no_particles(make_page, site_url):
    pg = goto(make_page, site_url, reduced_motion="reduce")
    assert pg.evaluate("BN.Espaco.n") == 0
    assert pg.evaluate("getComputedStyle(document.querySelector('.planeta.p1'),'::before').animationName") == "none"
    pg.evaluate("BN.Espaco.start()"); assert pg.evaluate("BN.Espaco.running()") is False

def test_particle_counts_by_class(make_page, site_url):
    hi = "Object.defineProperty(navigator,'hardwareConcurrency',{get:()=>8})"
    assert goto(make_page, site_url, 390, 844, hi).evaluate("BN.Espaco.n") == 60
    assert goto(make_page, site_url, 1440, 900, hi).evaluate("BN.Espaco.n") == 110
    low = goto(make_page, site_url, 1440, 900, "Object.defineProperty(navigator,'hardwareConcurrency',{get:()=>2})")
    assert low.evaluate("BN.Espaco.n") == 24

def test_pauses_when_hidden(make_page, site_url):
    pg = goto(make_page, site_url)
    pg.evaluate("BN.Espaco.start()"); assert pg.evaluate("BN.Espaco.running()") is True
    pg.evaluate("Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'))")
    assert pg.evaluate("BN.Espaco.running()") is False
    pg.evaluate("Object.defineProperty(document,'hidden',{value:false,configurable:true});document.dispatchEvent(new Event('visibilitychange'))")
    assert pg.evaluate("BN.Espaco.running()") is True

def test_background_animations_transform_opacity_only(make_page, site_url):
    pg = goto(make_page, site_url)
    bad = pg.evaluate("""()=>{const ok=new Set(['transform','opacity','offset','animation-timing-function','easing','composite']);const out=[];
      for(const sh of document.styleSheets){let rules;try{rules=sh.cssRules}catch(e){continue}
        for(const r of rules){if(r.type===CSSRule.KEYFRAMES_RULE&&/^(giro|deriva-neb|cadente|pisca)/.test(r.name)){
          for(const k of r.cssRules){for(let i=0;i<k.style.length;i++){const p=k.style[i];if(!ok.has(p))out.push(r.name+':'+p)}}}}}
      return out}""")
    assert bad == []
    names = pg.evaluate("[...document.querySelectorAll('.planeta')].map(e=>getComputedStyle(e,'::before').animationName)")
    assert len(names) == 2 and all(n.startswith("giro") for n in names)

def test_shooting_star_at_most_one(make_page, site_url):
    pg = goto(make_page, site_url)
    pg.evaluate("BN.Espaco.cadente();BN.Espaco.cadente();BN.Espaco.cadente()")
    assert pg.evaluate("document.querySelectorAll('.cad').length") == 1

def test_reveal_fallback_without_io(make_page, site_url):
    pg = goto(make_page, site_url, init="delete window.IntersectionObserver")
    pg.evaluate("document.body.insertAdjacentHTML('beforeend','<p class=\"rv\" id=\"t\">x</p>');BN.Revelar.init()")
    assert pg.evaluate("document.getElementById('t').classList.contains('rv--in')")

def test_reveal_marks_visible_items(make_page, site_url):
    pg = goto(make_page, site_url)
    pg.evaluate("document.body.insertAdjacentHTML('afterbegin','<p class=\"rv\" id=\"t2\" style=\"position:fixed;top:100px\">x</p>');BN.Revelar.init()")
    pg.wait_for_function("document.getElementById('t2').classList.contains('rv--in')")
