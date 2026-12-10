import math, re
FORCE = "Object.defineProperty(navigator,'hardwareConcurrency',{get:()=>8});"

def abre(make_page, site_url, w=390, h=844, init="", **kw):
    pg = make_page(w, h, **kw); pg.add_init_script(FORCE + init); pg.goto(site_url)
    pg.wait_for_function("window.BN && BN.Abertura"); pg.click("#pular")
    pg.wait_for_function("document.body.hasAttribute('data-aberto')"); pg.wait_for_timeout(300); return pg

def rolar(pg, frac):
    pg.evaluate("""f=>{const s=document.getElementById('cap2');const r=s.getBoundingClientRect();const top=r.top+scrollY;
      scrollTo({top: top + f*(s.offsetHeight-innerHeight), behavior:'instant'})}""", frac)
    pg.wait_for_timeout(250)

def test_progress_math(make_page, site_url):
    pg = abre(make_page, site_url)
    r = pg.evaluate("""()=>{const P=BN.Orbita.progresso,D=BN.Orbita.dia;
      return {a:P(1000,1000,2200,800),b:P(2400,1000,2200,800),c:P(5000,1000,2200,800),n:P(0,1000,2200,800),
              d0:D(0),d1:D(1),dm:D(.5),dn:D(-3),dx:D(9),z:P(10,0,800,800)}}""")
    assert r["a"] == 0 and abs(r["b"] - 1) < 1e-9 and r["c"] == 1 and r["n"] == 0
    assert r["d0"] == 1 and r["d1"] == 365 and r["dm"] in (182, 183) and r["dn"] == 1 and r["dx"] == 365 and r["z"] == 0

def test_orbit_sticky_section_height(make_page, site_url):
    for w, h in ((390, 844), (1440, 900)):
        pg = abre(make_page, site_url, w, h)
        r = pg.evaluate("""()=>{const s=document.getElementById('cap2');const pin=s.querySelector('.orb-pin');
          return {h:s.offsetHeight/innerHeight,pos:getComputedStyle(pin).position,ph:pin.offsetHeight/innerHeight}}""")
        assert 2.4 <= r["h"] <= 2.8 and r["pos"] == "sticky" and r["ph"] <= 1.01, (w, r)

def ang(pg):
    return pg.evaluate("""()=>{const t=document.getElementById('terra').getBoundingClientRect(),o=document.getElementById('trilha').getBoundingClientRect();
      const cx=o.left+o.width/2,cy=o.top+o.height/2,rx=o.width/2,ry=o.height/2,x=(t.left+t.width/2-cx)/rx,y=(t.top+t.height/2-cy)/ry;
      let a=Math.atan2(y,x)*180/Math.PI+90; a=((a%360)+360)%360; return a}""")

def test_earth_follows_scroll(make_page, site_url):
    pg = abre(make_page, site_url)
    seq = []
    for f in (0, .25, .5, .75, 1):
        rolar(pg, f); a = ang(pg); d = int(re.search(r"DIA\s+(\d+)\s*/\s*365", pg.inner_text("#dia")).group(1)); seq.append((f, a, d))
    for f, a, d in seq[:4]:
        assert min(abs(a - 360 * f), 360 - abs(a - 360 * f)) < 9, seq
    assert seq[4][1] < 9 or seq[4][1] > 351, seq
    ds = [d for _, _, d in seq]; assert ds == sorted(ds) and ds[0] == 1 and ds[-1] == 365, seq
    for (f, _, d) in seq: assert abs(d - (1 + round(f * 364))) <= 2, seq

def test_orbit_only_transform_opacity(make_page, site_url):
    pg = abre(make_page, site_url)
    for f in (.2, .6, 1): rolar(pg, f)
    r = pg.evaluate("""()=>{const bad=[];document.querySelectorAll('#orbita [style]').forEach(e=>{for(let i=0;i<e.style.length;i++){const p=e.style[i];if(!['transform','opacity'].includes(p)&&!p.startsWith('--'))bad.push(p)}});
      const kf=[];for(const sh of document.styleSheets){let rl;try{rl=sh.cssRules}catch(e){continue}for(const k of rl){if(k.type===CSSRule.KEYFRAMES_RULE&&/^orb/.test(k.name)){for(const f of k.cssRules)for(let i=0;i<f.style.length;i++)if(!['transform','opacity'].includes(f.style[i]))kf.push(f.style[i])}}}
      return {bad,kf,marks:document.querySelectorAll('#orbita .mes').length}}""")
    assert r["bad"] == [] and r["kf"] == [] and r["marks"] == 12, r

def test_orbit_static_when_reduced(make_page, site_url):
    init = "window.__sc=0;const _a=window.addEventListener;window.addEventListener=function(t){if(t==='scroll')window.__sc++;return _a.apply(this,arguments)};"
    pg = abre(make_page, site_url, init=init, reduced_motion="reduce")
    assert pg.locator("#dia").inner_text().strip().lower() == "365 dias" and pg.locator("#dia").is_visible()
    assert pg.evaluate("window.__sc") == 0
    assert pg.evaluate("getComputedStyle(document.querySelector('#cap2 .orb-pin')).position") != "sticky" or pg.evaluate("document.getElementById('cap2').offsetHeight/innerHeight") < 1.6

def test_orbit_no_jank_on_resize(make_page, site_url):
    pg = abre(make_page, site_url)
    n = pg.evaluate("""()=>new Promise(res=>{let c=0;const o=Element.prototype.getBoundingClientRect;Element.prototype.getBoundingClientRect=function(){c++;return o.apply(this,arguments)};
      for(let i=0;i<40;i++)window.dispatchEvent(new Event('resize'));requestAnimationFrame(()=>requestAnimationFrame(()=>{Element.prototype.getBoundingClientRect=o;res(c)}))})""")
    assert n < 20, n
    rolar(pg, .5); assert abs(ang(pg) - 180) < 9
