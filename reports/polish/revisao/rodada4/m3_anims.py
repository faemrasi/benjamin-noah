import json
from common import *
JS = """
(function(){
 function sel(e){ if(!e) return '?'; if(e.id) return '#'+e.id; var c=(typeof e.className==='string'?e.className:(e.className&&e.className.baseVal)||'').trim().split(/\\s+/)[0]; return e.tagName.toLowerCase()+(c?'.'+c:''); }
 var A=document.getAnimations(), out={total:A.length, running:0, infinite:0, infiniteRunning:0, css:0, waapi:0, transition:0, targets:{}, nonCompositor:{}, infList:[], offscreen:0};
 var vw=innerWidth, vh=innerHeight;
 A.forEach(function(a){
  var e=a.effect, t=e&&e.target, nm=a.animationName||'', kind=(a.constructor.name==='CSSAnimation'?'css':a.constructor.name==='CSSTransition'?'transition':'waapi');
  out[kind==='css'?'css':kind==='transition'?'transition':'waapi']++;
  var run=a.playState==='running'; if(run) out.running++;
  var it=e&&e.getComputedTiming().iterations; var inf=(it===Infinity);
  if(inf){ out.infinite++; if(run) out.infiniteRunning++; }
  var props={}; try{ e.getKeyframes().forEach(function(k){ Object.keys(k).forEach(function(p){ if(['offset','easing','composite','computedOffset'].indexOf(p)<0) props[p]=1; }); }); }catch(x){}
  var pk=Object.keys(props); var nc=pk.filter(function(p){return ['transform','opacity','translate','scale','rotate'].indexOf(p)<0});
  var tg=sel(t)+(e&&e.pseudoElement?e.pseudoElement:''); 
  var r=t&&t.getBoundingClientRect?t.getBoundingClientRect():null; var vis=r&&r.width>0&&r.height>0&&r.bottom>0&&r.top<vh&&r.right>0&&r.left<vw;
  if(!vis) out.offscreen++;
  if(inf) out.infList.push((nm||kind)+' @ '+tg+(run?'':' [paused]')+(vis?'':' [fora da tela]')+(nc.length?' PROPS:'+nc.join(','):''));
  if(nc.length) out.nonCompositor[(nm||kind)+' @ '+tg]=nc;
  out.targets[tg]=(out.targets[tg]||0)+1;
 });
 out.elementsAnimated=Object.keys(out.targets).length;
 return out; })()
"""
def run(tree,url,hc,stage):
    with sync_playwright() as p:
        b=p.chromium.launch(); ctx=new_ctx(b,hc=hc,init="window.__fogMs=[900000,900000];"); page=ctx.new_page()
        page.goto(url); page.wait_for_timeout(2500)
        r={}
        r['envelope']=page.evaluate(JS)
        page.click('#envelope'); page.wait_for_function("document.body.hasAttribute('data-aberto')"); page.wait_for_timeout(12500)
        r['pagina_topo']=page.evaluate(JS)
        page.evaluate("window.scrollTo(0,document.documentElement.scrollHeight)"); page.wait_for_timeout(600)
        r['pagina_fim']=page.evaluate(JS)
        page.evaluate("BN.Espaco.foguete({forcar:true,duracao:6000})"); page.wait_for_timeout(300)
        r['com_foguete']=page.evaluate(JS)
        r['css_infinite_decl']=None
        ctx.close(); b.close(); return r
out={}
for hc in (8,2):
    for tree,url in TREES.items():
        out[f'{tree}|hc{hc}']=run(tree,url,hc,None)
        for k,v in out[f'{tree}|hc{hc}'].items():
            if v: print(tree,hc,k,'total',v['total'],'run',v['running'],'inf',v['infinite'],'infRun',v['infiniteRunning'],'css',v['css'],'waapi',v['waapi'],'trans',v['transition'],'elems',v['elementsAnimated'],'fora',v['offscreen'],flush=True)
json.dump(out,open('m3_anims.json','w'),indent=1)
