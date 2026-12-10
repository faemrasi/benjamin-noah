import pathlib
import numpy as np
from PIL import Image
import io
ROOT = pathlib.Path(__file__).resolve().parents[1]; OUT = ROOT / "reports" / "depois"
FORCE = "Object.defineProperty(navigator,'hardwareConcurrency',{get:()=>8});"

def test_screenshots_all_stages(make_page, site_url, viewports):
    OUT.mkdir(parents=True, exist_ok=True)
    for vp, (w, h) in viewports.items():
        pg = make_page(w, h); pg.add_init_script(FORCE); pg.goto(site_url); pg.wait_for_function("window.BN && BN.Abertura"); pg.wait_for_timeout(500)
        shots = {"1-abertura": pg.screenshot()}
        pg.click("#btn-iniciar"); pg.wait_for_timeout(1500); shots["2-escotilha-abrindo"] = pg.screenshot()
        pg.wait_for_function("document.body.hasAttribute('data-aberto')", timeout=9000); pg.wait_for_timeout(2200)
        pg.evaluate("document.documentElement.style.scrollBehavior='auto'"); shots["3-cap1"] = pg.screenshot()
        pg.evaluate("()=>{const s=document.getElementById('cap2');scrollTo(0,s.getBoundingClientRect().top+scrollY+.5*(s.offsetHeight-innerHeight))}"); pg.wait_for_timeout(900); shots["4-cap2-orbita"] = pg.screenshot()
        for i in range(3, 8):
            pg.evaluate("i=>document.getElementById('cap'+i).scrollIntoView({block:'center'})", i); pg.wait_for_timeout(1700); shots[f"{i + 1}-cap{i}"] = pg.screenshot()
        for name, png in shots.items():
            im = Image.open(io.BytesIO(png)).convert("RGB"); a = np.asarray(im, float)
            assert a.std() > 8 and a.mean() > 6, (vp, name, a.std(), a.mean())     # não está em branco nem totalmente preto
            im.save(OUT / f"{name}-{vp}.jpg", quality=80)
