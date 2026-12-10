(function(){'use strict';
var BN = window.BN = window.BN || {};
/* Céu: poucas estrelas cintilando devagar (canvas). Pausa com a aba oculta; nada em movimento reduzido. */
var cv = document.getElementById('sky'), cx = cv && cv.getContext && cv.getContext('2d');
var n = BN.reduce ? 0 : (BN.perf.baixo ? 18 : (window.innerWidth >= 768 ? 70 : 40));
var stars = [], W = 0, H = 0, run = false, id = 0, started = false;
var COR = ['255,245,220', '255,224,138', '127,166,232'];
function size(){ var d = Math.min(window.devicePixelRatio || 1, BN.perf.baixo ? 1 : 1.5); W = window.innerWidth; H = window.innerHeight;
  cv.width = W * d; cv.height = H * d; cx.setTransform(d, 0, 0, d, 0, 0); }
function mk(){ return { x: Math.random() * W, y: Math.random() * H, r: Math.random() * 1.2 + .4, tw: Math.random() * 1.2 + .4, ph: Math.random() * 6.28, c: COR[Math.floor(Math.random() * COR.length)] }; }
function draw(t){ cx.clearRect(0, 0, W, H);
  for (var i = 0; i < stars.length; i++){ var s = stars[i], a = .3 + .6 * (.5 + .5 * Math.sin(t / 1000 * s.tw + s.ph));
    cx.fillStyle = 'rgba(' + s.c + ',' + a.toFixed(2) + ')'; cx.beginPath(); cx.arc(s.x, s.y, s.r, 0, 6.2832); cx.fill(); } }
function frame(t){ if (!run) return; draw(t); id = requestAnimationFrame(frame); }
function start(){ if (!n || !cx || run || document.hidden) return; started = true;
  if (!stars.length) { size(); for (var i = 0; i < n; i++) stars.push(mk()); }
  run = true; id = requestAnimationFrame(frame); }
function stop(){ run = false; cancelAnimationFrame(id); }
document.addEventListener('visibilitychange', function(){ if (document.hidden) stop(); else if (started) start(); });
var rt; window.addEventListener('resize', function(){ clearTimeout(rt); rt = setTimeout(function(){ if (started && cx) { size(); stars = []; for (var i = 0; i < n; i++) stars.push(mk()); } }, 200); });
BN.Espaco = { n: n, start: start, stop: stop, running: function(){ return run; } };
})();
