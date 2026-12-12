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

COPY = ["Toque para abrir seu convite", "Pular", "Minha primeira volta ao Sol", "Benjamin Noah",
        "Há quase um ano, uma pequena estrela chegou para iluminar o nosso universo. Agora, nosso pequeno astronauta está completando sua primeira volta ao Sol, e você é nosso convidado especial para celebrar essa missão!",
        "22/01/2027", "sexta-feira", "18h", "Alcântara's Festas &amp; Eventos",
        "Av. João Liberato, 610", "Caranã, Boa Vista", "69311-107",
        "Confirme sua presença até 12/01/2027.", "Confirmar presença", "Como chegar", "Salvar na agenda",
        "Nosso universo ficará ainda mais especial com a sua presença!", "Família do Benjamin Noah"]

def test_html_has_all_chapter_copy():
    import re
    h = re.sub(r"<[^>]+>", "", read("index.html"))          # destaques (<mark>, <span>) não mudam o texto
    h = re.sub(r"\s+", " ", h)
    for s in COPY + ["Prepare-se para uma aventura espacial!", "Venha celebrar com a gente!", "1 aninho"]:
        assert s in h, s

def test_html_ids_contract():
    h = read("index.html")
    for i in ("intro", "envelope", "pular", "som", "page", "volta", "orbita", "trilha", "rastro", "terra", "dia", "meses", "frase",
              "benjamin-sec", "benjamin", "um", "nome", "festa", "count", "wa", "map", "cal", "prazo"):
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


def test_rodada3_main_nao_nasce_aria_hidden():
    """R3-02: sem JS o conteúdo precisa ser lido por leitor de tela; antes de abrir ele já fica oculto por visibility."""
    import pathlib, re
    h = (pathlib.Path(__file__).resolve().parents[1] / "index.html").read_text(encoding="utf-8")
    assert not re.search(r'<main[^>]*aria-hidden', h)
