(function(){'use strict';
var BN = window.BN = window.BN || {};
var p2 = function(n){ return String(n).padStart(2, '0'); };
var fmt = function(d){ return d.getUTCFullYear() + p2(d.getUTCMonth() + 1) + p2(d.getUTCDate()) + 'T' + p2(d.getUTCHours()) + p2(d.getUTCMinutes()) + p2(d.getUTCSeconds()); };
BN.links = { build: function(e){
  var ini = new Date(e.inicio), fim = new Date(ini.getTime() + e.duracaoMin * 60000);
  var loc = function(d){ return fmt(new Date(d.getTime() - 4 * 3600000)); }; /* datas locais, ctz America/Boa_Vista */
  return {
    wa: 'https://wa.me/' + e.whatsapp + '?text=' + encodeURIComponent(e.mensagemWa),
    maps: e.mapsUrl,
    cal: 'https://calendar.google.com/calendar/render?' + new URLSearchParams({
      action: 'TEMPLATE', text: '1 aninho do ' + e.nome + ' 🚀', dates: loc(ini) + '/' + loc(fim), ctz: 'America/Boa_Vista',
      details: 'Venha comemorar o primeiro aninho do ' + e.nome + '! Confirme sua presença até 12/01/2027.',
      location: e.local + ', ' + e.endereco }).toString()
  };
} };
})();
