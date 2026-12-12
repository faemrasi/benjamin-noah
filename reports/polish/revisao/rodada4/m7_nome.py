import json
from common import *
def pmx(cdp): return {m['name']:m['value'] for m in cdp.send('Performance.getMetrics')['metrics']}
METER="window.__meter=function(ms){return new Promise(function(res){var d=[],l=0,s=0;function f(t){if(!s)s=t;if(l)d.push(t-l);l=t;if(t-s<ms)requestAnimationFrame(f);else res({d:d,el:t-s});}requestAnimationFrame(f);});};"
def meas(page,cdp,ms):
    a=pmx(cdp); m=page.evaluate("window.__meter(%d)"%ms); c=pmx(cdp); d=m['d']; n=len(d)
    return {'fps':round(n/(m['el']/1000),1),'mean':round(sum(d)/n,1),'max':round(max(d),1),'j33':sum(1 for x in d if x>33.4),
      'task_ms_per_s':round(1000*(c['TaskDuration']-a['TaskDuration'])/(m['el']/1000)),'script_ms_per_s':round(1000*(c['ScriptDuration']-a['ScriptDuration'])/(m['el']/1000)),'layout+style_ms_per_s':round(1000*(c['LayoutDuration']-a['LayoutDuration']+c['RecalcStyleDuration']-a['RecalcStyleDuration'])/(m['el']/1000))}
def run(tree,url,hc):
    with sync_playwright() as p:
        b=p.chromium.launch(); ctx=new_ctx(b,hc=hc,init=METER+"window.__fogMs=[900000,900000];"); page=ctx.new_page(); cdp=page.context.new_cdp_session(page)
        cdp.send('Performance.enable'); cdp.send('Emulation.setCPUThrottlingRate',{'rate':4})
        page.goto(url); page.wait_for_timeout(2000); page.click('#envelope'); page.wait_for_function("document.body.hasAttribute('data-aberto')"); page.wait_for_timeout(12500)
        # leva o nome para a vista (a órbita já terminou)
        page.evaluate("document.getElementById('nome').scrollIntoView({block:'center'})"); page.wait_for_timeout(3000)
        r={}
        r['nome_visivel_completo']=meas(page,cdp,6000)
        r['nome_geom']=page.evaluate("(()=>{const e=document.getElementById('nome').getBoundingClientRect();return [Math.round(e.width),Math.round(e.height)]})()")
        # sem a arte do nome (isola o custo)
        page.add_style_tag(content=".titulo-nome{visibility:hidden!important}")
        page.wait_for_timeout(500)
        r['nome_oculto']=meas(page,cdp,6000)
        if tree=='atual':
            page.add_style_tag(content=".titulo-nome{visibility:visible!important}.nome-art *{animation:none!important}.nome-art{animation:none!important}")
            page.wait_for_timeout(500); r['nome_visivel_sem_animacao_svg']=meas(page,cdp,6000)
            page.add_style_tag(content=".nome-art *{filter:none!important}")
            page.wait_for_timeout(500); r['nome_visivel_sem_animacao_sem_filtros']=meas(page,cdp,6000)
        ctx.close(); b.close(); return r
out={}
for hc in (8,):
    for tree,url in TREES.items():
        out[f'{tree}|hc{hc}']=run(tree,url,hc); print(tree,hc,json.dumps(out[f'{tree}|hc{hc}']),flush=True)
json.dump(out,open('m7_nome.json','w'),indent=1)
