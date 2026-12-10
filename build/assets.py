"""Gera os assets do convite do Benjamin. Rodar da raiz: python3 build/assets.py"""
import pathlib
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[1]; A = ROOT / "assets"
URL = "https://faemrasi.github.io/benjamin-noah/"

def make_benjamin(q=95):
    """WebP da arte oficial: mesmo tamanho, alpha exato, sem retoque. Retorna bytes."""
    im = Image.open(A / "benjamin-original.png").convert("RGBA")
    out = A / "benjamin.webp"
    im.save(out, "WEBP", quality=q, alpha_quality=100, method=6, exact=True)
    return out.stat().st_size

if __name__ == "__main__":
    print("benjamin.webp bytes:", make_benjamin())
