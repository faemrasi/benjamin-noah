(function(){'use strict';
var BN = window.BN = window.BN || {};
BN.$ = function(s){ return document.querySelector(s); };
BN.reduce = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
BN.perf = { baixo: (navigator.hardwareConcurrency || 8) <= 4 || (navigator.deviceMemory || 8) <= 2 };
/* localStorage nunca pode quebrar o convite (modo privado, bloqueio, cota) */
BN.store = {
  get: function(k, padrao){ try { var v = window.localStorage.getItem(k); return v === null ? padrao : v; } catch (e) { return padrao; } },
  set: function(k, v){ try { window.localStorage.setItem(k, v); return true; } catch (e) { return false; } }
};
})();
