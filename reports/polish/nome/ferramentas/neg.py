import sys, io, functools, http.server, socketserver, threading
sys.path.insert(0,'/home/claude/wt/nome/benjamin-noah/tests')
import test_nome as T
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
for name,root,sub in (("antes","/tmp/oldsite","benjamin-noah"),("depois","/home/claude/wt/nome","benjamin-noah")):
    srv=socketserver.ThreadingTCPServer(("127.0.0.1",0),functools.partial(Q,directory=root)); threading.Thread(target=srv.serve_forever,daemon=True).start()
    with sync_playwright() as p:
        b=p.chromium.launch(); c=b.new_context(viewport={"width":390,"height":844},device_scale_factor=2)
        c.route("**/fonts.googleapis.com/**",lambda r:r.fulfill(status=200,content_type="text/css",body="")); c.route("**/fonts.gstatic.com/**",lambda r:r.fulfill(status=200,body=""))
        pg=c.new_page(); pg.add_init_script("Object.defineProperty(navigator,'hardwareConcurrency',{get:()=>8});"); pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/{sub}/"); pg.wait_for_function("window.BN&&BN.Abertura"); pg.click("#pular"); pg.wait_for_function("document.body.hasAttribute('data-aberto')"); pg.wait_for_timeout(3600)
        for so in (True,False):
            h,s,v,y=T._amostra(pg,so)
            ouro=(h>=33)&(h<=56)&(s>.55)&(v>.62); q=(h>=15)&(h<=56)&(s>.5)&(v>.3)
            print(name,"so_face" if so else "completo","ouro",int(ouro.sum()),"luma",round(float(y[ouro].mean()),1) if ouro.sum() else None,"sat",round(float(s[ouro].mean()),2) if ouro.sum() else None,"marrom<.7",round(float(((q)&(v<.7)).sum()/max(q.sum(),1)),3),"claro",int((q&(v>=.8)).sum()),"marrom<.62",int((q&(v<.62)).sum()), "azul",int(((h>=205)&(h<=235)&(s>.5)&(v>.25)&(v<.6)).sum()))
        b.close()
