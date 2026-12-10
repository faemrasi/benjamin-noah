import io, pathlib
import numpy as np
from PIL import Image
from conftest import FORCE8
ROOT = pathlib.Path(__file__).resolve().parents[1]; OUT = ROOT / "reports" / "v3-refinada"

def test_screenshots_all_stages(make_page, site_url, viewports):
    OUT.mkdir(parents=True, exist_ok=True)
    for vp, (w, h) in viewports.items():
        pg = make_page(w, h); pg.add_init_script(FORCE8 + "window.__orbMs=6000"); pg.goto(site_url); pg.wait_for_function("window.BN && BN.Abertura"); pg.wait_for_timeout(400)
        shots = {"1-envelope": pg.screenshot()}
        pg.click("#envelope"); pg.wait_for_timeout(900); shots["2-envelope-abrindo"] = pg.screenshot()
        pg.wait_for_function("document.body.hasAttribute('data-aberto')"); pg.wait_for_timeout(3200); shots["3-orbita-girando"] = pg.screenshot()
        pg.wait_for_function("BN.Orbita.estado()==='fim'", timeout=20000); pg.wait_for_timeout(1300); shots["4-orbita-completa"] = pg.screenshot()
        pg.evaluate("document.documentElement.style.scrollBehavior='auto'")
        pg.evaluate("document.getElementById('benjamin-sec').scrollIntoView({block:'center'})"); pg.wait_for_timeout(500); shots["5-benjamin"] = pg.screenshot()
        pg.evaluate("document.getElementById('festa').scrollIntoView({block:'center'})"); pg.wait_for_timeout(500); shots["6-festa"] = pg.screenshot()
        for name, png in shots.items():
            im = Image.open(io.BytesIO(png)).convert("RGB"); a = np.asarray(im, float)
            assert a.std() > 8 and a.mean() > 6, (vp, name)
            im.save(OUT / f"{name}-{vp}.jpg", quality=80)
