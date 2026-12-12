import json
from common import *
def pmx(cdp): return {m['name']:m['value'] for m in cdp.send('Performance.getMetrics')['metrics']}
def run(tree,url,rate,hc=8):
    with sync_playwright() as p:
        b=p.chromium.launch()
        ctx=new_ctx(b,hc=hc,init=LT_INIT+"window.__fogMs=[900000,900000];"); page=ctx.new_page(); cdp=page.context.new_cdp_session(page)
        cdp.send('Performance.enable'); cdp.send('Emulation.setCPUThrottlingRate',{'rate':rate})
        page.goto(url); page.wait_for_timeout(2000); page.click('#envelope'); page.wait_for_function("document.body.hasAttribute('data-aberto')"); page.wait_for_timeout(11500)
        res={'launch':[], 'scroll':{}}
        pres=page.evaluate("!!document.querySelector('details.presentes')")
        def launch(label, y):
            page.evaluate("BN.Espaco.stop();BN.Espaco.start();window.scrollTo(0,%d)"%y); page.wait_for_timeout(300)
            page.evaluate("window.__lc=null;setTimeout(function(){var t=performance.now();var r=BN.Espaco.foguete({forcar:true,duracao:6000});window.__lc=[performance.now()-t,r]},0)")
            page.wait_for_timeout(400); v=page.evaluate("window.__lc"); res['launch'].append((label,round(v[0],1),v[1]))
        H=page.evaluate("document.documentElement.scrollHeight-innerHeight")
        launch('topo',0); launch('meio',int(H*.4)); launch('fim',H)
        if pres:
            page.evaluate("document.querySelector('details.presentes summary').click()"); page.wait_for_timeout(1500)
            H2=page.evaluate("document.documentElement.scrollHeight-innerHeight"); res['H_closed_open']=(H,H2)
            launch('presentes-aberto-fim',H2); launch('presentes-aberto-meio',int(H2*.6))
            page.evaluate("document.querySelector('details.presentes summary').click()"); page.wait_for_timeout(1200)
        # natural scheduling + long tasks over 40 s: (re-enable by __fogMs) 
        page.evaluate("window.__fogMs=[1500,1500];BN.Espaco.stop();BN.Espaco.start();window.scrollTo(0,0)")
        l0=page.evaluate("window.__lt.length"); n0=page.evaluate("BN.Espaco.lancados()")
        page.wait_for_timeout(30000)
        lt=page.evaluate("window.__lt"); res['natural30s']={'launched':page.evaluate("BN.Espaco.lancados()")-n0,'longtasks':[round(x['d']) for x in lt[l0:]]}
        # scroll cost com/sem foguete
        def scrollphase(withf):
            page.evaluate("BN.Espaco.stop();window.__fogMs=[900000,900000];BN.Espaco.start();window.scrollTo(0,0)"); page.wait_for_timeout(500)
            if withf: page.evaluate("BN.Espaco.foguete({forcar:true,duracao:8000})")
            page.wait_for_timeout(300)
            a=pmx(cdp)
            for i in range(40): page.evaluate("window.scrollBy(0,%d)"%(30 if i<20 else -30)); page.wait_for_timeout(100)
            c=pmx(cdp); return {k:round(c[k]-a[k],3) for k in ('ScriptDuration','LayoutDuration','RecalcStyleDuration','TaskDuration')}
        res['scroll']['sem_foguete']=scrollphase(False); res['scroll']['com_foguete']=scrollphase(True)
        ctx.close(); b.close(); return res
out={}
for rate in (1,4):
    for tree,url in TREES.items():
        out[f'{tree}|x{rate}']=run(tree,url,rate); print(tree,rate,json.dumps(out[f'{tree}|x{rate}']),flush=True)
json.dump(out,open('m5_launch.json','w'),indent=1)
