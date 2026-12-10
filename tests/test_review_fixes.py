FORCE = "Object.defineProperty(navigator,'hardwareConcurrency',{get:()=>8});"
def test_rever_hidden_on_first_visit(make_page, site_url):
    pg = make_page(390, 844); pg.add_init_script(FORCE); pg.goto(site_url); pg.wait_for_function("window.BN && BN.Abertura")
    assert not pg.locator("#rever").is_visible()          # o atributo hidden não pode ser vencido por display:inline-flex
    assert pg.evaluate("getComputedStyle(document.getElementById('rever')).display") == "none"
