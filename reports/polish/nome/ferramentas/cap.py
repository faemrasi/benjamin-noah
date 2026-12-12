import sys, http.server, socketserver, threading, functools, pathlib, json
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path("/home/claude/wt/nome/benjamin-noah")
OUT = ROOT/"reports/polish/nome"
FONTS = pathlib.Path("/tmp/fredoka_dl/package/files")
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv = socketserver.ThreadingTCPServer(("127.0.0.1",0), functools.partial(Q, directory=str(ROOT.parent)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{srv.server_address[1]}/{ROOT.name}/"
VPS = [(320,568),(360,800),(390,844),(430,932),(768,1024),(1440,900),(1920,1080)]
def css():
    return "".join(f"@font-face{{font-family:'Fredoka';font-weight:{w};src:url(https://fonts.gstatic.com/f/{w}.woff2) format('woff2')}}" for w in (500,600,700))
def ctx_for(b, w, h, dsf, real):
    c = b.new_context(viewport={"width":w,"height":h}, device_scale_factor=dsf)
    if real:
        c.route("**/fonts.googleapis.com/**", lambda r: r.fulfill(status=200, content_type="text/css", body=css()))
        c.route("**/fonts.gstatic.com/**", lambda r: r.fulfill(status=200, content_type="font/woff2", body=(FONTS/f"fredoka-latin-{r.request.url.split('/')[-1].split('.')[0]}-normal.woff2").read_bytes()))
    else:
        c.route("**/fonts.googleapis.com/**", lambda r: r.abort()); c.route("**/fonts.gstatic.com/**", lambda r: r.abort())
    return c
def abrir(pg):
    pg.add_init_script("Object.defineProperty(navigator,'hardwareConcurrency',{get:()=>8});")
    pg.goto(URL); pg.wait_for_function("window.BN && BN.Abertura"); pg.click("#pular")
    pg.wait_for_function("document.body.hasAttribute('data-aberto')", timeout=9000)
def recorte(pg):
    bb = pg.evaluate("(()=>{const a=document.querySelector('.titulo-nome').getBoundingClientRect();const b=document.querySelector('.aninho').getBoundingClientRect();return [a.left,a.top+scrollY,a.width,b.bottom+scrollY-(a.top+scrollY)]})()")
    return bb
if __name__=="__main__":
    tag = sys.argv[1]; wait = int(sys.argv[2]) if len(sys.argv)>2 else 3500
    with sync_playwright() as p:
        b = p.chromium.launch()
        for real in (True, False):
            for (w,h) in VPS:
                for dsf in ((2,3) if w<=430 else (2,)):
                    c = ctx_for(b,w,h,dsf,real); pg = c.new_page(); abrir(pg); pg.wait_for_timeout(wait)
                    pg.evaluate("document.getElementById('nome').scrollIntoView({block:'center'})"); pg.wait_for_timeout(200)
                    x,y,ww,hh = recorte(pg)
                    pad=24
                    pg.screenshot(path=str(OUT/f"{tag}-{'fredoka' if real else 'fallback'}-{w}x{h}@{dsf}x.png"), full_page=True,
                        clip={"x":max(0,x-pad),"y":max(0,y-pad),"width":min(w,ww+2*pad),"height":hh+2*pad})
                    c.close()
        b.close()
