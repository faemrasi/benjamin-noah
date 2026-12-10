(function(){'use strict';
var BN = window.BN = window.BN || {};
var cv = document.getElementById('sky'), cx = cv && cv.getContext && cv.getContext('2d');
var n = BN.reduce ? 0 : (BN.perf.baixo ? 24 : (window.innerWidth >= 768 ? 110 : 60));
var stars = [], W = 0, H = 0, run = false, id = 0, last = 0, sy = 0, started = false, cadT = 0;
var COR = ['255,245,220', '255,200,61', '127,166,232', '255,255,255'];
function size(){ var d = Math.min(window.devicePixelRatio || 1, BN.perf.baixo ? 1 : 1.5); W = window.innerWidth; H = window.innerHeight;
  cv.width = W * d; cv.height = H * d; cx.setTransform(d, 0, 0, d, 0, 0); }
function mk(){ return { x: Math.random() * W, y: Math.random() * H, r: Math.random() * 1.4 + .35, tw: Math.random() * 2 + .6, ph: Math.random() * 6.28, d: Math.random() * .35 + .05, c: COR[Math.floor(Math.random() * COR.length)] }; }
function draw(t){ cx.clearRect(0, 0, W, H);
  for (var i = 0; i < stars.length; i++){ var s = stars[i], y = ((s.y - sy * s.d) % H + H) % H, a = .35 + .65 * (.5 + .5 * Math.sin(t / 1000 * s.tw + s.ph));
    cx.fillStyle = 'rgba(' + s.c + ',' + a.toFixed(2) + ')'; cx.beginPath(); cx.arc(s.x, y, s.r, 0, 6.2832); cx.fill(); } }
function frame(t){ if (!run) return; last = t; draw(t); id = requestAnimationFrame(frame); }
function start(){ if (!n || !cx || run || document.hidden) return; started = true;
  if (!stars.length) { size(); for (var i = 0; i < n; i++) stars.push(mk()); }
  run = true; id = requestAnimationFrame(frame); agendaCad(); }
function stop(){ run = false; cancelAnimationFrame(id); clearTimeout(cadT); }
function cadente(){ if (BN.reduce || document.querySelector('.cad')) return;
  var e = document.createElement('i'); e.className = 'cad'; e.style.setProperty('--x', (45 + Math.random() * 50) + 'vw'); e.style.setProperty('--y', (4 + Math.random() * 30) + 'vh');
  document.body.appendChild(e); setTimeout(function(){ if (e.parentNode) e.parentNode.removeChild(e); }, 1500); }
function agendaCad(){ clearTimeout(cadT); if (!run) return; cadT = setTimeout(function(){ cadente(); agendaCad(); }, 9000 + Math.random() * 7000); }
/* parallax por variável CSS (não conflita com as animações dos filhos) */
function parallax(){ var els = [].slice.call(document.querySelectorAll('[data-p]')); if (BN.reduce || !els.length) return; var tick = false;
  var go = function(){ tick = false; var y = window.pageYOffset || 0; sy = y; els.forEach(function(e){ e.style.setProperty('--py', (-y * e.getAttribute('data-p')).toFixed(1) + 'px'); }); };
  window.addEventListener('scroll', function(){ if (!tick) { tick = true; requestAnimationFrame(go); } }, { passive: true }); }
document.addEventListener('visibilitychange', function(){ if (document.hidden) stop(); else if (started) start(); });
var rt; window.addEventListener('resize', function(){ clearTimeout(rt); rt = setTimeout(function(){ if (started && cx) size(); }, 200); });
BN.Espaco = { n: n, start: start, stop: stop, running: function(){ return run; }, cadente: cadente, parallax: parallax };
})();
