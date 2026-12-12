import sys, json
from common import *
METER = """
window.__meter=function(ms){return new Promise(function(res){var d=[],l=0,s=0;function f(t){if(!s)s=t;if(l)d.push(t-l);l=t;if(t-s<ms)requestAnimationFrame(f);else res({d:d,el:t-s});}requestAnimationFrame(f);});};
"""
def stats(m, pm0, pm1):
    d=m['d']; d2=sorted(d); n=len(d)
    if not n: return {}
    el=m['el']
    return {'fps':round(n/(el/1000),1),'mean':round(sum(d)/n,1),'p95':round(d2[int(.95*(n-1))],1),'max':round(d2[-1],1),'j33':sum(1 for x in d if x>33.4),'j50':sum(1 for x in d if x>50),
      'task%':round(100*(pm1['TaskDuration']-pm0['TaskDuration'])/(el/1000),1),'script%':round(100*(pm1['ScriptDuration']-pm0['ScriptDuration'])/(el/1000),1),
      'layout+style%':round(100*((pm1['LayoutDuration']-pm0['LayoutDuration'])+(pm1['RecalcStyleDuration']-pm0['RecalcStyleDuration']))/(el/1000),1)}
def pmx(cdp):
    return {m['name']:m['value'] for m in cdp.send('Performance.getMetrics')['metrics']}
def phase(page, cdp, ms, action=None):
    pm0=pmx(cdp)
    h=page.evaluate_handle("window.__meter(%d)"%ms)
    if action: action()
    m=h.json_value(); pm1=pmx(cdp)
    return stats(m,pm0,pm1)
def run(tree,url,hc,rate=4):
    with sync_playwright() as p:
        b=p.chromium.launch()
        ctx=new_ctx(b,hc=hc,init=LT_INIT+METER+"window.__fogMs=[900000,900000];"); page=ctx.new_page(); cdp=page.context.new_cdp_session(page)
        cdp.send('Performance.enable'); cdp.send('Emulation.setCPUThrottlingRate',{'rate':rate})
        page.goto(url); page.wait_for_timeout(2500)
        R={}
        R['envelope_idle']=phase(page,cdp,6000)
        R['abrindo']=phase(page,cdp,2800,lambda: page.click('#envelope'))
        page.wait_for_function("document.body.hasAttribute('data-aberto')"); 
        R['orbita']=phase(page,cdp,6000)
        page.wait_for_timeout(5500)  # órbita termina (~10,4 s)
        R['pagina_ociosa']=phase(page,cdp,6000)
        ok=[None]
        def lanca(): ok[0]=page.evaluate("BN.Espaco.foguete({forcar:true,duracao:6000})")
        R['foguete_voo']=phase(page,cdp,6000,lanca); R['foguete_voo']['lancou']=ok[0]
        page.wait_for_timeout(500)
        # rolagem com foguete ativo
        def rola():
            page.evaluate("BN.Espaco.foguete({forcar:true,duracao:6000})")
            for i in range(30):
                page.mouse.wheel(0, 40 if i<15 else -40) if False else page.evaluate("window.scrollBy(0,%d)"%(40 if i<15 else -40)); page.wait_for_timeout(150)
        R['rolagem_com_foguete']=phase(page,cdp,5000,rola)
        lt=page.evaluate("window.__lt"); R['longtasks_total']={'n':len(lt),'max':round(max([x['d'] for x in lt] or [0]))}
        ctx.close(); b.close(); return R
out={}
for hc in (8,2):
    for tree,url in TREES.items():
        out[f'{tree}|hc{hc}']=run(tree,url,hc); print(tree,hc,json.dumps(out[f'{tree}|hc{hc}']),flush=True)
json.dump(out,open('m2_frames.json','w'),indent=1)
