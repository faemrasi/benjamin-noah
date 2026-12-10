(function(){'use strict';
var BN = window.BN = window.BN || {};
/* Universo: céu em camadas (canvas), parallax discreto, foguetes e estrelas cadentes ocasionais.
   Tudo é decoração: nenhuma camada recebe toque e todas ficam atrás de #page. */
var cv = document.getElementById('sky'), cx = cv && cv.getContext && cv.getContext('2d');
var nivel = BN.perf.baixo ? 0 : (window.innerWidth >= 768 ? 2 : 1);               /* 0 fraco · 1 celular · 2 tela grande */
var CFG = [{ l: 36, m: 12, g: 4, p: 0, fps: 30 }, { l: 70, m: 24, g: 7, p: 12, fps: 60 }, { l: 120, m: 40, g: 10, p: 22, fps: 60 }][nivel];
var COR = { lua: '255,245,220', ouro: '255,200,61', claro: '255,224,138', aco: '127,166,232' };
var LONGE = [], MEDIA = [], GRANDE = [], POEIRA = [];
var W = 0, H = 0, run = false, id = 0, ultimo = 0, started = false, estatico = false, sy = 0, t0 = 0;
var tmF = 0, tmC = 0, lancados = 0, rota = '', fogAtivo = null, agendado = false;
var spr = null;
if (nivel === 0) document.documentElement.className += ' baixo';

/* ---------- sprites pré-renderizados (um desenho por cor; depois é só drawImage) ---------- */
function sprite(s, fn){ var c = document.createElement('canvas'); c.width = c.height = s; fn(c.getContext('2d'), s); return c; }
function brilho4(col){ return sprite(64, function(g, s){ var h = s / 2, r = g.createRadialGradient(h, h, 0, h, h, h * .62);
  r.addColorStop(0, 'rgba(' + col + ',.6)'); r.addColorStop(1, 'rgba(' + col + ',0)'); g.fillStyle = r; g.fillRect(0, 0, s, s);
  g.fillStyle = 'rgba(' + col + ',1)'; g.beginPath(); g.moveTo(h, 3); g.quadraticCurveTo(h + 3, h - 3, s - 3, h); g.quadraticCurveTo(h + 3, h + 3, h, s - 3);
  g.quadraticCurveTo(h - 3, h + 3, 3, h); g.quadraticCurveTo(h - 3, h - 3, h, 3); g.fill();
  g.fillStyle = 'rgba(255,255,255,.95)'; g.beginPath(); g.arc(h, h, 2.6, 0, 6.2832); g.fill(); }); }
function ponto(col){ return sprite(24, function(g, s){ var h = s / 2, r = g.createRadialGradient(h, h, 0, h, h, h);
  r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(.22, 'rgba(' + col + ',1)'); r.addColorStop(.55, 'rgba(' + col + ',.28)'); r.addColorStop(1, 'rgba(' + col + ',0)');
  g.fillStyle = r; g.fillRect(0, 0, s, s); }); }
function montaSprites(){ if (spr) return; spr = { g: { ouro: brilho4(COR.ouro), claro: brilho4(COR.claro), lua: brilho4(COR.lua) },
  m: { lua: ponto(COR.lua), claro: ponto(COR.claro), aco: ponto(COR.aco) } }; }

/* ---------- população (coordenadas normalizadas: redimensionar nunca embaralha o céu) ---------- */
var rnd = function(a, b){ return a + Math.random() * (b - a); };
var pick = function(a){ return a[Math.floor(Math.random() * a.length)]; };
function popula(){
  LONGE = []; MEDIA = []; GRANDE = []; POEIRA = [];
  for (var i = 0; i < CFG.l; i++) LONGE.push({ x: Math.random(), y: Math.random(), r: rnd(.5, 1.05), a: rnd(.3, .68), d: .02, c: pick(['255,245,220', '255,245,220', '170,196,240']) });
  for (i = 0; i < CFG.m; i++) MEDIA.push({ x: Math.random(), y: Math.random(), s: rnd(5, 9), tw: rnd(.7, 1.9), ph: rnd(0, 6.28), d: .05, k: pick(['lua', 'lua', 'claro', 'aco']) });
  for (i = 0; i < CFG.g; i++) GRANDE.push({ x: i % 2 ? rnd(.03, .15) : rnd(.85, .97), y: Math.random(), s: rnd(10, 17), tw: rnd(.5, 1.1), ph: rnd(0, 6.28), d: .09, k: pick(['ouro', 'ouro', 'claro']) });
  for (i = 0; i < CFG.p; i++) POEIRA.push({ x: Math.random(), y: Math.random(), r: rnd(.7, 1.6), v: rnd(3, 9), ph: rnd(0, 6.28), d: .14 });
}
function tamanho(){
  var d = Math.min(window.devicePixelRatio || 1, nivel === 0 ? 1 : 1.5); W = window.innerWidth; H = window.innerHeight;
  cv.width = Math.round(W * d); cv.height = Math.round(H * d); cx.setTransform(d, 0, 0, d, 0, 0);
}
function desenha(t){
  cx.clearRect(0, 0, W, H); var i, s, y, a, T = t / 1000;
  cx.globalAlpha = 1;
  for (i = 0; i < LONGE.length; i++){ s = LONGE[i]; y = ((s.y * H - sy * s.d) % H + H) % H; cx.globalAlpha = s.a; cx.fillStyle = 'rgb(' + s.c + ')'; cx.fillRect(s.x * W, y, s.r * 1.6, s.r * 1.6); }
  for (i = 0; i < MEDIA.length; i++){ s = MEDIA[i]; y = ((s.y * H - sy * s.d) % H + H) % H; a = estatico ? .8 : .4 + .6 * (.5 + .5 * Math.sin(T * s.tw + s.ph));
    cx.globalAlpha = a; cx.drawImage(spr.m[s.k], s.x * W - s.s, y - s.s, s.s * 2, s.s * 2); }
  for (i = 0; i < POEIRA.length; i++){ s = POEIRA[i]; y = (((s.y * H - sy * s.d - T * s.v) % H) + H) % H; a = estatico ? .35 : .2 + .25 * (.5 + .5 * Math.sin(T * .8 + s.ph));
    cx.globalAlpha = a; cx.fillStyle = 'rgb(255,224,138)'; cx.beginPath(); cx.arc(s.x * W + (estatico ? 0 : Math.sin(T * .3 + s.ph) * 6), y, s.r, 0, 6.2832); cx.fill(); }
  for (i = 0; i < GRANDE.length; i++){ s = GRANDE[i]; y = ((s.y * H - sy * s.d) % H + H) % H; var k = estatico ? 1 : .86 + .22 * Math.sin(T * s.tw + s.ph), z = s.s * k * 2;
    cx.globalAlpha = estatico ? .9 : .7 + .3 * (.5 + .5 * Math.sin(T * s.tw + s.ph)); cx.drawImage(spr.g[s.k], s.x * W - z / 2, y - z / 2, z, z); }
  cx.globalAlpha = 1;
}
function quadro(t){
  if (!run) return; id = requestAnimationFrame(quadro);
  if (t - ultimo < 1000 / CFG.fps - 2) return;      /* aparelhos fracos: 30 quadros por segundo bastam */
  ultimo = t; desenha(t - t0);
}

/* ---------- foguetes ---------- */
var BLOQ = '.nome,.aninho,#benjamin,#um,.msg,.info,#count,.prazo-txt,.btn-principal,.acoes,.titulo,.sub,.fim,.assin,#frase,#contador,#orbita .mes text,#orbita .mes circle,#terra,.kicker';
function bloqueios(){
  var q = document.querySelectorAll(BLOQ), out = [], i, r;
  for (i = 0; i < q.length; i++){ r = q[i].getBoundingClientRect(); if (r.width > 0 && r.height > 0 && r.bottom > -80 && r.top < H + 80) out.push(r); }
  return out;
}
function faixa(lado){            /* centro do foguete circula só nas bordas; desktop tem faixa mais larga */
  var larg = W >= 900 ? [.03, .15] : [-.035, .015], a = larg[0] * W, b = larg[1] * W;
  return lado === 'e' ? [a, b] : [W - b, W - a];
}
function lacunas(f, bl, hw){
  var x0 = f[0] - hw, x1 = f[1] + hw, iv = [], i, g = [], cur = -70, fim = H + 70;
  for (i = 0; i < bl.length; i++) if (bl[i].right > x0 - 4 && bl[i].left < x1 + 4) iv.push([bl[i].top - 12, bl[i].bottom + 12]);
  iv.sort(function(a, b){ return a[0] - b[0]; });
  for (i = 0; i < iv.length; i++){ if (iv[i][0] > cur) g.push([cur, iv[i][0]]); cur = Math.max(cur, iv[i][1]); }
  if (cur < fim) g.push([cur, fim]);
  return g.filter(function(z){ return z[1] - z[0] >= 250; });
}
var SVG_F = '<svg viewBox="0 0 60 130" focusable="false"><g class="chama"><path d="M24 92c0 14 6 30 6 30s6-16 6-30z" fill="#FFC83D"/><path d="M27 92c0 8 3 16 3 16s3-8 3-16z" fill="#FFF5DC"/></g>' +
  '<path d="M30 4c10 10 14 26 14 46v40H16V50C16 30 20 14 30 4z" fill="#FFF5DC"/><path d="M30 4c10 10 14 26 14 46v40H30z" fill="#C9D4EE"/>' +
  '<path d="M16 62L4 86v10l12-8zM44 62l12 24v10l-12-8z" fill="#FFC83D"/><circle cx="30" cy="44" r="9" fill="#10265C" stroke="#7FA6E8" stroke-width="3"/><circle cx="27" cy="41" r="2.6" fill="#7FA6E8"/>' +
  '<rect x="16" y="86" width="28" height="6" fill="#B8801A"/></svg>';
function foguete(op){
  op = op || {};
  if (BN.reduce || document.hidden || fogAtivo || !started) return false;
  var host = document.getElementById('orbes'); if (!host || !host.animate) return false;
  var bl = bloqueios(), tam = W >= 900 ? rnd(28, 38) : rnd(28, 34), hw = tam * (W >= 900 ? .85 : .6), lados = ['e', 'd'].sort(function(){ return Math.random() - .5; }), L = null, f, gs, g;
  for (var i = 0; i < 2 && !L; i++){ f = faixa(lados[i]); gs = op.forcar ? [[-70, H + 70]] : lacunas(f, bl, hw); if (gs.length) { L = { lado: lados[i], f: f, g: pick(gs) }; } }
  if (!L) return false;
  g = L.g; var sobe = Math.random() < .5, topo = g[0] <= -60 ? -60 : g[0] + 52, base = g[1] >= H + 60 ? H + 60 : g[1] - 52;
  var y0 = sobe ? base : topo, y1 = sobe ? topo : base, curva = pick([-1, 0, 1]), amp = (L.f[1] - L.f[0]) * (curva ? .9 : .25);
  var xa = rnd(L.f[0], L.f[1]), xs = [xa, xa + curva * amp * .5, xa - curva * amp * .25, xa + curva * amp * .35];
  xs = xs.map(function(x){ return Math.max(L.f[0], Math.min(L.f[1], x)); });
  var P = [0, 1, 2, 3].map(function(k){ return { x: xs[k], y: y0 + (y1 - y0) * k / 3 }; });
  function ang(a, b){ return Math.atan2(b.y - a.y, b.x - a.x) * 180 / Math.PI + 90; }
  var A = [ang(P[0], P[1]), ang(P[0], P[2]), ang(P[1], P[3]), ang(P[2], P[3])];
  var dist = Math.abs(y1 - y0), dur = op.duracao || Math.max(4500, Math.min(10000, dist / 80 * 1000));
  var el = document.createElement('div'); el.className = 'foguete'; el.setAttribute('aria-hidden', 'true'); el.style.width = tam + 'px'; el.innerHTML = '<i class="rastro-f"></i>' + SVG_F;
  host.appendChild(el);
  var pos = function(p, a){ return 'translate3d(' + (p.x - tam / 2).toFixed(1) + 'px,' + (p.y - tam * .54).toFixed(1) + 'px,0) rotate(' + a.toFixed(1) + 'deg)'; };
  var kf = [{ transform: pos(P[0], A[0]), opacity: 0, offset: 0 }, { transform: pos(P[0], A[0]), opacity: .92, offset: .1 }, { transform: pos(P[1], A[1]), opacity: .95, offset: .36 },
            { transform: pos(P[2], A[2]), opacity: .95, offset: .7 }, { transform: pos(P[3], A[3]), opacity: .92, offset: .92 }, { transform: pos(P[3], A[3]), opacity: 0, offset: 1 }];
  var an; try { an = el.animate(kf, { duration: dur, easing: 'ease-in-out', fill: 'forwards' }); } catch (e) { host.removeChild(el); return false; }
  fogAtivo = { el: el, an: an }; lancados++; rota = L.lado + (sobe ? 's' : 'd') + curva;
  an.onfinish = function(){ if (el.parentNode) el.parentNode.removeChild(el); if (fogAtivo && fogAtivo.el === el) fogAtivo = null; };
  return true;
}
function limpaFoguete(){ if (fogAtivo){ try { fogAtivo.an.cancel(); } catch (e) {} if (fogAtivo.el.parentNode) fogAtivo.el.parentNode.removeChild(fogAtivo.el); fogAtivo = null; } }

/* ---------- estrelas cadentes ---------- */
function cadente(){
  if (BN.reduce || document.hidden || document.querySelector('.cad')) return false;
  var e = document.createElement('i'); e.className = 'cad'; e.setAttribute('aria-hidden', 'true');
  e.style.setProperty('--x', (8 + Math.random() * 54) + 'vw'); e.style.setProperty('--y', (3 + Math.random() * 28) + 'vh');
  (document.getElementById('orbes') || document.body).appendChild(e); setTimeout(function(){ if (e.parentNode) e.parentNode.removeChild(e); }, 1700); return true;
}

/* ---------- agenda natural ---------- */
function fogMs(){ var o = window.__fogMs; return o ? o : null; }
function agendaF(primeiro){
  clearTimeout(tmF); if (!run || BN.reduce) return; var o = fogMs();
  var d = primeiro ? (o ? o[0] : 4500) : (o ? o[1] : rnd(14000, 26000));
  tmF = setTimeout(function(){ var ok = foguete(); if (ok) agendaF(false); else tmF = setTimeout(function(){ agendaF(true); }, o ? o[1] : 3000); }, d);
}
function agendaC(){ clearTimeout(tmC); if (!run || BN.reduce) return; tmC = setTimeout(function(){ cadente(); agendaC(); }, rnd(9000, 16000)); }

/* ---------- parallax: um único listener passivo; só variável CSS + deslocamento do canvas ---------- */
var pars = [], tick = false;
function varre(){ tick = false; sy = window.pageYOffset || 0;
  for (var i = 0; i < pars.length; i++) pars[i].e.style.setProperty('--py', (-sy * pars[i].f).toFixed(1) + 'px');
  if (estatico && started) desenha(0); }
function parallax(){ pars = [].slice.call(document.querySelectorAll('[data-p]')).map(function(e){ return { e: e, f: parseFloat(e.getAttribute('data-p')) || 0 }; });
  if (BN.reduce || !pars.length) return;
  window.addEventListener('scroll', function(){ if (!tick) { tick = true; requestAnimationFrame(varre); } }, { passive: true }); }

/* ---------- ciclo de vida ---------- */
function start(){
  if (!cx || started && (run || estatico) || document.hidden) return;
  if (!started){ montaSprites(); tamanho(); popula(); started = true; t0 = performance.now(); }
  if (BN.reduce){ estatico = true; desenha(0); return; }
  if (run) return; run = true; agendado = true; id = requestAnimationFrame(quadro); agendaF(true); agendaC();
}
function stop(){ run = false; agendado = false; cancelAnimationFrame(id); clearTimeout(tmF); clearTimeout(tmC); limpaFoguete(); }
document.addEventListener('visibilitychange', function(){ if (document.hidden) stop(); else if (started && !estatico) start(); });
var rt; window.addEventListener('resize', function(){ clearTimeout(rt); rt = setTimeout(function(){ if (started && cx){ tamanho(); if (estatico || !run) desenha(0); } }, 180); });
BN.Espaco = {
  get n(){ return LONGE.length + MEDIA.length + GRANDE.length + POEIRA.length || CFG.l + CFG.m + CFG.g + CFG.p; },
  nivel: nivel,
  camadas: function(){ return { longe: CFG.l, media: CFG.m, grande: CFG.g, poeira: CFG.p }; },
  start: start, stop: stop, running: function(){ return run; }, estatico: function(){ return estatico; }, agendado: function(){ return agendado; },
  foguete: foguete, cadente: cadente, lancados: function(){ return lancados; }, ultimaRota: function(){ return rota; }, parallax: parallax
};
parallax();
if (cx && (BN.reduce)) { montaSprites(); tamanho(); popula(); started = true; estatico = true; t0 = performance.now(); desenha(0); }
})();
