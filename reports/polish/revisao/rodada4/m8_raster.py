import json, time
from common import *
def trace(cdp, page, secs):
    ev=[]
    cdp.on('Tracing.dataCollected', lambda e: ev.extend(e['value']))
    done=[]; cdp.on('Tracing.tracingComplete', lambda e: done.append(1))
    cdp.send('Tracing.start',{'categories':'devtools.timeline,disabled-by-default-devtools.timeline,cc,gpu,viz,benchmark,toplevel','transferMode':'ReportEvents'})
    page.wait_for_timeout(int(secs*1000)); cdp.send('Tracing.end')
    t=time.time()
    while not done and time.time()-t<30: page.wait_for_timeout(100)
    return ev
def summarize(ev, secs):
    agg={}
    for e in ev:
        if e.get('ph')=='X' and 'dur' in e:
            n=e['name']; 
            if n in ('RasterTask','ImageDecodeTask','Paint','UpdateLayoutTree','Layout','PrePaint','Layerize','FunctionCall','EvaluateScript','RunTask','CompositeLayers','DrawFrame','GPUTask','Commit','UpdateLayer','PaintImage','FireAnimationFrame','HitTest','UpdateLayoutTree'):
                a=agg.setdefault(n,[0,0]); a[0]+=e['dur']/1000; a[1]+=1
    return {k:(round(v[0]/secs,1),v[1]) for k,v in agg.items() if k in ('RasterTask','Paint','UpdateLayoutTree','Layout','FireAnimationFrame','DrawFrame','PrePaint','Layerize','CompositeLayers','GPUTask','ImageDecodeTask')}
def run(tree,url,variant):
    with sync_playwright() as p:
        b=p.chromium.launch(); ctx=new_ctx(b,hc=8,init="window.__fogMs=[900000,900000];"); page=ctx.new_page(); cdp=page.context.new_cdp_session(page)
        page.goto(url); page.wait_for_timeout(2000); page.click('#envelope'); page.wait_for_function("document.body.hasAttribute('data-aberto')"); page.wait_for_timeout(12500)
        page.evaluate("document.getElementById('nome').scrollIntoView({block:'center'})"); page.wait_for_timeout(2500)
        if variant=='sem_anim_nome': page.add_style_tag(content=".nome-art *{animation:none!important}")
        if variant=='sem_filtros_anim': page.add_style_tag(content=".nome-art *{animation:none!important;filter:none!important}")
        cdp.send('Emulation.setCPUThrottlingRate',{'rate':4}); page.wait_for_timeout(500)
        ev=trace(cdp,page,10); return summarize(ev,10)
out={}
for tree,url in TREES.items():
    vs=['normal'] if tree=='base' else ['normal','sem_anim_nome','sem_filtros_anim']
    for v in vs:
        out[f'{tree}|{v}']=run(tree,url,v); print(tree,v,out[f'{tree}|{v}'],flush=True)
json.dump(out,open('m8_raster.json','w'),indent=1)
