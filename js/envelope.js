(function(){'use strict';
var BN = window.BN = window.BN || {};
/* Abertura do envelope (≈2 s): selo responde → brilho dourado → aba abre → carta emerge → partículas luminosas → transição para a página (órbita).
   O envelope fica estático até o toque; o cenário (#fundo/#sky/#orbes) é compartilhado e já está ativo atrás. "Pular" e Esc encerram na hora. */
var intro = BN.$('#intro'), env = BN.$('#envelope'), pular = BN.$('#pular'), page = BN.$('#page');
var st = 'idle', timers = [], fin = false, fx = null, anims = [];
var t = function(fn, ms){ timers.push(setTimeout(fn, ms)); };
/* o céu é decoração: se falhar, o convite abre do mesmo jeito */
function espaco(fn, a){ try { if (BN.Espaco && BN.Espaco[fn]) return BN.Espaco[fn](a); } catch (e) {} }
var arte = new Promise(function(res){ /* a arte do Benjamin já vem carregando enquanto o envelope abre */
  var i = new Image(), ok = function(){ res(); }; i.src = 'assets/benjamin.webp';
  (i.decode ? i.decode() : new Promise(function(r){ i.onload = r; i.onerror = r; })).then(ok, ok); setTimeout(ok, 6000);
});
/* partículas luminosas: WAAPI (só transform/opacity), menos no nível fraco, sempre removidas ao terminar/pular */
var NS = 'http://www.w3.org/2000/svg';
function limpaFx(){
  anims.forEach(function(a){ try { a.cancel(); } catch (e) {} }); anims = [];
  if (fx && fx.parentNode) fx.parentNode.removeChild(fx); fx = null;
}
function particulas(){
  if (BN.reduce || !env || !env.animate || !intro.parentNode) return;
  var r = env.getBoundingClientRect(), n = BN.perf && BN.perf.baixo ? 8 : 18, i;
  fx = document.createElement('div'); fx.className = 'fx-ab'; fx.setAttribute('aria-hidden', 'true'); intro.appendChild(fx);
  var ox = r.left + r.width / 2, oy = r.top + r.height * .36;
  for (i = 0; i < n; i++) {
    var estrela = i % 3 === 0, tam = estrela ? 15 + Math.random() * 13 : 5 + Math.random() * 6, el;
    if (estrela) { el = document.createElementNS(NS, 'svg'); el.setAttribute('viewBox', '0 0 24 24'); var u = document.createElementNS(NS, 'use'); u.setAttribute('href', '#e4'); el.appendChild(u); el.setAttribute('class', 'lum e'); }
    else { el = document.createElement('i'); el.className = 'lum c'; }
    el.style.width = el.style.height = tam + 'px'; el.style.marginLeft = el.style.marginTop = (-tam / 2) + 'px';
    el.style.left = (ox + (Math.random() - .5) * r.width * .55) + 'px'; el.style.top = (oy + (Math.random() - .5) * r.height * .12) + 'px';
    fx.appendChild(el);
    var ang = (-90 + (Math.random() - .5) * 120) * Math.PI / 180, d = r.height * (.35 + Math.random() * .7);
    var dx = Math.cos(ang) * d, dy = Math.sin(ang) * d, dur = 850 + Math.random() * 400;
    var a = el.animate([
      { transform: 'translate3d(0,0,0) scale(.3)', opacity: 0 },
      { transform: 'translate3d(' + (dx * .35).toFixed(1) + 'px,' + (dy * .35).toFixed(1) + 'px,0) scale(1)', opacity: 1, offset: .3 },
      { transform: 'translate3d(' + dx.toFixed(1) + 'px,' + dy.toFixed(1) + 'px,0) scale(.35)', opacity: 0 }
    ], { duration: dur, delay: Math.random() * 140, easing: 'cubic-bezier(.22,.8,.26,1)', fill: 'both' });
    anims.push(a);
    a.onfinish = (function(el){ return function(){ if (el.parentNode) el.parentNode.removeChild(el); }; })(el);
  }
  setTimeout(limpaFx, 1500);
}
function abrirPagina(){
  document.body.setAttribute('data-aberto', 'true');
  if (page) page.removeAttribute('aria-hidden');
  window.scrollTo(0, 0);
  var ae = document.activeElement; /* o foco não fica perdido no <body> quando o envelope some */
  if (page && (!ae || ae === document.body || (intro && intro.contains(ae)))) { page.setAttribute('tabindex', '-1'); try { page.focus({ preventScroll: true }); } catch (e) {} }
  espaco('start');
  try { document.dispatchEvent(new Event('bn:aberto')); } catch (e) {}
}
/* ms = duração do fade; limite = até quando vale esperar a arte (null = não espera) */
function finish(ms, limite){
  if (fin) return; fin = true;
  var espera = limite == null ? Promise.resolve() : Promise.race([arte, new Promise(function(r){ setTimeout(r, Math.max(0, limite - Date.now())); })]);
  espera.then(function(){
    abrirPagina(); intro.style.transitionDuration = ms + 'ms'; intro.classList.add('is-out');
    setTimeout(function(){ limpaFx(); if (intro.parentNode) intro.parentNode.removeChild(intro); st = 'done'; }, ms + 100);
  });
}
function open(){
  if (st !== 'idle') return; st = 'running'; env.setAttribute('disabled', '');
  var limite = Date.now() + 4200;
  if (BN.reduce) { finish(250, limite); return; }
  intro.classList.remove('tocado'); intro.classList.add('abrindo');             /* 0 ms: selo responde + brilho dourado */
  t(function(){ intro.classList.add('carta-sobe'); }, 640);                      /* aba já abriu (280–880 ms): a carta emerge */
  t(function(){ particulas(); espaco('cadente'); }, 720);  /* partículas luminosas + cadente do cenário */
  t(function(){ finish(500, limite); }, 1550);                                   /* transição para #volta; órbita começa em bn:aberto */
}
function skip(){ if (fin) return; st = 'running'; timers.forEach(clearTimeout); timers = []; limpaFx(); if (env) env.setAttribute('disabled', ''); finish(250, null); }
/* feedback imediato ao toque */
function solta(){ intro.classList.remove('tocado'); }
if (env) {
  env.addEventListener('pointerdown', function(){ if (st === 'idle') intro.classList.add('tocado'); });
  ['pointerup', 'pointercancel', 'pointerleave'].forEach(function(ev){ env.addEventListener(ev, solta); });
  document.addEventListener('pointerup', solta); window.addEventListener('blur', solta);
}
BN.Abertura = { open: open, skip: skip };
if (!intro) { abrirPagina(); return; }
env.addEventListener('click', open);
pular.addEventListener('click', skip);
document.addEventListener('keydown', function(e){ if (e.key === 'Escape' && intro.parentNode) skip(); });
espaco('start');
})();
