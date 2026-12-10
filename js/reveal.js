(function(){'use strict';
var BN = window.BN = window.BN || {};
BN.Revelar = { init: function(){
  var els = [].slice.call(document.querySelectorAll('.rv,.bloom')), show = function(e){ e.classList.add('rv--in'); };
  if (!('IntersectionObserver' in window)) { els.forEach(show); return; }
  var io = new IntersectionObserver(function(es){ es.forEach(function(e){ if (e.isIntersecting) { show(e.target); io.unobserve(e.target); } }); },
    { threshold: .12, rootMargin: '0px 0px -6% 0px' });
  els.forEach(function(e){ io.observe(e); });
} };
})();
