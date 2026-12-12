import json
from common import *
out={}
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=new_ctx(b,hc=8,init="window.__fogMs=[900000,900000];"); page=ctx.new_page()
    ref={}
    def cap(route):
        ref[route.request.url.split('?')[0]]=route.request.headers.get('referer'); route.fulfill(status=200,body='ok')
    for h in ('**/wa.me/**','**/maps.app.goo.gl/**','**/calendar.google.com/**'): ctx.route(h,cap)
    page.goto(TREES['atual']); page.wait_for_timeout(1500); page.click('#envelope'); page.wait_for_timeout(3500)
    out['links']=page.evaluate("[...document.querySelectorAll('a[href]')].filter(a=>/^https?:/.test(a.href)).map(a=>({href:a.href.slice(0,60),target:a.target,rel:a.rel,https:a.protocol==='https:'}))")
    for sel in ('#wa','#map','#cal'):
        try:
            with ctx.expect_page(timeout=4000) as pi: page.click(sel)
            pg=pi.value; pg.wait_for_timeout(500); out['opener_'+sel]=pg.evaluate("window.opener===null"); pg.close()
        except Exception as e: out['opener_'+sel]='err '+str(e)[:60]
    out['referer']=ref
    out['storage']=page.evaluate("({ls:Object.assign({},localStorage),ss:Object.keys(sessionStorage),cookie:document.cookie})")
    out['sw']=page.evaluate("navigator.serviceWorker?navigator.serviceWorker.getRegistrations().then(r=>r.length):'n/a'")
    out['csp_meta']=page.evaluate("!!document.querySelector('meta[http-equiv=\"Content-Security-Policy\"]')")
    out['referrer_meta']=page.evaluate("!!document.querySelector('meta[name=referrer]')")
    out['inline_scripts']=page.evaluate("[...document.scripts].filter(s=>!s.src).length")
    out['inline_handlers']=page.evaluate("document.querySelectorAll('[onload],[onclick],[onerror]').length")
    ctx.close()
    # presentes.js bloqueado / config.js bloqueado: cabeçalho vazio?
    for blk in ('presentes.js','config.js'):
        ctx=new_ctx(b,hc=8); page=ctx.new_page(); ctx.route('**/js/'+blk,lambda r:r.abort())
        page.goto(TREES['atual']); page.wait_for_timeout(1500); page.click('#envelope'); page.wait_for_timeout(3000)
        out['sem_'+blk]=page.evaluate("(()=>{const d=document.querySelector('details.presentes');const r=d.getBoundingClientRect();return {visivel:r.height>0,corpoVazio:d.querySelector('.pr-cont').children.length===0}})()")
        ctx.close()
    # lançamento do foguete em dispositivo fraco (hc=2) a 4x
    for tree in ('base','atual'):
        ctx=new_ctx(b,hc=2,init=LT_INIT+"window.__fogMs=[900000,900000];"); page=ctx.new_page(); cdp=page.context.new_cdp_session(page)
        page.goto(TREES[tree]); page.wait_for_timeout(2000); page.click('#envelope'); page.wait_for_function("document.body.hasAttribute('data-aberto')"); page.wait_for_timeout(11500)
        cdp.send('Emulation.setCPUThrottlingRate',{'rate':4}); res=[]
        for y in (0,500,900):
            page.evaluate("BN.Espaco.stop();BN.Espaco.start();window.scrollTo(0,%d)"%y); page.wait_for_timeout(300)
            page.evaluate("window.__lc=null;setTimeout(function(){var t=performance.now();var r=BN.Espaco.foguete({forcar:true,duracao:6000});window.__lc=[performance.now()-t,r]},0)"); page.wait_for_timeout(500)
            v=page.evaluate("window.__lc"); res.append(round(v[0],1))
        out['launch_hc2_4x_'+tree]=res; ctx.close()
    b.close()
json.dump(out,open('m10_sec.json','w'),indent=1); print(json.dumps(out,indent=1))
