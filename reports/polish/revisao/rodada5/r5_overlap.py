"""Rodada 5 — mede quanto o CORPO do foguete (caixa do SVG, não só o centro) cobre texto/rosto/botões com opacidade alta.
Uso: python3 r5_overlap.py <porta>"""
import sys, json, pathlib
from playwright.sync_api import sync_playwright
PORT = sys.argv[1]; OUT = pathlib.Path(__file__).parent
URL = f"http://127.0.0.1:{PORT}/benjamin-noah/"
MED = """(n)=>{
 const BLOQ='.nome,.aninho,.msg,.info,#count,.prazo-txt,.titulo,.sub,.fim,.assin,.pr-cont,#frase';
 const OC='#benjamin,#wa,#map,#cal,summary';
 const rects=s=>[...document.querySelectorAll(s)].map(e=>e.getBoundingClientRect()).filter(r=>r.width>0&&r.bottom>0&&r.top<innerHeight);
 const T=rects(BLOQ), O=rects(OC);
 const a=document.getAnimations().find(a=>a.effect&&a.effect.target&&a.effect.target.classList&&a.effect.target.classList.contains('foguete'));
 if(!a) return null; const el=a.effect.target, svg=el.querySelector('svg'), d=a.effect.getComputedTiming().duration; a.pause();
 const inter=(r,b)=>Math.max(0,Math.min(r.right,b.right)-Math.max(r.left,b.left))*Math.max(0,Math.min(r.bottom,b.bottom)-Math.max(r.top,b.top));
 let txt=0, face=0, n0=0, maxT=0, maxO=0;
 for(let i=1;i<n;i++){ a.currentTime=d*i/n; const op=+getComputedStyle(el).opacity; const r=svg.getBoundingClientRect();
   if(r.right<0||r.left>innerWidth||r.bottom<0||r.top>innerHeight) continue; n0++;
   const ar=r.width*r.height; let ft=0, fo=0; T.forEach(b=>ft=Math.max(ft,inter(r,b)/ar)); O.forEach(b=>fo=Math.max(fo,inter(r,b)/ar));
   if(op>=.6&&ft>=.25){txt++; maxT=Math.max(maxT,ft);} if(op>=.2&&fo>=.15){face++; maxO=Math.max(maxO,fo);} }
 a.finish(); return {amostras_na_tela:n0, cobre_texto_op_alta:txt, cobre_rosto_botao:face, max_frac_texto:+maxT.toFixed(2), max_frac_rosto:+maxO.toFixed(2)} }"""
res = {}
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for (w, h) in ((390, 844), (360, 800)):
        ctx = b.new_context(viewport={"width": w, "height": h})
        ctx.route("**/fonts.googleapis.com/**", lambda r: r.fulfill(status=200, content_type="text/css", body=""))
        ctx.route("**/fonts.gstatic.com/**", lambda r: r.fulfill(status=200, body=""))
        pg = ctx.new_page(); pg.add_init_script("Object.defineProperty(navigator,'hardwareConcurrency',{get:()=>8});window.__fogMs=[600000,600000];")
        pg.goto(URL); pg.wait_for_function("window.BN && BN.Abertura"); pg.click("#pular")
        pg.wait_for_function("!document.getElementById('intro')", timeout=9000); pg.wait_for_timeout(300)
        H = pg.evaluate("document.documentElement.scrollHeight-innerHeight")
        for pos in (0, .25, .5, .75, 1):
            pg.evaluate(f"scrollTo(0,{int(H*pos)})"); pg.wait_for_timeout(250)
            agg = {"voos": 0, "nao_lancou": 0, "amostras": 0, "texto": 0, "rosto": 0, "max_texto": 0, "max_rosto": 0}
            for k in range(12):
                t = "ABC"[k % 3]
                if not pg.evaluate(f"BN.Espaco.foguete({{traj:'{t}'}})"): agg["nao_lancou"] += 1; continue
                r = pg.evaluate(MED, 60); pg.wait_for_timeout(60)
                if not r: continue
                agg["voos"] += 1; agg["amostras"] += r["amostras_na_tela"]; agg["texto"] += r["cobre_texto_op_alta"]; agg["rosto"] += r["cobre_rosto_botao"]
                agg["max_texto"] = max(agg["max_texto"], r["max_frac_texto"]); agg["max_rosto"] = max(agg["max_rosto"], r["max_frac_rosto"])
            res[f"{w}x{h}@{pos}"] = agg
        ctx.close()
    b.close()
(OUT / "r5_overlap.json").write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))
