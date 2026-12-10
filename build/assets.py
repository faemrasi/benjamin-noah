"""Gera os assets do convite do Benjamin. Rodar da raiz: python3 build/assets.py"""
import base64, io, pathlib, re, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
ROOT = pathlib.Path(__file__).resolve().parents[1]; A = ROOT / "assets"
URL = "https://faemrasi.github.io/benjamin-noah/"

def make_benjamin(q=95):
    """WebP da arte oficial: mesmo tamanho, alpha exato, sem retoque. Retorna bytes."""
    im = Image.open(A / "benjamin-original.png").convert("RGBA")
    out = A / "benjamin.webp"
    im.save(out, "WEBP", quality=q, alpha_quality=100, method=6, exact=True)
    return out.stat().st_size


OG_BENJAMIN = (40, 62, 525, 500)      # x, y, w, h da arte original (proporção 1285:1224 preservada)
OG_UM = (575, 362, 80, 168)           # região onde o número 1 dourado aparece
NAVY, GOLD, LUNAR = (6, 13, 41), (255, 200, 61), (255, 245, 220)
POPPINS = "/usr/share/fonts/truetype/google-fonts/Poppins-%s.ttf"

def _um_svg():
    h = (ROOT / "index.html").read_text(encoding="utf8")
    svg = re.search(r'<svg id="um".*?</svg>', h, re.S).group(0)
    return svg.replace('id="um"', 'id="um2"').replace(' role="img"', '').replace(' aria-label="Número 1 dourado"', '')

def make_og(out=ROOT / "og-benjamin.jpg"):
    """1200x630 baseline JPEG < 300 KB: arte original + 1 dourado (o mesmo SVG da página) + dados do evento."""
    from playwright.sync_api import sync_playwright
    x, y, w, hh = OG_BENJAMIN
    im = Image.open(A / "benjamin-original.png").convert("RGBA").resize((w, hh), Image.LANCZOS); buf = io.BytesIO(); im.save(buf, "PNG")
    b64 = base64.b64encode(buf.getvalue()).decode()
    rnd = np.random.RandomState(7); stars = "".join(
        f'<i style="left:{rnd.randint(0,1200)}px;top:{rnd.randint(0,630)}px;width:{s}px;height:{s}px;opacity:{o:.2f}"></i>'
        for s, o in zip(rnd.choice([2, 2, 3, 4], 70), rnd.uniform(.35, 1, 70)))
    html = f'''<style>*{{box-sizing:border-box}}body{{margin:0;width:1200px;height:630px;overflow:hidden;position:relative;font-family:Poppins,sans-serif;
background:radial-gradient(ellipse at 28% 55%,#2465CE33 0,transparent 55%),radial-gradient(ellipse at 90% 10%,#8064C833 0,transparent 45%),linear-gradient(160deg,#10265C,#060D29 70%)}}
i{{position:absolute;border-radius:50%;background:#FFF5DC}}
.pl{{position:absolute;border-radius:50%;right:-90px;top:-80px;width:260px;height:260px;background:linear-gradient(110deg,#2465CE,#7FA6E8 40%,#10265C 85%);opacity:.55}}
.t{{position:absolute;left:720px;top:70px;width:440px;color:#FFF5DC}}
.k{{font-size:22px;font-weight:600;letter-spacing:.24em;color:#FFE08A}}
.n{{font-size:86px;font-weight:800;line-height:1.02;color:#FFC83D;margin-top:16px;-webkit-text-stroke:7px #10265C;paint-order:stroke fill;text-shadow:0 5px 0 #B8801A,0 14px 30px #0008}}
.s{{font-size:29px;font-weight:500;margin-top:22px;color:#FFF5DC}}
.d{{display:inline-block;margin-top:30px;background:#FFC83D;color:#10265C;font-weight:700;font-size:36px;padding:10px 30px;border-radius:999px}}
.l{{font-size:24px;margin-top:16px;color:#FFE08A;font-weight:500}}</style>
<body>{stars}<div class="pl"></div>
<div style="position:absolute;left:{x-30}px;top:{y-25}px;width:{w+60}px;height:{hh+50}px;background:radial-gradient(circle,#FFC83D44 0,transparent 62%)"></div>
<img src="data:image/png;base64,{b64}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hh}px">
<div style="position:absolute;left:535px;top:330px;width:150px">{_um_svg().replace('<svg ', '<svg width="150" height="225" ')}</div>
<div class="t"><div class="k">MISSÃO BN-01</div><div class="n">Benjamin<br>Noah</div><div class="s">Minha primeira volta ao Sol</div>
<div class="d">22/01/2027 · 18h</div><div class="l">Alcântara's Festas &amp; Eventos</div></div></body>'''
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1200, "height": 630}); pg.set_content(html); pg.wait_for_timeout(400)
        pg.screenshot(path="/tmp/og_bn.png"); b.close()
    Image.open("/tmp/og_bn.png").convert("RGB").save(out, "JPEG", quality=82, optimize=True, progressive=False)
    return pathlib.Path(out).stat().st_size

def make_favicon(out=A / "favicon.svg"):
    out.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#060D29"/>'
        '<circle cx="50" cy="13" r="2.4" fill="#FFF5DC"/><circle cx="12" cy="50" r="1.8" fill="#7FA6E8"/>'
        '<path d="M22 28L33 18v-4h11v36H33V30l-11 8z" transform="translate(0 2)" fill="#B8801A"/>'
        '<path d="M20 26L31 16v-4h11v36H31V28l-11 8z" fill="#FFC83D" stroke="#FFE08A" stroke-width="1.5" stroke-linejoin="round"/></svg>')

def _qr_matrix(url):
    q = cv2.QRCodeEncoder.create().encode(url)
    if q.ndim == 3: q = q[:, :, 0]
    d = np.argwhere(q < 128); (t, l), (b, r) = d.min(0), d.max(0)
    return (q[t:b + 1, l:r + 1] < 128)           # módulos escuros = True, sem borda

def qr_modulo_px(url, scale=900): return scale // _qr_matrix(url).shape[0]

def make_qr(url, out, scale=900):
    """QR puro, azul-marinho sobre branco, com zona de silêncio de 5 módulos (mínimo exigido: 4)."""
    m = _qr_matrix(url); n = m.shape[0]; s = scale // n; q = 5 * s
    big = np.kron(m.astype(np.uint8), np.ones((s, s), np.uint8))
    img = Image.new("RGB", (n * s + 2 * q,) * 2, "white")
    mod = Image.fromarray(np.where(big, 0, 255).astype(np.uint8)).convert("L")
    img.paste(Image.merge("RGB", [mod.point(lambda v, i=i: int(NAVY[i] * (255 - v) / 255 + v)) for i in range(3)]), (q, q))
    img.save(out); return img

def make_cartaz(out=A / "qr-cartaz.png"):
    """Cartaz para IMPRESSÃO (o QR nunca aparece no convite digital)."""
    qr = make_qr(URL, "/tmp/_qr_bn.png"); F = lambda w, s: ImageFont.truetype(POPPINS % w, s)
    W, H = 1080, 1500; p = Image.new("RGB", (W, H)); d = ImageDraw.Draw(p)
    for yy in range(H):
        t = yy / H; d.line([(0, yy), (W, yy)], fill=tuple(int((16, 38, 92)[i] * (1 - t) + (6, 13, 41)[i] * t) for i in range(3)))
    rnd = np.random.RandomState(3)
    for _ in range(90):
        sx, sy, r = rnd.randint(0, W), rnd.randint(0, H), rnd.choice([1, 1, 2, 3])
        if sy < 470 and 100 < sx < 980: continue   # sem estrelas sobre o texto
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=LUNAR)
    d.text((W // 2, 100), "MISSÃO BN-01", font=F("SemiBold" if False else "Medium", 34), fill=(255, 224, 138), anchor="mm")
    d.text((W // 2, 200), "Benjamin Noah", font=F("Bold", 104), fill=GOLD, anchor="mm", stroke_width=6, stroke_fill=(16, 38, 92))
    d.text((W // 2, 295), "Minha primeira volta ao Sol", font=F("Medium", 40), fill=LUNAR, anchor="mm")
    d.text((W // 2, 370), "22/01/2027 · 18h", font=F("Bold", 46), fill=GOLD, anchor="mm")
    d.text((W // 2, 430), "Alcântara's Festas & Eventos", font=F("Medium", 32), fill=(255, 224, 138), anchor="mm")
    card = Image.new("RGB", (800, 800), "white"); m = Image.new("L", (800, 800), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 799, 799], radius=40, fill=255)
    p.paste(card, (140, 520), m); p.paste(qr.resize((780, 780), Image.LANCZOS), (150, 530))
    d.text((W // 2, 1400), "Aponte a câmera para abrir o convite", font=F("Medium", 38), fill=LUNAR, anchor="mm")
    p.save(out)

def make_message(out=A / "mensagem-whatsapp.txt"):
    out.write_text(f"""🚀 *Missão BN-01 — Primeira Volta ao Sol*

Você foi convocado para uma missão muito especial! O nosso pequeno astronauta *Benjamin Noah* está completando a primeira volta ao Sol e você é nosso convidado.

📅 22/01/2027 (sexta-feira), às 18h
📍 Alcântara's Festas & Eventos

👉 Toque no link para abrir o convite:
{URL}

✅ Confirme sua presença até 12/01/2027 pelo próprio convite.
""", encoding="utf8")

if __name__ == "__main__":
    if "--benjamin" in sys.argv: print("benjamin.webp bytes:", make_benjamin())
    print("og bytes:", make_og()); make_favicon(); make_cartaz(); make_message(); print("ok")
