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
var tmF = 0, tmC = 0, lancados = 0, rota = '', fogAtivo = null, agendado = false, ultVoo = null;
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
   Três formas determinísticas calculadas a partir de W/H reais (Bézier cúbica reamostrada por comprimento de arco):
   A diagonal ascendente (embaixo-esquerda -> cima-direita) · B travessia horizontal esq->dir com ondulação suave · C entra pela direita e sobe ao alto-esquerdo.
   A cada lançamento geramos VARIANTES da forma (pontos de passagem, altitude, curvatura) e voamos a mais visível com o scroll atual.
   O foguete vive em #voo (z 6: acima da página, abaixo do envelope; pointer-events:none). Opacidade pré-calculada: .95 em áreas livres,
   .25 sobre blocos de texto, 0 ("passa atrás") sobre o rosto e botões. O tempo é distribuído para demorar nos trechos livres e cruzar depressa os cobertos. */
var BLOQ = '.nome,.aninho,#benjamin,#um,.msg,.info,#count,.prazo-txt,.btn-principal,.acoes,.titulo,.sub,.fim,.assin,.pr-cont,#frase,#contador,#orbita .mes text,#orbita .mes circle,#terra,.kicker';
var OCULTA = '#benjamin,#um,.btn-principal,.acoes,#wa,#map,#cal,#som,.chip-som,button,summary,a.btn';          /* rosto e botões: o foguete some "atrás" */
var TRAJS = ['A', 'B', 'C'], NPT = 96, OP_BASE = .95, OP_TEXTO = .35, MIN_VIS = .3, INT_FOG = [8000, 15000], NVAR = 24, NVAR_FRACO = 12, NSORTEIO = 120, BOA_VIS = .7, ultTraj = '', voo = null;
function tamF(w){ return (w || W) >= 900 ? 52 : 44; }
function semente(n){ var a = n >>> 0; return function(){ a = (a + 0x6D2B79F5) >>> 0; var t = a; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function bez(P, t){ var u = 1 - t, a = u * u * u, b = 3 * u * u * t, c = 3 * u * t * t, d = t * t * t;
  return { x: a * P[0].x + b * P[1].x + c * P[2].x + d * P[3].x, y: a * P[0].y + b * P[1].y + c * P[2].y + d * P[3].y }; }
function dbez(P, t){ var u = 1 - t, a = 3 * u * u, b = 6 * u * t, c = 3 * t * t;
  return { x: a * (P[1].x - P[0].x) + b * (P[2].x - P[1].x) + c * (P[3].x - P[2].x), y: a * (P[1].y - P[0].y) + b * (P[2].y - P[1].y) + c * (P[3].y - P[2].y) }; }
function lerp(a, b, t){ return a + (b - a) * t; }
function base(nome, w, h, M){
  var a = Math.min(.05 * h, .06 * w), p = function(x, y){ return { x: x, y: y }; };
  if (nome === 'A') return [p(-M, h + M), p(.28 * w, .78 * h), p(.5 * w, .3 * h), p(w + M, -M)];
  if (nome === 'B') return [p(-M, .58 * h), p(.3 * w, .58 * h - a * 1.6), p(.64 * w, .46 * h + a * 1.6), p(w + M, .4 * h)];
  return [p(w + M, .7 * h), p(.74 * w, .64 * h), p(.4 * w, .42 * h), p(-M, .04 * h)];
}
function variante(nome, w, h, M, r){          /* mesma forma, outros pontos de passagem; r = gerador com semente */
  var p = function(x, y){ return { x: x, y: y }; }, S, E, k, n, L, bow, P1, P2;
  if (nome === 'B'){
    var y0 = lerp(.1 * h, .9 * h, r()), dy = (r() * 2 - 1) * Math.min(.18 * h, .3 * w), y1 = Math.max(.08 * h, Math.min(.92 * h, y0 + dy)), a = Math.min(.05 * h, .06 * w) * (.4 + r());
    return [p(-M, y0), p(lerp(.2, .4, r()) * w, lerp(y0, y1, .33) - a * (r() * 2 - 1.2)), p(lerp(.55, .75, r()) * w, lerp(y0, y1, .67) + a * (r() * 2 - .8)), p(w + M, y1)];
  }
  if (nome === 'A'){
    S = r() < .5 ? p(-M, lerp(.55 * h, h + M, r())) : p(lerp(-M, .45 * w, r()), h + M);
    E = r() < .5 ? p(lerp(.55 * w, w + M, r()), -M) : p(w + M, lerp(-M, .45 * h, r()));
  } else {
    S = p(w + M, lerp(.4 * h, .95 * h, r()));
    E = r() < .5 ? p(-M, lerp(-M, .3 * h, r())) : p(lerp(-M, .3 * w, r()), -M);
  }
  L = Math.hypot(E.x - S.x, E.y - S.y); n = { x: -(E.y - S.y) / L, y: (E.x - S.x) / L };
  P1 = []; k = [.3, .64];
  for (var i = 0; i < 2; i++){ bow = (r() * 2 - 1) * .18 * L; P1.push(p(lerp(S.x, E.x, k[i]) + n.x * bow, lerp(S.y, E.y, k[i]) + n.y * bow)); }
  if (nome === 'C') P1[0] = p(lerp(S.x, E.x, .26), S.y + (E.y - S.y) * .08 + (r() * 2 - 1) * .05 * h);          /* entra quase de lado e só então sobe */
  return [S, P1[0], P1[1], E];
}
function amostra(P, w, h){
  var D = 300, d = [], acc = [0], i, k, t, q, j = 0, pts = [], vx0 = 1e9, vx1 = -1e9, vy0 = 1e9, vy1 = -1e9;
  for (i = 0; i <= D; i++) d.push(bez(P, i / D));
  for (i = 1; i <= D; i++) acc.push(acc[i - 1] + Math.hypot(d[i].x - d[i - 1].x, d[i].y - d[i - 1].y));
  var tot = acc[D];
  for (k = 0; k < NPT; k++){
    q = tot * k / (NPT - 1); while (j < D - 1 && acc[j + 1] < q) j++;
    t = (j + (acc[j + 1] > acc[j] ? (q - acc[j]) / (acc[j + 1] - acc[j]) : 0)) / D;
    var c = bez(P, t), v = dbez(P, t), an = Math.atan2(v.y, v.x) * 180 / Math.PI + 90;      /* o nariz do SVG aponta para cima */
    an = ((an % 360) + 360) % 360; pts.push({ x: +c.x.toFixed(2), y: +c.y.toFixed(2), ang: +an.toFixed(2) });
    if (c.x >= 0 && c.x <= w && c.y >= 0 && c.y <= h){ vx0 = Math.min(vx0, c.x); vx1 = Math.max(vx1, c.x); vy0 = Math.min(vy0, c.y); vy1 = Math.max(vy1, c.y); }
  }
  return { comprimento: tot, pontos: pts, cobertura: { x: vx1 > vx0 ? +((vx1 - vx0) / w).toFixed(3) : 0, y: vy1 > vy0 ? +((vy1 - vy0) / h).toFixed(3) : 0 } };
}
function trajetoria(nome, w, h, v){          /* v = 0 (padrão): forma base; v >= 1: variante determinística (descartada se não cobrir >= 60%) */
  w = w || W || window.innerWidth; h = h || H || window.innerHeight; if (TRAJS.indexOf(nome) < 0) nome = 'A'; v = v | 0;
  var M = tamF(w) * 2.4, T = amostra(base(nome, w, h, M), w, h);
  if (v > 0){ var r = semente(TRAJS.indexOf(nome) * 7919 + v * 104729 + w * 31 + h), tent;
    for (tent = 0; tent < 8; tent++){ var V = amostra(variante(nome, w, h, M, r), w, h); if (Math.max(V.cobertura.x, V.cobertura.y) >= .6){ T = V; break; } } }
  T.nome = nome; T.variante = v; return T;
}
function bloqueios(){          /* [{r, z}] z=0: some (rosto/botões) · z=1: texto (.25) */
  if (!document.body.hasAttribute('data-aberto')){          /* envelope: o foguete evita passar ATRÁS dele (z6 < z50), onde não seria visto */
    var ev = document.querySelectorAll('#envelope,.toque'), o2 = [], k;
    for (k = 0; k < ev.length; k++){ var rr = ev[k].getBoundingClientRect(); if (rr.width > 0) o2.push({ r: rr, z: 0 }); }
    return o2;
  }
  var q = document.querySelectorAll(BLOQ + ',' + OCULTA), out = [], i, r, e;
  for (i = 0; i < q.length; i++){ e = q[i]; r = e.getBoundingClientRect();
    if (r.width > 0 && r.height > 0 && r.bottom > -80 && r.top < H + 80 && getComputedStyle(e).visibility !== 'hidden') out.push({ r: r, z: e.matches(OCULTA) ? 0 : 1 }); }
  return out;
}
/* nível de opacidade de cada amostra (com 1 amostra de folga: a interpolação linear não deixa opacidade alta dentro do bloco) */
function niveis(P, tam, bl){
  var n = P.length, rt = tam * .2, rh = tam * .6, raw = [], out = [], i, k, b, r, z, rad;
  for (i = 0; i < n; i++){ z = 2;
    for (k = 0; k < bl.length && z; k++){ b = bl[k]; r = b.r; rad = b.z ? rt : rh;          /* rosto/botões: folga maior */
      if (P[i].x > r.left - rad && P[i].x < r.right + rad && P[i].y > r.top - rad && P[i].y < r.bottom + rad) z = Math.min(z, b.z); }
    raw.push(z); }
  for (i = 0; i < n; i++) out.push(Math.min(raw[i], i > 0 ? raw[i - 1] : 2, i < n - 1 ? raw[i + 1] : 2));
  return out;
}
var NIVOP = [0, OP_TEXTO, OP_BASE];
/* offsets de tempo: devagar nos trechos livres, rápido sobre blocos e fora da tela; suavizado para não "arrancar" */
function tempos(P, lv){
  var n = P.length, w = [], s = [], i, k, c, tot = 0, off = [0];
  for (i = 0; i < n; i++) w.push(P[i].x < -10 || P[i].x > W + 10 || P[i].y < -10 || P[i].y > H + 10 ? .2 : (lv[i] === 2 ? 1 : .08));
  for (i = 0; i < n; i++){ c = 0; for (k = -2; k <= 2; k++) c += w[Math.max(0, Math.min(n - 1, i + k))]; s.push(c / 5); }
  for (i = 1; i < n; i++) off.push(off[i - 1] + (s[i] + s[i - 1]) / 2);
  tot = off[n - 1]; for (i = 0; i < n; i++) off[i] = off[i] / tot; return off;
}
/* fração de tempo "visível" (dentro da tela e opacidade >= .7) e maior trecho contínuo, em fração do voo */
function visibilidade(P, lv, off){
  var vis = 0, run = 0, maior = 0, i, ok;
  for (i = 0; i < P.length - 1; i++){ ok = lv[i] === 2 && lv[i + 1] === 2 && P[i].x > 0 && P[i].x < W && P[i].y > 0 && P[i].y < H && P[i + 1].x > 0 && P[i + 1].x < W && P[i + 1].y > 0 && P[i + 1].y < H;
    if (ok){ vis += off[i + 1] - off[i]; run += off[i + 1] - off[i]; maior = Math.max(maior, run); } else run = 0; }
  return { frac: vis, trecho: maior };
}
function centralidade(P){          /* 0..1: quão perto do centro da tela o caminho passa (sem blocos, todas as variantes empatam: prefere as que cruzam o meio) */
  var m = 1e9, i, d, cx = W / 2, cy = H / 2; for (i = 0; i < P.length; i++){ d = Math.hypot(P[i].x - cx, P[i].y - cy); if (d < m) m = d; }
  return Math.max(0, 1 - m / (.5 * Math.min(W, H)));
}
function plano(nome, bl, tam){          /* escolhe, entre NVAR variantes (0 = forma base), a de maior visibilidade; desempate aleatório */
  var melhor = null, v, T, lv, off, vb, sc, dur, N = nivel === 0 ? NVAR_FRACO : NVAR;
  for (var i = 0; i < N; i++){
    v = i ? 1 + Math.floor(Math.random() * (NSORTEIO - 1)) : 0;          /* forma base + variantes sorteadas: poucas avaliações, mas variadas */
    T = trajetoria(nome, W, H, v); lv = niveis(T.pontos, tam, bl); off = tempos(T.pontos, lv); vb = visibilidade(T.pontos, lv, off);
    dur = Math.max(6500, Math.min(7000, T.comprimento / 150 * 1000));
    sc = vb.frac + .5 * Math.min(1, vb.trecho * dur / 2000) + .28 * centralidade(T.pontos) + Math.random() * .02;
    if (!melhor || sc > melhor.sc) melhor = { sc: sc, T: T, lv: lv, off: off, vb: vb, dur: dur, v: v };
    if (i >= 3 && vb.frac >= BOA_VIS && vb.trecho * dur >= 2500) break;          /* já é boa o bastante: não gasta mais CPU na thread principal (R4-01) */
  }
  melhor.avaliadas = Math.min(i + 1, N);
  return melhor;
}
var SVG_F = '<svg viewBox="0 0 60 130" focusable="false"><g class="chama"><path d="M24 92c0 14 6 30 6 30s6-16 6-30z" fill="#FFC83D"/><path d="M27 92c0 8 3 16 3 16s3-8 3-16z" fill="#FFF5DC"/></g>' +
  '<path d="M30 4c10 10 14 26 14 46v40H16V50C16 30 20 14 30 4z" fill="#FFF5DC"/><path d="M30 4c10 10 14 26 14 46v40H30z" fill="#C9D4EE"/>' +
  '<path d="M16 62L4 86v10l12-8zM44 62l12 24v10l-12-8z" fill="#FFC83D"/><circle cx="30" cy="44" r="9" fill="#10265C" stroke="#7FA6E8" stroke-width="3"/><circle cx="27" cy="41" r="2.6" fill="#7FA6E8"/>' +
  '<rect x="16" y="86" width="28" height="6" fill="#B8801A"/></svg>';
function montaKf(P, tam, hgt, lv, off){
  var n = P.length, i, out = [];
  for (i = 0; i < n; i++){
    var e = Math.min(i, n - 1 - i), ent = Math.min(1, e / 4);
    out.push({ transform: 'translate3d(' + (P[i].x - tam / 2).toFixed(1) + 'px,' + (P[i].y - hgt / 2).toFixed(1) + 'px,0) rotate(' + P[i].ang.toFixed(1) + 'deg) scale(' + (.55 + .45 * ent).toFixed(2) + ')',
      opacity: +(NIVOP[lv[i]] * ent).toFixed(3), offset: i === n - 1 ? 1 : +off[i].toFixed(5) });
  }
  return out;
}
function camada(){
  if (voo || !document.body) return voo; voo = document.createElement('div'); voo.id = 'voo'; voo.setAttribute('aria-hidden', 'true'); document.body.appendChild(voo); return voo;
}
function foguete(op){
  op = op || {};
  if (BN.reduce || document.hidden || fogAtivo || !started) return false;
  var host = camada(); if (!host || !host.animate) return false;
  var nome = TRAJS.indexOf(op.traj) >= 0 ? op.traj : pick(TRAJS.filter(function(n){ return n !== ultTraj; }));
  var tam = tamF(), hgt = tam * 130 / 60, bl = bloqueios(), pl = plano(nome, bl, tam), T = pl.T, kf = montaKf(T.pontos, tam, hgt, pl.lv, pl.off);
  if (!op.forcar && pl.vb.frac < MIN_VIS) return false;          /* só lança se for ser visto; a agenda tenta de novo logo depois (a página rola) */
  var dur = op.duracao || pl.dur;
  var el = document.createElement('div'); el.className = 'foguete'; el.setAttribute('aria-hidden', 'true'); el.style.width = tam + 'px'; el.innerHTML = '<i class="rastro-f"></i>' + SVG_F;
  host.appendChild(el);
  var an; try { an = el.animate(kf, { duration: dur, easing: 'linear', fill: 'forwards' }); } catch (e) { host.removeChild(el); return false; }
  fogAtivo = { el: el, an: an, P: T.pontos, tam: tam, hgt: hgt, off: pl.off }; lancados++; rota = nome; ultTraj = nome; ultVoo = { traj: nome, variante: pl.v, visivel: pl.vb.frac, trecho: pl.vb.trecho, duracao: dur, avaliadas: pl.avaliadas };
  an.onfinish = function(){ if (el.parentNode) el.parentNode.removeChild(el); if (fogAtivo && fogAtivo.el === el) fogAtivo = null; if (run && !fogMs()) agendaF(false); };
  return true;
}
function reOpacidade(){          /* a página rolou durante o voo: recalcula só a opacidade (posições e tempos ficam; mantém o tempo da animação) */
  var f = fogAtivo; if (!f || !f.an.effect || !f.an.effect.setKeyframes) return;
  try { f.an.effect.setKeyframes(montaKf(f.P, f.tam, f.hgt, niveis(f.P, f.tam, bloqueios()), f.off)); } catch (e) {}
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
  tmF = setTimeout(function(){ var ok = foguete(); if (ok) { if (fogMs()) agendaF(false); } else tmF = setTimeout(function(){ agendaF(true); }, o ? o[1] : 3000); }, d);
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
  camada();
  if (run) return; run = true; agendado = true; id = requestAnimationFrame(quadro); agendaF(true); agendaC();
}
function stop(){ run = false; agendado = false; cancelAnimationFrame(id); clearTimeout(tmF); clearTimeout(tmC); limpaFoguete(); }
document.addEventListener('visibilitychange', function(){ if (document.hidden) stop(); else if (!estatico) start(); });
var rt; window.addEventListener('resize', function(){ clearTimeout(rt); rt = setTimeout(function(){ if (started && cx){ var w0 = W; tamanho(); if (W !== w0) limpaFoguete(); else if (fogAtivo) reOpacidade(); if (estatico || !run) desenha(0); } }, 180); });
/* a página ficou visível ou o layout mudou (abrir presentes): a opacidade do foguete acompanha os blocos reais */
document.addEventListener('bn:aberto', function(){ if (fogAtivo) reOpacidade(); });
document.addEventListener('toggle', function(){ if (fogAtivo) reOpacidade(); }, true);
BN.Espaco = {
  get n(){ return LONGE.length + MEDIA.length + GRANDE.length + POEIRA.length || CFG.l + CFG.m + CFG.g + CFG.p; },
  nivel: nivel,
  camadas: function(){ return { longe: CFG.l, media: CFG.m, grande: CFG.g, poeira: CFG.p }; },
  start: start, stop: stop, running: function(){ return run; }, estatico: function(){ return estatico; }, agendado: function(){ return agendado; },
  foguete: foguete, trajetoria: trajetoria, ultimoVoo: function(){ return ultVoo; }, camada: camada, intervalo: intervalo, cadente: cadente, lancados: function(){ return lancados; }, ultimaRota: function(){ return rota; }, parallax: parallax
};
parallax();
if (cx && (BN.reduce)) { montaSprites(); tamanho(); popula(); started = true; estatico = true; t0 = performance.now(); desenha(0); }
})();
