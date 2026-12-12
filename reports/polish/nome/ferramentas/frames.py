import sys; sys.path.insert(0,'/tmp/nome_tools')
from cap import *
from PIL import Image
TS=[0,150,350,600,850,1100,1400,1700,2000,2300,2600,3000]
with sync_playwright() as p:
    b=p.chromium.launch(); c=ctx_for(b,390,844,3,True); pg=c.new_page(); abrir(pg)
    pg.evaluate("document.getElementById('nome').scrollIntoView({block:'center'})")
    x,y,ww,hh=recorte(pg); pad=20
    clip={"x":max(0,x-pad),"y":max(0,y-pad),"width":min(390,ww+2*pad),"height":hh*0.5+pad}
    imgs=[]
    for t in TS:
        pg.evaluate("t=>{for(const e of document.querySelectorAll('.nome-art,.n-varre,.n-flare'))for(const a of e.getAnimations()){a.pause();a.currentTime=t}}", t)
        pg.wait_for_timeout(120)
        f=OUT/f"frame-entrada-{t:04d}ms.png"
        pg.screenshot(path=str(f),full_page=True,clip=clip); imgs.append(Image.open(f))
    # folha de contato
    w,h=imgs[0].size; cols=3; rows=(len(imgs)+cols-1)//cols
    sheet=Image.new("RGB",(w*cols,h*rows),(6,13,41))
    for i,im in enumerate(imgs): sheet.paste(im,((i%cols)*w,(i//cols)*h))
    sheet=sheet.resize((sheet.width//2,sheet.height//2)); sheet.save(OUT/"frames-entrada-contato.png")
    b.close()
