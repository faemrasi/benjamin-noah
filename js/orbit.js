(function(){'use strict';
var BN = window.BN = window.BN || {};
/* Primeira volta ao Sol: a Terra completa uma órbita sozinha (≈10 s), os meses acendem junto e os dias contam até 365. */
var clamp = function(v){ return v < 0 ? 0 : (v > 1 ? 1 : v); };
var DUR = window.__orbMs || 10000;
var est = 'pronto', p = 0, gasto = 0, ultimo = 0, raf = 0;
var path, rastro, terra, dia, meses, marcos, frase, L = 0;
function ease(t){ return .5 - .5 * Math.cos(Math.PI * t); }   /* começa e termina devagar */
function render(q){
  p = q; var pt = path.getPointAtLength(q * L);
  terra.style.transform = 'translate(' + pt.x.toFixed(2) + 'px,' + pt.y.toFixed(2) + 'px)';
  rastro.style.strokeDashoffset = (L * (1 - q)).toFixed(2);
  var d = BN.Orbita.dia(q), m = BN.Orbita.meses(q);
  if (dia.textContent !== String(d)) dia.textContent = d;
  var tm = m >= 12 ? '12 meses' : 'mês ' + (m + 1); if (meses.textContent !== tm) meses.textContent = tm;
  for (var k = 0; k < marcos.length; k++) marcos[k].classList.toggle('on', k < m);
}
function fim(){ est = 'fim'; render(1); frase.classList.add('on'); }
function quadro(ts){
  if (est !== 'girando') return;
  if (ultimo) gasto += Math.min(64, ts - ultimo);   /* nunca dá saltos (aba lenta, pausa) */
  ultimo = ts; var tt = Math.min(1, gasto / DUR);
  render(ease(tt)); if (tt >= 1) { fim(); return; }
  raf = requestAnimationFrame(quadro);
}
BN.Orbita = {
  DUR: DUR,
  dia: function(q){ return 1 + Math.round(clamp(q) * 364); },
  meses: function(q){ return Math.min(12, Math.floor(clamp(q) * 12 + 1e-9)); },
  progresso: function(){ return p; },
  estado: function(){ return est; },
  iniciar: function(){ if (est !== 'pronto') return; est = 'girando'; ultimo = 0; raf = requestAnimationFrame(quadro); },
  init: function(){
    path = document.getElementById('trilha'); rastro = document.getElementById('rastro'); terra = document.getElementById('terra');
    dia = document.getElementById('dia'); meses = document.getElementById('meses'); frase = document.getElementById('frase');
    if (!path || !path.getTotalLength) return;
    L = path.getTotalLength(); marcos = [].slice.call(document.querySelectorAll('#orbita .mes'));
    var c = { x: 180, y: 128 };
    marcos.forEach(function(g, k){ /* marco do fim de cada mês exatamente no ponto da órbita (comprimento de arco) */
      var pt = path.getPointAtLength((k + 1) / 12 * L * .9999), ci = g.querySelector('circle'), tx = g.querySelector('text');
      var dx = pt.x - c.x, dy = pt.y - c.y, n = Math.sqrt(dx * dx + dy * dy) || 1;
      ci.setAttribute('cx', pt.x.toFixed(1)); ci.setAttribute('cy', pt.y.toFixed(1));
      tx.setAttribute('x', (pt.x + dx / n * 15).toFixed(1)); tx.setAttribute('y', (pt.y + dy / n * 13).toFixed(1)); });
    rastro.style.strokeDasharray = L.toFixed(2);
    if (BN.reduce) { fim(); return; }
    render(0);
    var go = function(){ setTimeout(BN.Orbita.iniciar, 350); };
    if (document.body.hasAttribute('data-aberto')) go(); else document.addEventListener('bn:aberto', go);
    document.addEventListener('visibilitychange', function(){
      if (document.hidden && est === 'girando') { est = 'pausado'; cancelAnimationFrame(raf); }
      else if (!document.hidden && est === 'pausado') { est = 'girando'; ultimo = 0; raf = requestAnimationFrame(quadro); }
    });
  }
};
BN.Orbita.init();
})();
