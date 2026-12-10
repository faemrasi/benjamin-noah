(function(){'use strict';
var BN = window.BN = window.BN || {};
var RX = 128, RY = 92, CX = 180, CY = 150;
var clamp = function(v, a, b){ return v < a ? a : (v > b ? b : v); };
BN.Orbita = {
  /* progresso 0..1 da rolagem dentro da seção "pinada" (altura - 1 viewport de rolagem útil) */
  progresso: function(scrollY, secaoTop, secaoAlt, vh){ var span = secaoAlt - vh; return span <= 0 ? 0 : clamp((scrollY - secaoTop) / span, 0, 1); },
  dia: function(p){ return 1 + Math.round(clamp(p, 0, 1) * 364); },
  init: function(){
    var sec = document.getElementById('cap2'), terra = document.getElementById('terra'), dia = document.getElementById('dia');
    if (!sec || !terra || !dia) return;
    var marks = [].slice.call(sec.querySelectorAll('.mes'));
    marks.forEach(function(m, k){ var a = (-90 + k * 30) * Math.PI / 180;
      m.style.transform = 'translate(' + (Math.cos(a) * RX).toFixed(1) + 'px,' + (Math.sin(a) * RY).toFixed(1) + 'px)';
      var t = m.querySelector('text'); t.style.transform = 'translate(' + (Math.cos(a) * 17).toFixed(1) + 'px,' + (Math.sin(a) * 17).toFixed(1) + 'px)'; });
    var ultimo = -1, ultDia = 0;
    var pos = function(p){ var a = (-90 + p * 360) * Math.PI / 180;
      terra.style.transform = 'translate(' + (CX + Math.cos(a) * RX).toFixed(2) + 'px,' + (CY + Math.sin(a) * RY).toFixed(2) + 'px)'; };
    if (BN.reduce) { pos(0); marks.forEach(function(m){ m.classList.add('on'); }); return; } /* estático: "365 dias" fica no lugar */
    var tick = false;
    var go = function(){ tick = false;
      var r = sec.getBoundingClientRect(), p = BN.Orbita.progresso(window.pageYOffset, window.pageYOffset + r.top, sec.offsetHeight, window.innerHeight);
      pos(p); var d = BN.Orbita.dia(p);
      if (d !== ultDia) { ultDia = d; dia.textContent = 'DIA ' + d + ' / 365'; }
      var n = Math.floor(p * 12 + 1e-9) + 1; /* marcos acesos */
      if (n !== ultimo) { ultimo = n; marks.forEach(function(m, k){ m.classList.toggle('on', k < n); }); } };
    var req = function(){ if (!tick) { tick = true; requestAnimationFrame(go); } };
    window.addEventListener('scroll', req, { passive: true }); window.addEventListener('resize', req); go();
  }
};
})();
