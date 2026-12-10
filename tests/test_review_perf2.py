import time
def novo(make_page, site_url, cores=8, cpu=1):
    pg = make_page(390, 844); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.add_init_script(f"Object.defineProperty(navigator,'hardwareConcurrency',{{get:()=>{cores}}});")
    if cpu > 1: pg.context.new_cdp_session(pg).send("Emulation.setCPUThrottlingRate", {"rate": cpu})
    pg.goto(site_url); pg.wait_for_function("window.BN && BN.Abertura"); pg.errs = errs; return pg

def test_low_end_device_cpu_throttled(make_page, site_url):
    pg = novo(make_page, site_url, cores=2, cpu=6); t = time.time()
    assert pg.evaluate("BN.Espaco.n") == 24                     # classe baixa: poucas estrelas
    pg.click("#btn-iniciar"); pg.wait_for_function("document.body.hasAttribute('data-aberto')", timeout=12000)
    assert time.time() - t < 9
    for i in range(1, 8): pg.evaluate("i=>document.getElementById('cap'+i).scrollIntoView()", i); pg.wait_for_timeout(150)
    assert pg.errs == []

def test_scroll_frame_budget(make_page, site_url):
    pg = novo(make_page, site_url, cpu=4); pg.click("#pular"); pg.wait_for_function("document.body.hasAttribute('data-aberto')"); pg.wait_for_timeout(800)
    r = pg.evaluate("""()=>new Promise(res=>{const s=document.getElementById('cap2'),top=s.getBoundingClientRect().top+scrollY,span=s.offsetHeight-innerHeight;let n=0,worst=0,l=performance.now(),tot=0;
      const f=t=>{const d=t-l;l=t;if(n>0){worst=Math.max(worst,d);tot+=d}scrollTo({top:top+span*Math.min(1,n/90),behavior:'instant'});if(++n<110)requestAnimationFrame(f);else res({avg:tot/(n-1),worst})};requestAnimationFrame(f)})""")
    assert r["avg"] < 34 and r["worst"] < 200, r      # média ≥ ~30 fps mesmo com CPU 4× mais lenta

def test_hidden_tab_stops_work(make_page, site_url):
    pg = novo(make_page, site_url); pg.click("#pular"); pg.wait_for_function("document.body.hasAttribute('data-aberto')")
    assert pg.evaluate("BN.Espaco.running()") is True
    pg.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});document.dispatchEvent(new Event('visibilitychange'))")
    assert pg.evaluate("BN.Espaco.running()") is False
    pg.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>false});document.dispatchEvent(new Event('visibilitychange'))")
    assert pg.evaluate("BN.Espaco.running()") is True

def test_long_run_no_dom_growth(make_page, site_url):
    pg = novo(make_page, site_url); pg.click("#pular"); pg.wait_for_function("document.body.hasAttribute('data-aberto')")
    a = pg.evaluate("document.getElementsByTagName('*').length"); pg.evaluate("for(let i=0;i<30;i++)BN.Espaco.cadente()"); pg.wait_for_timeout(18000)
    assert pg.evaluate("document.getElementsByTagName('*').length") <= a + 2 and pg.errs == []

def test_countdown_stops_after_event(make_page, site_url):
    pg = make_page(390, 844); pg.add_init_script("(()=>{const R=Date,T=R.parse('2027-01-23T12:00:00-04:00');window.Date=class extends R{constructor(...a){a.length?super(...a):super(T)}static now(){return T}}})();")
    pg.goto(site_url); pg.wait_for_function("window.BN && BN.Abertura"); pg.click("#pular"); pg.wait_for_function("document.body.hasAttribute('data-aberto')"); pg.wait_for_timeout(2500)
    assert "A decolagem já passou" in pg.inner_text("#count") and pg.evaluate("document.querySelector('#count .cd-grade')") is None
