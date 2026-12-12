import json
from common import *
INSTR=open('instr.js').read()
HID="window.__setHidden=function(h){ var d=h; try{Object.defineProperty(document,'hidden',{configurable:true,get:function(){return d}});Object.defineProperty(document,'visibilityState',{configurable:true,get:function(){return d?'hidden':'visible'}});}catch(e){} document.dispatchEvent(new Event('visibilitychange')); };"
def snap(page): return page.evaluate("(()=>{var s=window.__snap();return {raf:s.raf,rafSrc:s.pendingRafSrc,timers:s.timers,tm:s.pendingTm,iv:s.intervals,ivs:s.ivs,foguetes:s.foguetes,cad:s.cad,anims:s.anims,rafCreated:s.rafCreated,tmCreated:s.tmCreated}})()")
def run(tree,url):
    out={}
    with sync_playwright() as p:
        b=p.chromium.launch()
        # 1) aberta e com foguete em voo -> oculta
        ctx=new_ctx(b,hc=8,init=INSTR+HID+"window.__fogMs=[1200,1200];"); page=ctx.new_page(); errs=[]; page.on('pageerror',lambda e: errs.append(str(e)))
        page.goto(url); page.wait_for_timeout(2000); page.click('#envelope'); page.wait_for_function("document.body.hasAttribute('data-aberto')"); page.wait_for_timeout(3500)
        out['visivel_com_foguete']=snap(page)
        page.evaluate("BN.Espaco.foguete({forcar:true,duracao:6000});BN.Espaco.cadente()"); page.wait_for_timeout(500)
        out['visivel_foguete_em_voo']=snap(page)
        page.evaluate("window.__setHidden(true)"); page.wait_for_timeout(300)
        a=snap(page); page.wait_for_timeout(4000); c=snap(page)
        out['oculta_t0']=a; out['oculta_t4s']=c; out['oculta_rafCriados_em_4s']=c['rafCreated']-a['rafCreated']; out['oculta_timeoutsCriados_em_4s']=c['tmCreated']-a['tmCreated']
        page.evaluate("window.__setHidden(false)"); page.wait_for_timeout(1000); out['volta_visivel']=snap(page)
        page.wait_for_timeout(4000); out['volta_visivel_5s']=snap(page); out['errs']=errs
        ctx.close()
        # 2) carregada já oculta
        ctx=new_ctx(b,hc=8,init=INSTR+"var __d=true;Object.defineProperty(document,'hidden',{configurable:true,get:function(){return __d}});Object.defineProperty(document,'visibilityState',{configurable:true,get:function(){return __d?'hidden':'visible'}});window.__setHidden=function(h){__d=h;document.dispatchEvent(new Event('visibilitychange'))};window.__fogMs=[1200,1200];"); page=ctx.new_page()
        page.goto(url); page.wait_for_timeout(4000)
        out['load_oculto_4s']=snap(page); out['load_oculto_running']=page.evaluate("BN.Espaco.running()")
        page.evaluate("window.__setHidden(false)"); page.wait_for_timeout(1500)
        out['load_oculto_depois_visivel']=snap(page); out['load_oculto_depois_running']=page.evaluate("BN.Espaco.running()")
        ctx.close(); b.close()
    return out
res={t:run(t,u) for t,u in TREES.items()}
json.dump(res,open('m9_hidden.json','w'),indent=1)
for t,r in res.items():
    print('==',t)
    for k,v in r.items(): print(' ',k,json.dumps(v)[:420])
