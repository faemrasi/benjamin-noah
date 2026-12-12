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

/* ---------- foguetes ----------
   Três trajetórias determinísticas calculadas a partir de W/H reais (curvas Bézier reamostradas por comprimento de arco):
   A diagonal ascendente (embaixo-esquerda -> cima-direita) · B travessia horizontal esq->dir com ondulação suave · C entra pela direita e sobe ao alto-esquerdo.
   O foguete vive em #orbes (z 2, atrás de #page); sobre blocos importantes a opacidade cai para .22, pré-calculada em keyframes no lançamento. */
var BLOQ = '.nome,.aninho,#benjamin,#um,.msg,.info,#count,.prazo-txt,.btn-principal,.acoes,.titulo,.sub,.fim,.assin,#frase,#contador,#orbita .mes text,#orbita .mes circle,#terra,.kicker';
var TRAJS = ['A', 'B', 'C'], NPT = 64, OP_BASE = .95, OP_BAIXA = .26, INT_FOG = [8000, 15000], ultTraj = '';
function tamF(w){ return (w || W) >= 900 ? 42 : 34; }
function bez(P, t){ var u = 1 - t, a = u * u * u, b = 3 * u * u * t, c = 3 * u * t * t, d = t * t * t;
  return { x: a * P[0].x + b * P[1].x + c * P[2].x + d * P[3].x, y: a * P[0].y + b * P[1].y + c * P[2].y + d * P[3].y }; }
function dbez(P, t){ var u = 1 - t, a = 3 * u * u, b = 6 * u * t, c = 3 * t * t;
  return { x: a * (P[1].x - P[0].x) + b * (P[2].x - P[1].x) + c * (P[3].x - P[2].x), y: a * (P[1].y - P[0].y) + b * (P[2].y - P[1].y) + c * (P[3].y - P[2].y) }; }
function controles(nome, w, h){
  var M = tamF(w) * 2.4, a = Math.min(.05 * h, .06 * w), p = function(x, y){ return { x: x, y: y }; };
  if (nome === 'A') return [p(-M, h + M), p(.28 * w, .78 * h), p(.5 * w, .3 * h), p(w + M, -M)];
  if (nome === 'B') return [p(-M, .58 * h), p(.3 * w, .58 * h - a * 1.6), p(.64 * w, .46 * h + a * 1.6), p(w + M, .4 * h)];
  return [p(w + M, .7 * h), p(.74 * w, .64 * h), p(.4 * w, .42 * h), p(-M, .04 * h)];
}
function trajetoria(nome, w, h){
  w = w || W || window.innerWidth; h = h || H || window.innerHeight; if (TRAJS.indexOf(nome) < 0) nome = 'A';
  var P = controles(nome, w, h), D = 240, d = [], acc = [0], i, k, t, q, ang0 = 0;
  for (i = 0; i <= D; i++) d.push(bez(P, i / D));
  for (i = 1; i <= D; i++) acc.push(acc[i - 1] + Math.hypot(d[i].x - d[i - 1].x, d[i].y - d[i - 1].y));
  var pts = [], j = 0, tot = acc[D], vx0 = 1e9, vx1 = -1e9, vy0 = 1e9, vy1 = -1e9;
  for (k = 0; k < NPT; k++){
    q = tot * k / (NPT - 1); while (j < D - 1 && acc[j + 1] < q) j++;
    t = (j + (acc[j + 1] > acc[j] ? (q - acc[j]) / (acc[j + 1] - acc[j]) : 0)) / D;
    var c = bez(P, t), v = dbez(P, t), an = Math.atan2(v.y, v.x) * 180 / Math.PI + 90;      /* o nariz do SVG aponta para cima */
    an = ((an % 360) + 360) % 360; pts.push({ x: +c.x.toFixed(2), y: +c.y.toFixed(2), ang: +an.toFixed(2) });
    if (c.x >= 0 && c.x <= w && c.y >= 0 && c.y <= h){ vx0 = Math.min(vx0, c.x); vx1 = Math.max(vx1, c.x); vy0 = Math.min(vy0, c.y); vy1 = Math.max(vy1, c.y); }
  }
  return { nome: nome, comprimento: tot, pontos: pts, cobertura: { x: vx1 > vx0 ? +((vx1 - vx0) / w).toFixed(3) : 0, y: vy1 > vy0 ? +((vy1 - vy0) / h).toFixed(3) : 0 } };
}
function bloqueios(){
  if (!document.body.hasAttribute('data-aberto')) return [];          /* envelope: #page está oculta, nada a proteger */
  var q = document.querySelectorAll(BLOQ), out = [], i, r;
  for (i = 0; i < q.length; i++){ r = q[i].getBoundingClientRect();
    if (r.width > 0 && r.height > 0 && r.bottom > -80 && r.top < H + 80 && getComputedStyle(q[i]).visibility !== 'hidden') out.push(r); }
  return out;
}
var SVG_F = '<svg viewBox="0 0 60 130" focusable="false"><g class="chama"><path d="M24 92c0 14 6 30 6 30s6-16 6-30z" fill="#FFC83D"/><path d="M27 92c0 8 3 16 3 16s3-8 3-16z" fill="#FFF5DC"/></g>' +
  '<path d="M30 4c10 10 14 26 14 46v40H16V50C16 30 20 14 30 4z" fill="#FFF5DC"/><path d="M30 4c10 10 14 26 14 46v40H30z" fill="#C9D4EE"/>' +
  '<path d="M16 62L4 86v10l12-8zM44 62l12 24v10l-12-8z" fill="#FFC83D"/><circle cx="30" cy="44" r="9" fill="#10265C" stroke="#7FA6E8" stroke-width="3"/><circle cx="27" cy="41" r="2.6" fill="#7FA6E8"/>' +
  '<rect x="16" y="86" width="28" height="6" fill="#B8801A"/></svg>';
/* keyframes de transform + opacidade; a opacidade cai onde o corpo do foguete cruzaria um bloco importante (com 1 amostra de folga) */
function montaKf(P, tam, hgt, bl){
  var n = P.length, rad = tam * .95 + 8, dim = [], i, k, r, out = [];
  for (i = 0; i < n; i++){ dim[i] = false;
    for (k = 0; k < bl.length && !dim[i]; k++){ r = bl[k]; dim[i] = P[i].x > r.left - rad && P[i].x < r.right + rad && P[i].y > r.top - rad && P[i].y < r.bottom + rad; } }
  for (i = 0; i < n; i++){
    var ds = dim[i] || (i > 0 && dim[i - 1]) || (i < n - 1 && dim[i + 1]), e = Math.min(i, n - 1 - i), ent = Math.min(1, e / 3);
    out.push({ transform: 'translate3d(' + (P[i].x - tam / 2).toFixed(1) + 'px,' + (P[i].y - hgt / 2).toFixed(1) + 'px,0) rotate(' + P[i].ang.toFixed(1) + 'deg) scale(' + (.55 + .45 * ent).toFixed(2) + ')',
      opacity: +((ds ? OP_BAIXA : OP_BASE) * ent).toFixed(3), offset: i / (n - 1) });
  }
  return out;
}
function foguete(op){
  op = op || {};
  if (BN.reduce || document.hidden || fogAtivo || !started) return false;
  var host = document.getElementById('orbes'); if (!host || !host.animate) return false;
  var nome = TRAJS.indexOf(op.traj) >= 0 ? op.traj : pick(TRAJS.filter(function(n){ return n !== ultTraj; }));
  var T = trajetoria(nome), tam = tamF(), hgt = tam * 130 / 60, kf = montaKf(T.pontos, tam, hgt, bloqueios());
  var dur = op.duracao || Math.max(4000, Math.min(7000, T.comprimento / 280 * 1000));
  var el = document.createElement('div'); el.className = 'foguete'; el.setAttribute('aria-hidden', 'true'); el.style.width = tam + 'px'; el.innerHTML = '<i class="rastro-f"></i>' + SVG_F;
  host.appendChild(el);
  var an; try { an = el.animate(kf, { duration: dur, easing: 'cubic-bezier(.33,0,.67,1)', fill: 'forwards' }); } catch (e) { host.removeChild(el); return false; }
  fogAtivo = { el: el, an: an, P: T.pontos, tam: tam, hgt: hgt }; lancados++; rota = nome; ultTraj = nome;
  an.onfinish = function(){ if (el.parentNode) el.parentNode.removeChild(el); if (fogAtivo && fogAtivo.el === el) fogAtivo = null; };
  return true;
}
function reOpacidade(){          /* a página rolou durante o voo: recalcula só os blocos (mantém o tempo da animação) */
  var f = fogAtivo; if (!f || !f.an.effect || !f.an.effect.setKeyframes) return;
  try { f.an.effect.setKeyframes(montaKf(f.P, f.tam, f.hgt, bloqueios())); } catch (e) {}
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
function intervalo(){ return rnd(INT_FOG[0], INT_FOG[1]); }
function fogMs(){ var o = window.__fogMs; return o ? o : null; }
function agendaF(primeiro){
  clearTimeout(tmF); if (!run || BN.reduce) return; var o = fogMs();
  var d = primeiro ? (o ? o[0] : 4500) : (o ? o[1] : intervalo());
  tmF = setTimeout(function(){ var ok = foguete(); if (ok) agendaF(false); else tmF = setTimeout(function(){ agendaF(true); }, o ? o[1] : 3000); }, d);
}
function agendaC(){ clearTimeout(tmC); if (!run || BN.reduce) return; tmC = setTimeout(function(){ cadente(); agendaC(); }, rnd(9000, 16000)); }

/* ---------- parallax: um único listener passivo; só variável CSS + deslocamento do canvas ---------- */
var pars = [], tick = false;
function varre(){ tick = false; sy = window.pageYOffset || 0;
  for (var i = 0; i < pars.length; i++) pars[i].e.style.setProperty('--py', (-sy * pars[i].f).toFixed(1) + 'px');
  if (fogAtivo) reOpacidade();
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
var rt; window.addEventListener('resize', function(){ clearTimeout(rt); rt = setTimeout(function(){ if (started && cx){ tamanho(); limpaFoguete(); if (estatico || !run) desenha(0); } }, 180); });
BN.Espaco = {
  get n(){ return LONGE.length + MEDIA.length + GRANDE.length + POEIRA.length || CFG.l + CFG.m + CFG.g + CFG.p; },
  nivel: nivel,
  camadas: function(){ return { longe: CFG.l, media: CFG.m, grande: CFG.g, poeira: CFG.p }; },
  start: start, stop: stop, running: function(){ return run; }, estatico: function(){ return estatico; }, agendado: function(){ return agendado; },
  foguete: foguete, trajetoria: trajetoria, intervalo: intervalo, cadente: cadente, lancados: function(){ return lancados; }, ultimaRota: function(){ return rota; }, parallax: parallax
};
parallax();
if (cx && (BN.reduce)) { montaSprites(); tamanho(); popula(); started = true; estatico = true; t0 = performance.now(); desenha(0); }
})();
