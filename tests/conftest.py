import functools, http.server, socketserver, threading, pathlib, pytest
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]
VIEWPORTS = {"360x800": (360, 800), "390x844": (390, 844), "430x932": (430, 932),
             "768x1024": (768, 1024), "1440x900": (1440, 900), "1920x1080": (1920, 1080)}

class _Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

@pytest.fixture(scope="session")
def site_url():
    h = functools.partial(_Q, directory=str(ROOT.parent))
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), h)
    srv.allow_reuse_address = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}/{ROOT.name}/"
    srv.shutdown()

@pytest.fixture(scope="session")
def viewports():
    return VIEWPORTS

@pytest.fixture(scope="session")
def pw():
    with sync_playwright() as p:
        yield p

@pytest.fixture(scope="session")
def browser(pw):
    b = pw.chromium.launch()
    yield b
    b.close()

def fonts_stub(ctx):
    """Sandbox has no network: Google Fonts is stubbed so tests stay hermetic."""
    ctx.route("**/fonts.googleapis.com/**", lambda r: r.fulfill(status=200, content_type="text/css", body=""))
    ctx.route("**/fonts.gstatic.com/**", lambda r: r.fulfill(status=200, body=""))

@pytest.fixture
def make_page(browser):
    ctxs = []
    def _mk(w=390, h=844, **kw):
        ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=kw.pop("dsf", 1), **kw)
        fonts_stub(ctx)
        ctxs.append(ctx)
        pg = ctx.new_page(); pg.set_default_timeout(5000); return pg
    yield _mk
    for c in ctxs: c.close()
