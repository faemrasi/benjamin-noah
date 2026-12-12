import json, sys, time
from common import *
INSTR=open('instr.js').read()
DUR=int(sys.argv[1]) if len(sys.argv)>1 else 90
def heap(cdp):
    cdp.send('HeapProfiler.collectGarbage'); cdp.send('HeapProfiler.collectGarbage')
    m={x['name']:x['value'] for x in cdp.send('Performance.getMetrics')['metrics']}
    return round(m['JSHeapUsedSize']/1024), m['Nodes'], m['JSEventListeners'], m['Documents']
def run(tree,url):
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--js-flags=--expose-gc'])
        ctx=new_ctx(b,hc=8,init=INSTR+LT_INIT+"window.__fogMs=[1500,1500];"); page=ctx.new_page(); cdp=page.context.new_cdp_session(page)
        cdp.send('Performance.enable'); cdp.send('HeapProfiler.enable')
        errs=[]; page.on('pageerror',lambda e: errs.append(str(e))); page.on('console',lambda m: errs.append(m.text) if m.type=='error' else None)
        page.goto(url); page.wait_for_timeout(2500); page.click('#envelope'); page.wait_for_function("document.body.hasAttribute('data-aberto')"); page.wait_for_timeout(12000)
        snaps=[]; 
        def snap(label):
            s=page.evaluate("window.__snap()"); h=heap(cdp); s['heapKB'],s['nodesCDP'],s['jsListenersCDP'],s['docs']=h; s['label']=label; s['t']=round(time.time()-T0)
            snaps.append(s); print(tree,label,s['t'],'dom',s['dom'],'lst',s['listeners'],'(+%d/-%d)'%(s['lAdded'],s['lRemoved']),'cdpL',s['jsListenersCDP'],'tm',s['timers'],'iv',s['intervals'],'raf',s['raf'],'peak',s['rafPeak'],'anims',s['anims'],'heap',s['heapKB'],'voo',s['voo'],flush=True)
        T0=time.time(); snap('t0')
        pres = page.evaluate("!!document.querySelector('details.presentes')")
        w=390; n=0
        while time.time()-T0<DUR:
            n+=1
            page.evaluate("BN.Espaco.cadente()")
            if pres:
                page.evaluate("document.querySelector('details.presentes summary').click()")
            page.evaluate("window.scrollTo(0, (%d%%4)*400)"%n)
            if n%6==0:
                page.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:function(){return true}});document.dispatchEvent(new Event('visibilitychange'))"); page.wait_for_timeout(1500)
                page.evaluate("delete document.hidden;document.dispatchEvent(new Event('visibilitychange'))")
            if n%9==0:
                w = 360 if w==390 else 390; page.set_viewport_size({'width':w,'height':844})
            page.wait_for_timeout(2500)
            if n%4==0: snap('loop%d'%n)
        page.evaluate("window.scrollTo(0,0)"); page.wait_for_timeout(8000)
        snap('fim'); 
        lt=page.evaluate("window.__lt"); 
        r={'tree':tree,'snaps':snaps,'errs':errs,'lt':[(round(x['s']),round(x['d'])) for x in lt]}
        ctx.close(); b.close(); return r
res={}
for tree,url in TREES.items(): res[tree]=run(tree,url)
json.dump(res,open('m4_leaks.json','w'),indent=1)
