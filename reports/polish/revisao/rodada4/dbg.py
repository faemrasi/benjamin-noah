from common import *
with sync_playwright() as p:
    b=p.chromium.launch()
    for tree,url in TREES.items():
        ctx=new_ctx(b,hc=8,init=LT_INIT); page=ctx.new_page(); page.goto(url); page.wait_for_timeout(1500)
        print(tree, page.evaluate("({hid:document.hidden,reduce:BN.reduce,run:BN.Espaco.running(),lanc:BN.Espaco.lancados(),nivel:BN.Espaco.nivel, ao:document.body.hasAttribute('data-aberto')})"))
        page.click('#envelope'); page.wait_for_timeout(3000)
        print(page.evaluate("({run:BN.Espaco.running(),ao:document.body.hasAttribute('data-aberto'),r:BN.Espaco.foguete({forcar:true,duracao:6000}),n:document.querySelectorAll('.foguete').length,lanc:BN.Espaco.lancados()})"))
        ctx.close()
