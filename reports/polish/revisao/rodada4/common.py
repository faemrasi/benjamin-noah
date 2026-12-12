import json, sys, time, statistics as st
from playwright.sync_api import sync_playwright
BASE='http://127.0.0.1:8101/index.html'; CUR='http://127.0.0.1:8102/index.html'
TREES={'base':BASE,'atual':CUR}
def stub_fonts(ctx):
    ctx.route('**/fonts.googleapis.com/**', lambda r: r.fulfill(status=200, content_type='text/css', body='/* stub */'))
    ctx.route('**/fonts.gstatic.com/**', lambda r: r.fulfill(status=200, content_type='font/woff2', body=''))
LT_INIT = """
window.__lt=[]; try{ new PerformanceObserver(function(l){ l.getEntries().forEach(function(e){ window.__lt.push({s:e.startTime,d:e.duration}); }); }).observe({type:'longtask',buffered:true}); }catch(e){}
window.__paint={}; try{ new PerformanceObserver(function(l){ l.getEntries().forEach(function(e){ window.__paint[e.name]=e.startTime; }); }).observe({type:'paint',buffered:true}); }catch(e){}
window.__lcp=0; try{ new PerformanceObserver(function(l){ l.getEntries().forEach(function(e){ window.__lcp=e.startTime; }); }).observe({type:'largest-contentful-paint',buffered:true}); }catch(e){}
window.__cls=0; try{ new PerformanceObserver(function(l){ l.getEntries().forEach(function(e){ if(!e.hadRecentInput) window.__cls+=e.value; }); }).observe({type:'layout-shift',buffered:true}); }catch(e){}
"""
def hc_init(n):
    return "Object.defineProperty(navigator,'hardwareConcurrency',{get:function(){return %d}});Object.defineProperty(navigator,'deviceMemory',{get:function(){return %d}});" % (n, 8 if n>4 else 2)
def new_ctx(b, w=390, h=844, mobile=True, dpr=2, hc=None, init=None, **kw):
    ctx = b.new_context(viewport={'width':w,'height':h}, device_scale_factor=dpr, is_mobile=mobile and w<800, has_touch=mobile and w<800, **kw)
    stub_fonts(ctx)
    if hc: ctx.add_init_script(hc_init(hc))
    if init: ctx.add_init_script(init)
    return ctx
def throttle(page, rate):
    c = page.context.new_cdp_session(page); c.send('Emulation.setCPUThrottlingRate', {'rate': rate}); return c
def med(a): return round(st.median(a),1) if a else None
