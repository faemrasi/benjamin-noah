(function(){'use strict';
var BN = window.BN, L = BN.links.build(BN.EVENTO);
document.getElementById('wa').href = L.wa; document.getElementById('map').href = L.maps; document.getElementById('cal').href = L.cal;
var av = BN.$('#prazo'); if (av && BN.Prazo.encerrado(new Date())) av.hidden = false;
BN.Contagem.start();
/* encerramento: estrelas acendem em sequência e o foguete decola quando o capítulo 7 aparece */
var c7 = document.getElementById('cap7'), fo = document.getElementById('foguete'), es = c7 && c7.querySelector('.estrelas');
var decola = function(){ fo.classList.add('decola'); es.classList.add('acende'); };
if (c7 && fo && es) { if ('IntersectionObserver' in window) { var io = new IntersectionObserver(function(x){ if (x[0].isIntersecting) { decola(); io.disconnect(); } }, { threshold: .45 }); io.observe(c7); } else decola(); }
})();
