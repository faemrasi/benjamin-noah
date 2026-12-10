(function(){'use strict';
var BN = window.BN = window.BN || {};
/* Abertura do envelope (≈2 s): selo some, aba abre, cartão sobe, envelope desaparece. "Pular" e Esc encerram na hora. */
var intro = BN.$('#intro'), env = BN.$('#envelope'), pular = BN.$('#pular'), page = BN.$('#page');
var st = 'idle', timers = [], fin = false;
var t = function(fn, ms){ timers.push(setTimeout(fn, ms)); };
var arte = new Promise(function(res){ /* a arte do Benjamin já vem carregando enquanto o envelope abre */
  var i = new Image(), ok = function(){ res(); }; i.src = 'assets/benjamin.webp';
  (i.decode ? i.decode() : new Promise(function(r){ i.onload = r; i.onerror = r; })).then(ok, ok); setTimeout(ok, 6000);
});
function abrirPagina(){
  document.body.setAttribute('data-aberto', 'true');
  if (page) page.removeAttribute('aria-hidden');
  window.scrollTo(0, 0);
  var ae = document.activeElement; /* o foco não fica perdido no <body> quando o envelope some */
  if (page && (!ae || ae === document.body || (intro && intro.contains(ae)))) { page.setAttribute('tabindex', '-1'); try { page.focus({ preventScroll: true }); } catch (e) {} }
  BN.Espaco.start();
  try { document.dispatchEvent(new Event('bn:aberto')); } catch (e) {}
}
/* ms = duração do fade; limite = até quando vale esperar a arte (null = não espera) */
function finish(ms, limite){
  if (fin) return; fin = true;
  var espera = limite == null ? Promise.resolve() : Promise.race([arte, new Promise(function(r){ setTimeout(r, Math.max(0, limite - Date.now())); })]);
  espera.then(function(){
    abrirPagina(); intro.style.transitionDuration = ms + 'ms'; intro.classList.add('is-out');
    setTimeout(function(){ if (intro.parentNode) intro.parentNode.removeChild(intro); st = 'done'; }, ms + 100);
  });
}
function open(){
  if (st !== 'idle') return; st = 'running'; env.setAttribute('disabled', '');
  var limite = Date.now() + 4200;
  if (BN.reduce) { finish(250, limite); return; }
  intro.classList.add('abrindo');
  t(function(){ intro.classList.add('carta-sobe'); }, 560);
  t(function(){ finish(500, limite); }, 1500);
}
function skip(){ if (fin) return; st = 'running'; timers.forEach(clearTimeout); timers = []; if (env) env.setAttribute('disabled', ''); finish(250, null); }
BN.Abertura = { open: open, skip: skip };
if (!intro) { abrirPagina(); return; }
env.addEventListener('click', open);
pular.addEventListener('click', skip);
document.addEventListener('keydown', function(e){ if (e.key === 'Escape' && intro.parentNode) skip(); });
BN.Espaco.start();
})();
