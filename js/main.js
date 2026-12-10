(function(){'use strict';
var BN = window.BN, L = BN.links.build(BN.EVENTO);
document.getElementById('wa').href = L.wa; document.getElementById('map').href = L.maps; document.getElementById('cal').href = L.cal;
var av = BN.$('#prazo'); if (av && BN.Prazo.encerrado(new Date())) av.hidden = false;
BN.Contagem.start();
})();
