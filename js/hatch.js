(function(){'use strict';
var BN = window.BN = window.BN || {};
var intro = BN.$('#intro'), seal = BN.$('#btn-iniciar'), pular = BN.$('#pular'), page = BN.$('#page'), rever = BN.$('#rever');
var st = 'idle', timers = [], fin = false, tLoad = Date.now(), tStart = 0, curto = false;
var visto = BN.store.get('bn.visto', '') === '1', forcar = /abertura/.test(location.hash);
var sfx = function(n){ try { if (BN.Som && BN.Som.sfx) BN.Som.sfx(n); } catch (e) {} };
var t = function(fn, ms){ timers.push(setTimeout(fn, ms)); };

/* Pré-carrega a arte do Benjamin durante a sequência */
var fairyReady = new Promise(function(res){
  var i = new Image(), ok = function(){ res(); };
  i.src = 'assets/benjamin.webp';
  (i.decode ? i.decode() : new Promise(function(r){ i.onload = r; i.onerror = r; })).then(ok, ok);
  setTimeout(ok, 6000);
});

function abrirPagina(){
  document.body.setAttribute('data-aberto', 'true');
  if (page) page.removeAttribute('aria-hidden');
  window.scrollTo(0, 0);
  var ae = document.activeElement; /* o foco não pode ficar perdido no <body> quando a abertura some */
  if (page && (!ae || ae === document.body || (intro && intro.contains(ae)))) { page.setAttribute('tabindex', '-1'); try { page.focus({ preventScroll: true }); } catch (e) {} }
  BN.Revelar.init(); BN.Espaco.start(); BN.Espaco.parallax();
  if (BN.Orbita && BN.Orbita.init) BN.Orbita.init();
  BN.store.set('bn.visto', '1');
  if (rever && (visto && !forcar || curto)) rever.hidden = false;
}
/* ms = duração do fade da abertura; limite = instante (Date.now) até o qual vale esperar a imagem; null = não esperar */
function finish(ms, limite){
  if (fin) return; fin = true;
  var espera = limite == null ? Promise.resolve() : Promise.race([fairyReady, new Promise(function(r){ setTimeout(r, Math.max(0, limite - Date.now())); })]);
  espera.then(function(){
    abrirPagina(); intro.classList.add('is-out');
    setTimeout(function(){ if (intro.parentNode) intro.parentNode.removeChild(intro); st = 'done'; }, ms + 300);
  });
}
function open(){
  if (st !== 'idle') return; st = 'running'; tStart = Date.now(); seal.setAttribute('disabled', ''); sfx('boot');
  var limite = tStart + 4200;
  if (BN.reduce) { t(function(){ finish(300, limite); }, 350); return; }
  intro.classList.add('s-leds');
  t(function(){ intro.classList.add('s-trinco'); sfx('trinco'); }, 900);
  t(function(){ intro.classList.add('s-iris'); sfx('iris'); }, 1600);
  t(function(){ intro.classList.add('s-luz'); sfx('bip'); }, 2200);
  t(function(){ intro.classList.add('s-camera'); }, 2600);
  t(function(){ finish(700, limite); }, 3700);
}
function skip(){ if (st === 'done' || fin) return; st = 'running'; timers.forEach(clearTimeout); timers = []; seal.setAttribute('disabled', ''); finish(250, null); }
function curtinha(){ curto = true; st = 'running'; seal.setAttribute('disabled', ''); intro.classList.add('s-luz'); t(function(){ finish(500, tLoad + 1400); }, 450); }
function replay(){ try { location.hash = 'abertura'; } catch (e) {} location.reload(); }

BN.Abertura = { open: open, skip: skip, replay: replay };
if (!intro) { abrirPagina(); return; }
seal.addEventListener('click', open);
pular.addEventListener('click', skip);
document.addEventListener('keydown', function(e){ if (e.key === 'Escape' && intro.parentNode) skip(); });
if (rever) rever.addEventListener('click', function(e){ e.preventDefault(); replay(); });
BN.Espaco.start();
if (visto && !forcar) curtinha();
})();
