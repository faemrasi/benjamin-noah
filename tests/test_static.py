import pathlib, re, io
import numpy as np
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[1]
read = lambda p: (ROOT / p).read_text(encoding="utf8")

def test_tokens_match_brief():
    t = read("css/tokens.css").lower()
    for hx in ("#060d29", "#10265c", "#2465ce", "#ffc83d", "#fff5dc", "#8064c8", "#ffe08a", "#b8801a", "#7fa6e8"):
        assert hx in t, hx
    assert "derivad" in t

def test_three_font_families_max():
    t = read("css/tokens.css")
    fams = {re.split(r"[,']", m.strip().strip("'\""))[0] or m for m in re.findall(r"--f-(?:nome|tech|texto):\s*([^;]+);", t)}
    names = set()
    for m in re.findall(r"--f-(?:nome|tech|texto):\s*([^;]+);", t):
        names.add(re.findall(r"'([^']+)'", m)[0])
    assert names == {"Fredoka", "Orbitron", "Nunito"}

COPY = ["TRANSMISSÃO ESPECIAL", "MISSÃO BN-01", "Você foi convocado para uma missão muito especial.", "INICIAR MISSÃO",
        "Benjamin Noah", "Minha primeira volta ao Sol", "Prepare-se para uma aventura espacial!",
        "Há quase um ano, uma pequena estrela chegou para iluminar o nosso universo. Agora, nosso pequeno astronauta está completando sua primeira volta ao Sol, e você é nosso convidado especial para celebrar essa missão!",
        "Celebrar seu primeiro aninho.", "22 de janeiro de 2027, sexta-feira", "18h", "Alcântara's Festas &amp; Eventos",
        "Av. João Liberato, 610", "Caranã, Boa Vista", "69311-107",
        "CONTAGEM REGRESSIVA PARA A DECOLAGEM", "CONFIRME SEU EMBARQUE",
        "Estamos preparando uma missão inesquecível e precisamos confirmar nossa tripulação!",
        "Confirme sua presença até 12/01/2027.", "Confirmar meu embarque", "DESTINO DA MISSÃO", "Traçar rota até a base",
        "Nosso universo ficará ainda mais especial com a sua presença!", "Nos encontramos nessa missão inesquecível!",
        "Família do Benjamin Noah"]

def test_html_has_all_chapter_copy():
    h = read("index.html")
    for s in COPY:
        assert s in h, s

def test_html_ids_contract():
    h = read("index.html")
    for i in ("intro", "hatch", "btn-iniciar", "pular", "som", "page", "cap1", "cap2", "cap3", "cap4", "cap5", "cap6", "cap7",
              "count", "wa", "map", "cal", "prazo", "orbita", "um", "nome"):
        assert f'id="{i}"' in h, i

def test_benjamin_webp_faithful():
    src = Image.open(ROOT / "assets/benjamin-original.png").convert("RGBA")
    out = Image.open(ROOT / "assets/benjamin.webp").convert("RGBA")
    assert out.size == src.size and out.size[0] >= 1200
    a, b = np.asarray(src).astype(float), np.asarray(out).astype(float)
    assert np.array_equal(a[..., 3] > 0, b[..., 3] > 0)
    m = a[..., 3] > 200
    mse = ((a[..., :3][m] - b[..., :3][m]) ** 2).mean()
    assert 10 * np.log10(255 ** 2 / max(mse, 1e-9)) >= 38
    assert (ROOT / "assets/benjamin.webp").stat().st_size <= 350_000

def test_old_og_removed():
    assert not (ROOT / "og.jpg").exists()
