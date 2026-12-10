(function(){'use strict';
var BN = window.BN = window.BN || {};
var OFF = 4 * 3600000, DIA = 864e5;
BN.Contagem = {
  /* Boa Vista = UTC-4 fixo. 'hoje' = dia local da festa; 'passou' = depois dele. Nunca negativo. */
  calc: function(now, alvo){
    var loc = alvo.getTime() - OFF, ini = Math.floor(loc / DIA) * DIA + OFF, fim = ini + DIA, n = now.getTime();
    var sec = Math.floor(Math.max(0, alvo.getTime() - n) / 1000);
    return { d: Math.floor(sec / 86400), h: Math.floor(sec % 86400 / 3600), m: Math.floor(sec % 3600 / 60), s: sec % 60,
             estado: n >= fim ? 'passou' : (n >= ini ? 'hoje' : 'antes') };
  },
  render: function(el, alvo){
    var r = BN.Contagem.calc(new Date(), alvo);
    var tile = function(c, v, l){ return '<div class="cd cd-' + c + '"><b>' + v + '</b><span>' + l + '</span></div>'; };
    var zero = !(r.d || r.h || r.m || r.s);
    if (r.estado === 'passou') el.innerHTML = '<p class="cd-msg">A decolagem já passou. Obrigado por embarcar com a gente! 💛</p>';
    else if (r.estado === 'hoje' && zero) el.innerHTML = '<p class="cd-msg">Hoje é o dia! 🚀</p>';
    else el.innerHTML = (r.estado === 'hoje' ? '<p class="cd-msg">Hoje é o dia! 🚀</p>' : '') +
      '<div class="cd-grade">' + tile('d', r.d, r.d === 1 ? 'dia' : 'dias') + tile('h', r.h, 'horas') + tile('m', r.m, 'min') + tile('s', r.s, 'seg') + '</div>';
    return r;
  },
  start: function(){
    var el = BN.$('#count'); if (!el) return;
    var alvo = new Date(BN.EVENTO.inicio), id = 0;
    var parar = function(){ clearInterval(id); id = 0; };
    var go = function(){ parar(); if (BN.Contagem.render(el, alvo).estado === 'passou') return;
      id = setInterval(function(){ if (BN.Contagem.render(el, alvo).estado === 'passou') parar(); }, 1000); };
    go();
    document.addEventListener('visibilitychange', function(){ if (document.hidden) parar(); else go(); });
  }
};
/* Prazo regular de confirmação: encerra à 00:00 do dia seguinte (UTC-4). */
BN.Prazo = { encerrado: function(now){ return now.getTime() >= new Date(BN.EVENTO.prazoRsvp).getTime() + 1000; } };
})();
