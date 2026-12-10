import re
def abre(make_page, site_url, w=390, h=844, **kw):
    pg = make_page(w, h, **kw); pg.goto(site_url); pg.wait_for_function("window.BN && BN.Abertura"); pg.click("#pular")
    pg.wait_for_function("document.body.hasAttribute('data-aberto')"); pg.wait_for_timeout(2300); return pg

def lum(c):
    r, g, b = [int(x) for x in re.findall(r"\d+", c)[:3]]
    f = lambda v: (v / 255) ** 2.2 if v / 255 > .04045 else v / 255 / 12.92
    return .2126 * f(r) + .7152 * f(g) + .0722 * f(b)

def test_benjamin_img_intact(make_page, site_url):
    pg = abre(make_page, site_url)
    r = pg.evaluate("""()=>{const im=document.getElementById('benjamin');const bad=[];let e=im;
      while(e&&e.id!=='cap1'){const c=getComputedStyle(e);if(c.filter!=='none')bad.push(['filter',e.className||e.tagName]);if(c.mixBlendMode!=='normal')bad.push(['blend',e.className]);e=e.parentElement}
      return {src:im.getAttribute('src'),nw:im.naturalWidth,op:getComputedStyle(im).opacity,imgFilter:getComputedStyle(im).filter,bad}}""")
    assert r["src"] == "assets/benjamin.webp" and r["nw"] >= 1200 and r["op"] == "1" and r["imgFilter"] == "none" and r["bad"] == [], r

def test_gold_one_is_3d(make_page, site_url):
    pg = abre(make_page, site_url)
    r = pg.evaluate("""()=>{const s=document.getElementById('um');const g=s.querySelector('#gOuro');
      const bad=[];for(const sh of document.styleSheets){let rules;try{rules=sh.cssRules}catch(e){continue}
        for(const k of rules){if(k.type===CSSRule.KEYFRAMES_RULE&&/^brilho/.test(k.name)){for(const f of k.cssRules)for(let i=0;i<f.style.length;i++){if(!['transform','opacity'].includes(f.style[i]))bad.push(f.style[i])}}}}
      return {ext:s.querySelectorAll('.ext').length,stops:g?g.querySelectorAll('stop').length:0,borda:!!s.querySelector('#gOuroBorda'),
              shine:getComputedStyle(s.querySelector('.brilho')).animationName,bad,w:s.getBoundingClientRect().width,
              inStage:s.closest('.stage')!==null}}""")
    assert r["ext"] >= 6 and r["stops"] >= 4 and r["borda"] and r["shine"].startswith("brilho") and r["bad"] == [] and r["inStage"] and r["w"] >= 70, r

def test_floating_animation_gravity_zero(make_page, site_url):
    pg = abre(make_page, site_url)
    r = pg.evaluate("""()=>{const c=getComputedStyle(document.querySelector('.flutua'));let kf='';
      for(const sh of document.styleSheets){let rules;try{rules=sh.cssRules}catch(e){continue}for(const k of rules){if(k.type===CSSRule.KEYFRAMES_RULE&&k.name===c.animationName)kf=k.cssText}}
      return {name:c.animationName,dur:parseFloat(c.animationDuration),kf}}""")
    assert r["name"].startswith("flutua") and r["dur"] >= 5 and "translate" in r["kf"] and "rotate" in r["kf"], r

def test_chapter1_copy_and_contrast(make_page, site_url):
    pg = abre(make_page, site_url)
    for t in ("Benjamin Noah", "Minha primeira volta ao Sol", "Prepare-se para uma aventura espacial!"):
        assert pg.locator("#cap1").get_by_text(t, exact=True).first.is_visible(), t
    bg = lum("rgb(6, 13, 41)")
    for sel in (".tagline", ".chamada", ".cap-n"):
        c = lum(pg.evaluate("s=>getComputedStyle(document.querySelector(s)).color", sel))
        assert (c + .05) / (bg + .05) >= 4.5, sel

def test_name_uses_fredoka_gold_stroke(make_page, site_url):
    pg = abre(make_page, site_url)
    r = pg.evaluate("(()=>{const c=getComputedStyle(document.getElementById('nome'));return {f:c.fontFamily,col:c.color,sw:parseFloat(c.webkitTextStrokeWidth),sh:(c.textShadow.match(/rgba?\\(/g)||[]).length}})()")
    assert r["f"].startswith("Fredoka") and r["col"] == "rgb(255, 200, 61)" and r["sw"] >= 4 and r["sh"] >= 3, r

def test_chapter1_fits_first_screen(make_page, site_url, viewports):
    for vp in ("360x800", "390x844", "1440x900"):
        w, h = viewports[vp]; pg = abre(make_page, site_url, w, h)
        assert pg.evaluate("document.documentElement.scrollWidth - innerWidth") <= 1, vp
        nb = pg.locator("#nome").bounding_box(); assert nb["y"] + nb["height"] <= h + 160, (vp, nb)
