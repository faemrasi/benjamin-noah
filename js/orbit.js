(function(){'use strict';
var BN = window.BN = window.BN || {};
/* Primeira volta ao Sol: a Terra completa uma órbita sozinha (≈10 s), os meses acendem junto e os dias contam até 365. */
var clamp = function(v){ return v < 0 ? 0 : (v > 1 ? 1 : v); };
var DUR = window.__orbMs || 10000;
var est = 'pronto', p = 0, gasto = 0, ultimo = 0, raf = 0;
var path, rastro, rastroG, terra, sombra, sol, dia, meses, marcos, frase, caixa, cont, celebra, L = 0;
function ease(t){ return .5 - .5 * Math.cos(Math.PI * t); }   /* começa e termina devagar */
function render(q){
  p = q; var pt = path.getPointAtLength(q * L);
  terra.style.transform = 'translate(' + pt.x.toFixed(2) + 'px,' + pt.y.toFixed(2) + 'px)';
  var off = (L * (1 - q)).toFixed(2); rastro.style.strokeDashoffset = off; rastroG.style.strokeDashoffset = off;
  sombra.setAttribute('transform', 'rotate(' + (Math.atan2(110 - pt.y, 180 - pt.x) * 57.2958).toFixed(1) + ')');   /* o lado iluminado da Terra olha para o Sol */
  var d = BN.Orbita.dia(q), m = BN.Orbita.meses(q);
  if (dia.textContent !== String(d)) dia.textContent = d;
  var tm = m >= 12 ? '12 meses' : 'mês ' + (m + 1); if (meses.textContent !== tm) meses.textContent = tm;
  for (var k = 0; k < marcos.length; k++) marcos[k].classList.toggle('on', k < m);
}
function celebra1(){
  if (BN.reduce || !celebra || !celebra.animate) return;
  var cx0 = cont.offsetLeft + cont.offsetWidth / 2, cy0 = cont.offsetTop + cont.offsetHeight * .38, n = BN.perf.baixo ? 8 : 16, i;
  var onda = document.createElement('i'); onda.className = 'onda'; onda.style.left = cx0 + 'px'; onda.style.top = cy0 + 'px'; celebra.appendChild(onda);
  onda.animate([{ transform: 'scale(.3)', opacity: .9 }, { transform: 'scale(4.4)', opacity: 0 }], { duration: 1300, easing: 'cubic-bezier(.2,.7,.3,1)', fill: 'forwards' }).onfinish = function(){ onda.remove(); };
  for (i = 0; i < n; i++){
    var f = document.createElement('i'), a = i / n * 6.2832 + Math.random() * .4, d = 70 + Math.random() * 90, s = 10 + Math.random() * 12;
    f.className = 'fx' + (i % 4 === 3 ? ' lua' : ''); f.style.setProperty('--s', s.toFixed(0) + 'px'); f.style.left = cx0 + 'px'; f.style.top = cy0 + 'px'; celebra.appendChild(f);
    (function(f, dx, dy, rot){ f.animate([{ transform: 'translate3d(0,0,0) scale(.2) rotate(0deg)', opacity: 0 }, { transform: 'translate3d(' + dx * .55 + 'px,' + dy * .55 + 'px,0) scale(1.1) rotate(' + rot * .5 + 'deg)', opacity: 1, offset: .35 },
      { transform: 'translate3d(' + dx + 'px,' + dy + 'px,0) scale(.3) rotate(' + rot + 'deg)', opacity: 0 }], { duration: 1100 + Math.random() * 600, delay: Math.random() * 120, easing: 'cubic-bezier(.2,.7,.3,1)', fill: 'forwards' }).onfinish = function(){ f.remove(); };
    })(f, Math.cos(a) * d, Math.sin(a) * d, (Math.random() - .5) * 200);
  }
}
function fim(){
  est = 'fim'; render(1); caixa.classList.add('completo'); frase.classList.add('on');
  if (!BN.reduce){ cont.classList.add('pop'); celebra1(); }
  document.dispatchEvent(new CustomEvent('bn:volta-completa'));
}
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
    path = document.getElementById('trilha'); rastro = document.getElementById('rastro'); rastroG = document.getElementById('rastro-g'); terra = document.getElementById('terra'); sombra = document.getElementById('sombraT');
    caixa = document.getElementById('orbita'); cont = document.getElementById('contador'); celebra = document.getElementById('celebra');
    dia = document.getElementById('dia'); meses = document.getElementById('meses'); frase = document.getElementById('frase');
    if (!path || !path.getTotalLength) return;
    L = path.getTotalLength(); marcos = [].slice.call(document.querySelectorAll('#orbita .mes'));
    var c = { x: 180, y: 128 };
    marcos.forEach(function(g, k){ /* marco do fim de cada mês exatamente no ponto da órbita (comprimento de arco) */
      var pt = path.getPointAtLength((k + 1) / 12 * L * .9999), cs = g.querySelectorAll('circle'), tx = g.querySelector('text');
      var dx = pt.x - c.x, dy = pt.y - c.y, n = Math.sqrt(dx * dx + dy * dy) || 1;
      for (var z = 0; z < cs.length; z++){ cs[z].setAttribute('cx', pt.x.toFixed(1)); cs[z].setAttribute('cy', pt.y.toFixed(1)); }
      tx.setAttribute('x', (pt.x + dx / n * 15).toFixed(1)); tx.setAttribute('y', (pt.y + dy / n * 13).toFixed(1)); });
    rastro.style.strokeDasharray = L.toFixed(2); rastroG.style.strokeDasharray = L.toFixed(2);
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
