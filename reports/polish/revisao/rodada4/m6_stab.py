import json, glob, os, sys
from common import *
ROOTS={'base':'/home/claude/wt/base/benjamin-noah','atual':'/home/claude/benjamin-noah'}
VPS=[(320,568),(360,800),(390,844),(430,932),(768,1024),(1440,900),(1920,1080)]
def attach(page, errs, expect=None):
    page.on('pageerror', lambda e: errs.append('pageerror: '+str(e)[:200]))
    def con(m):
        if m.type in ('error','warning'):
            t=m.text
            if expect and expect in t: return
            errs.append('console.'+m.type+': '+t[:200])
    page.on('console', con)
    def rf(r):
        if expect and expect in r.url: return
        errs.append('requestfailed: '+r.url[-80:]+' '+str(r.failure))
    page.on('requestfailed', rf)
    page.on('response', lambda r: errs.append('http%d: %s'%(r.status,r.url[-80:])) if r.status>=400 else None)
def scenario(b, url, w, h, init=None, block=None, wait=8500, open_=True, mobile=True):
    ctx=new_ctx(b,w=w,h=h,init=init,mobile=mobile); page=ctx.new_page(); errs=[]
    attach(page,errs,expect=block)
    if block: ctx.route('**/'+block, lambda r: r.abort())
    page.goto(url, wait_until='load'); page.wait_for_timeout(1500)
    info={}
    has_env=page.evaluate("!!document.getElementById('envelope')")
    if open_ and has_env:
        try: page.click('#envelope',timeout=3000)
        except Exception as e: info['click_fail']=str(e)[:80]
    page.wait_for_timeout(wait)
    info.update(page.evaluate("""(()=>({aberto:document.body.hasAttribute('data-aberto'),introNoDom:!!document.getElementById('intro'),safe:document.documentElement.classList.contains('safe'),
      pageHidden:document.getElementById('page').getAttribute('aria-hidden'),overflowX:document.documentElement.scrollWidth>innerWidth,
      pageVisible:(()=>{const r=document.getElementById('page').getBoundingClientRect();return r.height>200})(),
      introOpacity:(()=>{const i=document.getElementById('intro');return i?getComputedStyle(i).opacity:null})()}))()"""))
    page.evaluate("window.scrollTo(0,document.documentElement.scrollHeight)"); page.wait_for_timeout(800)
    info['errs']=errs; ctx.close(); return info
def main():
    out={'viewports':{}, 'bloqueio_js':{}, 'bloqueio_css':{}, 'apis':{}}
    with sync_playwright() as p:
        b=p.chromium.launch()
        for tree,url in TREES.items():
            for (w,h) in VPS:
                r=scenario(b,url,w,h,wait=3500,mobile=w<800); out['viewports'][f'{tree}|{w}x{h}']=r; print(tree,w,h,r['aberto'],r['overflowX'],r['errs'],flush=True)
        for tree,url in TREES.items():
            for f in sorted(glob.glob(ROOTS[tree]+'/js/*.js')):
                n=os.path.basename(f); r=scenario(b,url,390,844,block='js/'+n); out['bloqueio_js'][f'{tree}|{n}']=r; print(tree,'block',n,{k:r[k] for k in ('aberto','introNoDom','safe','pageVisible')},r['errs'],flush=True)
            for f in sorted(glob.glob(ROOTS[tree]+'/css/*.css')):
                n=os.path.basename(f); r=scenario(b,url,390,844,block='css/'+n); out['bloqueio_css'][f'{tree}|{n}']=r; print(tree,'blockcss',n,{k:r[k] for k in ('aberto','introNoDom','safe','pageVisible')},r['errs'],flush=True)
        APIS={'sem_Element.animate':"delete Element.prototype.animate;",
              'sem_matchMedia':"window.matchMedia=undefined;",
              'localStorage_lanca':"Object.defineProperty(window,'localStorage',{get:function(){throw new Error('SecurityError')}});",
              'sem_AudioContext':"window.AudioContext=undefined;window.webkitAudioContext=undefined;",
              'canvas_getContext_null':"HTMLCanvasElement.prototype.getContext=function(){return null};",
              'hardwareConcurrency_undefined':"Object.defineProperty(navigator,'hardwareConcurrency',{get:function(){return undefined}});Object.defineProperty(navigator,'deviceMemory',{get:function(){return undefined}});",
              'sem_getAnimations_e_decode':"Document.prototype.getAnimations=undefined;HTMLImageElement.prototype.decode=undefined;",
              'sem_requestAnimationFrame_ID':"",
              'sem_URLSearchParams':"window.URLSearchParams=undefined;",
              'sem_Promise.race':"Promise.race=undefined;"}
        for tree,url in TREES.items():
            for k,init in APIS.items():
                if not init: continue
                r=scenario(b,url,390,844,init=init); out['apis'][f'{tree}|{k}']=r; print(tree,'api',k,{x:r[x] for x in ('aberto','introNoDom','safe','pageVisible')},r['errs'],flush=True)
        b.close()
    json.dump(out,open('m6_stab.json','w'),indent=1)
main()
