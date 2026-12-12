import sys, json, time
from common import *
out={}
def run(tree, url, rate, hc, rep):
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--enable-precise-memory-info'])
        ctx=new_ctx(b, hc=hc, init=LT_INIT+"window.__fogMs=[900000,900000];"); page=ctx.new_page(); cdp=page.context.new_cdp_session(page)
        cdp.send('Network.enable'); cdp.send('Network.setCacheDisabled',{'cacheDisabled':True})
        reqs={}; fin={}
        cdp.on('Network.requestWillBeSent', lambda e: reqs.__setitem__(e['requestId'], e['request']['url']))
        cdp.on('Network.loadingFinished', lambda e: fin.__setitem__(e['requestId'], e['encodedDataLength']))
        fails=[]; errs=[]
        page.on('requestfailed', lambda r: fails.append(r.url)); page.on('pageerror', lambda e: errs.append(str(e)))
        page.on('console', lambda m: errs.append('console.'+m.type+': '+m.text) if m.type in ('error','warning') else None)
        cdp.send('Emulation.setCPUThrottlingRate',{'rate':rate})
        t0=time.time(); page.goto(url, wait_until='load'); 
        nav=page.evaluate("(()=>{const n=performance.getEntriesByType('navigation')[0];return {dcl:n.domContentLoadedEventEnd,load:n.loadEventEnd}})()")
        page.wait_for_timeout(3500)
        d=page.evaluate("({lt:window.__lt,paint:window.__paint,lcp:window.__lcp,cls:window.__cls,now:performance.now(),dom:document.getElementsByTagName('*').length})")
        # open
        tc=page.evaluate("performance.now()")
        page.click('#envelope'); page.wait_for_timeout(2800)
        tc2=page.evaluate("performance.now()")
        # rocket
        page.wait_for_function("document.body.hasAttribute('data-aberto')")
        page.wait_for_timeout(500)
        tr=page.evaluate("performance.now()")
        ok=page.evaluate("(()=>{const t=performance.now();const r=BN.Espaco.foguete({forcar:true,duracao:6000});return {r:r,ms:performance.now()-t}})()")
        page.wait_for_timeout(6500)
        tr2=page.evaluate("performance.now()")
        lt=page.evaluate("window.__lt")
        res={}
        for k,(a,bb) in {'load':(0,d['now']),'abrir':(tc,tc2),'foguete':(tr,tr2)}.items():
            xs=[x['d'] for x in lt if a<=x['s']<=bb]; res[k]={'n':len(xs),'sum':round(sum(xs)),'max':round(max(xs)) if xs else 0,'tbt':round(sum(max(0,x-50) for x in xs))}
        tot=0; per=[]
        for rid,u in reqs.items():
            if rid in fin and 'fonts.g' not in u and not u.startswith('data:'): per.append((u.replace(url.rsplit('/',1)[0]+'/',''), fin[rid])); 
        ext=[u for u in reqs.values() if 'fonts.g' in u]
        r={'tree':tree,'rate':rate,'hc':hc,'nreq':len(per),'bytes':sum(x[1] for x in per),'per':per,'ext':ext,'dcl':round(nav['dcl']),'load':round(nav['load']),'fcp':round(d['paint'].get('first-contentful-paint',0)),'lcp':round(d['lcp']),'cls':round(d['cls'],4),'lt':res,'launch_ms':round(ok['ms'],1),'launched':ok['r'],'dom':d['dom'],'fails':fails,'errs':errs}
        b.close(); return r
rows=[]
for rate,hc in [(1,8),(4,8)]:
    for rep in range(3):
        for tree,url in TREES.items():
            rows.append(run(tree,url,rate,hc,rep)); print(tree,rate,rep,rows[-1]['bytes'],rows[-1]['nreq'],rows[-1]['load'],rows[-1]['lt'],rows[-1]['launch_ms'],flush=True)
json.dump(rows,open('m1_load.json','w'),indent=1)
