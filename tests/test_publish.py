import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[1]
H = (ROOT / "index.html").read_text(encoding="utf8")

def test_local_refs_exist_case_sensitive():
    refs = re.findall(r'(?:href|src)="([^"#:]+?)"', H)
    css = "".join(p.read_text(encoding="utf8") for p in ROOT.glob("css/*.css"))
    refs += [u for u in re.findall(r"url\(['\"]?([^)'\"]+)", css) if not u.startswith(("data:", "http", "#", "%23"))]
    js = "".join(p.read_text(encoding="utf8") for p in ROOT.glob("js/*.js")); refs += re.findall(r"'(assets/[^']+)'", js)
    assert refs
    for r in set(refs):
        if r.startswith(("http", "mailto", "//")): continue
        base = ROOT / "css" if r.startswith("../") else ROOT
        p = (base / r).resolve(); assert p.exists() and p.relative_to(ROOT), r
        assert p.name in [f.name for f in p.parent.iterdir()], r          # maiúsculas/minúsculas exatas (GitHub Pages é case-sensitive)

def test_pages_files_present():
    assert (ROOT / ".nojekyll").exists() and (ROOT / "index.html").exists() and (ROOT / "og-benjamin-v2.jpg").exists()

def test_no_dev_leftovers():
    for f in [ROOT / "index.html", *ROOT.glob("js/*.js"), *ROOT.glob("css/*.css")]:
        t = f.read_text(encoding="utf8")
        for bad in ("localhost", "127.0.0.1", "console.log", "debugger", "TODO", "FIXME", "lorem"): assert bad not in t, (f.name, bad)

def test_event_data_unchanged_everywhere():
    t = H + "".join(p.read_text(encoding="utf8") for p in ROOT.glob("js/*.js"))
    for s in ("5592991528911", "69311-107", "3s75SvYQvBAu6dHVA", "2027-01-22T18:00:00-04:00", "2027-01-12T23:59:59-04:00"): assert s in t, s
    assert "22h" not in H.replace("20270122T220000", "")   # término da festa não é exibido ao convidado
