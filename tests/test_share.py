import importlib.util, io, pathlib, re, struct
import numpy as np, cv2
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[1]
URL = "https://faemrasi.github.io/benjamin-noah/"
html = lambda: (ROOT / "index.html").read_text(encoding="utf8")
def meta(prop, attr="property"):
    m = re.search(r'<meta %s="%s" content="([^"]*)"' % (attr, re.escape(prop)), html()); return m.group(1) if m else None
def builder():
    s = importlib.util.spec_from_file_location("bn_assets", ROOT / "build" / "assets.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m

def test_og_meta_complete():
    h = html()
    assert "<title>Benjamin Noah — Minha Primeira Volta ao Sol</title>" in h
    assert len(meta("description", "name")) >= 40
    img = URL + "og-benjamin-v2.jpg"
    assert meta("og:image") == img and meta("og:image:secure_url") == img and meta("twitter:image", "name") == img
    assert meta("og:image:type") == "image/jpeg" and meta("og:image:width") == "1200" and meta("og:image:height") == "630"
    assert len(meta("og:image:alt")) > 10 and meta("og:url") == URL and meta("twitter:card", "name") == "summary_large_image"
    assert f'<link rel="canonical" href="{URL}">' in h and meta("theme-color", "name") == "#060D29"
    assert "?" not in img and meta("og:title") == "Benjamin Noah — Minha Primeira Volta ao Sol"

def test_og_file():
    p = ROOT / "og-benjamin-v2.jpg"; assert p.exists() and p.stat().st_size < 300_000, p.stat().st_size if p.exists() else None
    b = p.read_bytes(); assert b[:3] == b"\xff\xd8\xff"
    i = 2; sof = []
    while i < len(b) - 4:  # percorre os marcadores: SOF2 (0xFFC2) = progressivo
        if b[i] != 0xFF: break
        mk = b[i + 1]; ln = struct.unpack(">H", b[i + 2:i + 4])[0]
        if 0xC0 <= mk <= 0xCF and mk not in (0xC4, 0xC8, 0xCC): sof.append(mk)
        if mk == 0xDA: break
        i += 2 + ln
    assert sof == [0xC0], sof   # baseline (SOF0), nunca progressivo
    assert Image.open(p).size == (1200, 630) and Image.open(p).mode == "RGB"

def test_og_shows_benjamin_and_gold_one():
    B = builder(); og = np.array(Image.open(ROOT / "og-benjamin-v2.jpg").convert("RGB"), float)
    x, y, w, h = B.OG_BENJAMIN; art = Image.open(ROOT / "assets" / "benjamin-original.png").convert("RGBA").resize((w, h), Image.LANCZOS)
    a = np.array(art); mask = a[..., 3] > 250; crop = og[y:y + h, x:x + w]
    ga, gc = a[..., :3].mean(-1)[mask], crop.mean(-1)[mask]
    r = np.corrcoef(ga, gc)[0, 1]; assert r > .9, r                      # a arte do Benjamin está lá, sem alteração
    X, Y, W, H = B.OG_UM; reg = og[Y:Y + H, X:X + W]
    gold = ((reg[..., 0] > 200) & (reg[..., 1] > 140) & (reg[..., 2] < 110)).mean(); assert gold > .08, gold   # número 1 dourado

def test_qr_decodes_to_url():
    p = ROOT / "assets" / "qr-cartaz.png"; assert p.exists()
    img = cv2.imread(str(p)); det = cv2.QRCodeDetector()
    val, _, _ = det.detectAndDecode(img); assert val == URL, val
    half = cv2.resize(img, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
    val2, _, _ = det.detectAndDecode(half); assert val2 == URL, "ilegível a 50 %"
    s = cv2.imread(str(ROOT / "assets" / "qr-simples.png"), 0) if (ROOT / "assets" / "qr-simples.png").exists() else None
    # borda (zona de silêncio) ≥ 4 módulos no QR puro
    B = builder(); q = B.make_qr(URL, ROOT / "assets" / "_qr_tmp.png"); (ROOT / "assets" / "_qr_tmp.png").unlink()
    g = np.array(q.convert("L")); dark = np.argwhere(g < 128); top, left = dark.min(0); mod = B.qr_modulo_px(URL)
    assert top / mod >= 4 and left / mod >= 4, (top, left, mod)

def test_qr_not_on_page():
    h = html().lower(); assert "qr-cartaz" not in h and "qrcode" not in h
    assert not [p for p in (ROOT / "js").glob("*.js") if re.search(r"qr[-_ ]?(code|cartaz)", p.read_text(encoding="utf8").lower())]

def test_no_stale_urls():
    for f in [ROOT / "index.html", *ROOT.glob("js/*.js"), *ROOT.glob("css/*.css"), *ROOT.glob("assets/*.txt")]:
        t = f.read_text(encoding="utf8")
        for bad in ("maria-cecilia", "convite-cecilia", "/og.jpg", "og-cecilia"): assert bad not in t, (f.name, bad)
    assert not (ROOT / "og.jpg").exists() and not (ROOT / "og.png").exists()

def test_favicon_svg():
    p = ROOT / "assets" / "favicon.svg"; t = p.read_text(encoding="utf8")
    assert t.startswith("<svg") and 'xmlns="http://www.w3.org/2000/svg"' in t and "viewBox" in t and "<script" not in t and len(t) < 4000
    assert "#FFC83D" in t.upper() and "#060D29" in t.upper()

def test_whatsapp_message_exact_data():
    t = (ROOT / "assets" / "mensagem-whatsapp.txt").read_text(encoding="utf8")
    for s in ("Benjamin Noah", "22/01/2027", "18h", "Alcântara's Festas & Eventos", "12/01/2027", URL): assert s in t, s
    assert t.count("http") == 1

def test_old_og_removed_and_no_mission_code():
    assert not (ROOT / "og-benjamin.jpg").exists()
    assert "MISSÃO" not in (ROOT / "assets" / "mensagem-whatsapp.txt").read_text(encoding="utf8").upper()
    assert "BN-01" not in (ROOT / "build" / "assets.py").read_text(encoding="utf8")
