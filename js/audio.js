(function(){'use strict';
var BN = window.BN = window.BN || {};
/* Som: tudo sintetizado aqui (nenhum arquivo de áudio). Desligado por padrão; só cria AudioContext após um toque. */
var BPM = 96, BEAT = 60 / BPM, BAR = BEAT * 4;
var CHORD = [[57,62,66],[57,61,64],[59,62,66],[59,62,67],[57,62,66],[57,61,64],[59,62,67],[57,61,64]];   /* D A Bm G | D A G A */
var BASS = [38,45,47,43,38,45,43,45];
var MEL = [ /* [tempo, nota MIDI, duração em tempos] — melodia de ninar em Ré maior, 8 compassos */
  [[0,78,1.5],[1.5,76,.5],[2,74,2]], [[0,73,1],[1,76,1],[2,81,2]], [[0,78,1.5],[1.5,74,.5],[2,83,2]], [[0,79,1],[1,78,1],[2,76,2]],
  [[0,74,1],[1,78,1],[2,81,2]], [[0,81,1.5],[1.5,78,.5],[2,76,2]], [[0,79,1],[1,83,1],[2,81,1],[3,79,1]], [[0,76,1],[1,73,1],[2,74,2]] ];
var ARP = [0,2,1,2,0,2,1,2];
var hz = function(m){ return 440 * Math.pow(2, (m - 69) / 12); };

function ruido(ctx, seg){ /* ruído determinístico (LCG) */
  var n = Math.floor(ctx.sampleRate * seg), b = ctx.createBuffer(1, n, ctx.sampleRate), d = b.getChannelData(0), s = 12345;
  for (var i = 0; i < n; i++) { s = (s * 1664525 + 1013904223) >>> 0; d[i] = s / 2147483648 - 1; }
  return b;
}
function reverb(ctx){
  var seg = 2.4, n = Math.floor(ctx.sampleRate * seg), b = ctx.createBuffer(2, n, ctx.sampleRate), s = 987654321;
  for (var c = 0; c < 2; c++) { var d = b.getChannelData(c); for (var i = 0; i < n; i++) { s = (s * 1664525 + 1013904223) >>> 0; d[i] = (s / 2147483648 - 1) * Math.pow(1 - i / n, 2.6); } }
  var cv = ctx.createConvolver(); cv.buffer = b; return cv;
}
function montar(ctx){
  var bus = ctx.createGain(), comp = ctx.createDynamicsCompressor(), master = ctx.createGain(), sh = ctx.createWaveShaper(), wet = ctx.createGain(), cv = reverb(ctx);
  comp.threshold.value = -20; comp.knee.value = 18; comp.ratio.value = 3; comp.attack.value = .01; comp.release.value = .25;
  var c = new Float32Array(2049); for (var i = 0; i < c.length; i++) { var x = i / 1024 - 1; c[i] = .9 * Math.tanh(1.3 * x) / Math.tanh(1.3); }
  sh.curve = c; /* limitador suave final: nunca passa de ±0,9 */
  wet.gain.value = .3; bus.connect(comp); bus.connect(wet); wet.connect(cv); cv.connect(comp); comp.connect(master); master.connect(sh); sh.connect(ctx.destination);
  master.gain.value = .0001;
  return { bus: bus, master: master, ruido: ruido(ctx, 1) };
}
function osc(ctx, tipo, f, t, dur){ var o = ctx.createOscillator(); o.type = tipo; o.frequency.value = f; o.start(t); o.stop(t + dur); return o; }
function env(ctx, dest, t, a, pico, dec, fim){ var g = ctx.createGain(); g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(pico, t + a);
  g.gain.exponentialRampToValueAtTime(.0001, t + fim); g.connect(dest); return g; }
function celesta(ctx, bus, m, t, v){ var g = env(ctx, bus, t, .006, v, 0, 1.4), f = hz(m);
  [[1,1],[2.76,.26],[5.4,.09]].forEach(function(p){ var o = osc(ctx, 'sine', f * p[0], t, 1.5), q = ctx.createGain(); q.gain.value = p[1]; o.connect(q); q.connect(g); }); }
function pad(ctx, bus, acorde, t){
  var lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 1500; lp.connect(bus);
  var g = ctx.createGain(); g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(.1, t + .7); g.gain.setValueAtTime(.1, t + BAR - .2); g.gain.linearRampToValueAtTime(.0001, t + BAR + .9); g.connect(lp);
  acorde.forEach(function(m){ [-7, 7].forEach(function(dt){ var o = osc(ctx, 'triangle', hz(m), t, BAR + 1); o.detune.value = dt; o.connect(g); }); }); }
function baixo(ctx, bus, m, t){ var g = env(ctx, bus, t, .03, .2, 0, BEAT * 1.9); osc(ctx, 'sine', hz(m), t, BEAT * 2).connect(g); }
function melodia(ctx, bus, m, t, d){
  var lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 3200; lp.connect(bus);
  var g = ctx.createGain(); g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(.085, t + .04); g.gain.setValueAtTime(.075, t + d * BEAT - .08); g.gain.linearRampToValueAtTime(.0001, t + d * BEAT + .22); g.connect(lp);
  var a = osc(ctx, 'sine', hz(m), t, d * BEAT + .3), b = osc(ctx, 'triangle', hz(m), t, d * BEAT + .3), bg = ctx.createGain(); bg.gain.value = .35;
  var lfo = osc(ctx, 'sine', 5.2, t, d * BEAT + .3), lg = ctx.createGain(); lg.gain.value = 5; lfo.connect(lg); lg.connect(a.detune); lg.connect(b.detune);
  a.connect(g); b.connect(bg); bg.connect(g); }
/* agenda um compasso inteiro a partir de t (mesmo código no tempo real e na renderização offline) */
function compasso(ctx, bus, i, t){
  var k = i % 8; pad(ctx, bus, CHORD[k], t); baixo(ctx, bus, BASS[k], t); baixo(ctx, bus, BASS[k], t + BEAT * 2);
  for (var j = 0; j < 8; j++) celesta(ctx, bus, CHORD[k][ARP[j]] + 24, t + j * BEAT / 2, j % 2 ? .045 : .07);
  if (i >= 2) MEL[k].forEach(function(n){ melodia(ctx, bus, n[1], t + n[0] * BEAT, n[2]); });
}
/* efeitos curtos */
var SFX = {
  tap: function(c, b, t, r){ var o = osc(c, 'sine', 1300, t, .09); o.frequency.exponentialRampToValueAtTime(650, t + .07); o.connect(env(c, b, t, .004, .14, 0, .09)); },
  bip: function(c, b, t){ osc(c, 'sine', 880, t, .12).connect(env(c, b, t, .005, .13, 0, .11)); },
  boot: function(c, b, t){ [[660,0],[990,.11],[1320,.22]].forEach(function(p){ osc(c, 'sine', p[0], t + p[1], .14).connect(env(c, b, t + p[1], .005, .11, 0, .13)); }); },
  trinco: function(c, b, t, r){ var n = c.createBufferSource(), bp = c.createBiquadFilter(); n.buffer = r; bp.type = 'bandpass'; bp.frequency.value = 1800; bp.Q.value = 4;
    n.connect(bp); bp.connect(env(c, b, t, .002, .35, 0, .08)); n.start(t); n.stop(t + .1);
    var o = osc(c, 'sine', 150, t, .22); o.frequency.exponentialRampToValueAtTime(60, t + .18); o.connect(env(c, b, t, .004, .4, 0, .2)); },
  iris: function(c, b, t){ var lp = c.createBiquadFilter(), o = osc(c, 'sawtooth', 220, t, 1), o2 = osc(c, 'sine', 440, t, 1); lp.type = 'lowpass'; lp.frequency.setValueAtTime(300, t); lp.frequency.exponentialRampToValueAtTime(3200, t + .85);
    o.frequency.exponentialRampToValueAtTime(440, t + .9); o2.frequency.exponentialRampToValueAtTime(880, t + .9); var g = env(c, b, t, .25, .09, 0, .95); lp.connect(g); o.connect(lp); o2.connect(lp); },
  whoosh: function(c, b, t, r){ var n = c.createBufferSource(), bp = c.createBiquadFilter(); n.buffer = r; bp.type = 'bandpass'; bp.Q.value = 1.2; bp.frequency.setValueAtTime(400, t); bp.frequency.exponentialRampToValueAtTime(2600, t + .6);
    n.connect(bp); bp.connect(env(c, b, t, .22, .2, 0, .75)); n.start(t); n.stop(t + .8); }
};

var S = { ctx: 0, g: 0, ativo: false, pausado: false, bloqueado: false, timer: 0, prox: 0, i: 0 };
function pref(){ return BN.store.get('bn.som', 'off') === 'on'; }
function ui(){
  var on = BN.Som.estado() === 'tocando';
  [].forEach.call(document.querySelectorAll('[data-som]'), function(b){
    b.setAttribute('aria-pressed', on ? 'true' : 'false');
    b.setAttribute('aria-label', on ? 'Desligar som' : (S.bloqueado ? 'Ativar som' : 'Ligar som'));
    var l = b.querySelector('.mlbl'); if (l) l.textContent = on ? 'Som ligado' : (S.bloqueado ? 'Toque para ativar' : 'Som desligado');
  });
}
function laco(){
  if (!S.ctx || S.ctx.state !== 'running') return;
  while (S.prox < S.ctx.currentTime + .9) { compasso(S.ctx, S.g.bus, S.i, S.prox); S.prox += BAR; S.i++; }
}
function iniciar(){
  S.ativo = true; S.bloqueado = false; S.prox = S.ctx.currentTime + .08; S.i = 0;
  S.g.master.gain.cancelScheduledValues(S.ctx.currentTime); S.g.master.gain.setValueAtTime(.0001, S.ctx.currentTime); S.g.master.gain.linearRampToValueAtTime(.6, S.ctx.currentTime + 1.2);
  laco(); S.timer = setInterval(laco, 150); BN.store.set('bn.som', 'on'); ui();
}
function parar(){
  clearInterval(S.timer); S.timer = 0; S.ativo = false; S.pausado = false; S.bloqueado = false;
  var c = S.ctx; S.ctx = 0;
  if (c) { try { S.g.master.gain.cancelScheduledValues(c.currentTime); S.g.master.gain.setTargetAtTime(.0001, c.currentTime, .08); } catch (e) {}
    setTimeout(function(){ try { c.close(); } catch (e) {} }, 450); }
  S.g = 0;
}
function tentar(){ /* resume com tempo-limite: alguns navegadores nunca resolvem a promessa */
  var c = S.ctx; if (!c) return Promise.resolve();
  var r = Promise.resolve(c.resume ? c.resume() : 0).catch(function(){});
  return Promise.race([r, new Promise(function(ok){ setTimeout(ok, 700); })]);
}
BN.Som = {
  estado: function(){ return S.ativo && !S.pausado ? 'tocando' : (S.bloqueado ? 'bloqueado' : 'desligado'); },
  ligar: function(){
    if (S.ctx) return tentar().then(function(){ if (S.ctx && S.ctx.state === 'running' && !S.ativo) iniciar(); else if (!S.ativo) { S.bloqueado = true; ui(); } return BN.Som.estado(); });
    var AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) { S.bloqueado = false; ui(); return Promise.resolve('desligado'); }
    try { S.ctx = new AC(); S.g = montar(S.ctx); } catch (e) { S.ctx = 0; return Promise.resolve('desligado'); }
    return tentar().then(function(){
      if (!S.ctx) return 'desligado';
      if (S.ctx.state === 'running') iniciar(); else { S.bloqueado = true; ui(); }
      return BN.Som.estado(); });
  },
  desligar: function(){ parar(); BN.store.set('bn.som', 'off'); ui(); },
  sfx: function(nome){
    if (BN.Som.estado() !== 'tocando' || !S.ctx || !SFX[nome]) return;
    try { SFX[nome](S.ctx, S.g.bus, S.ctx.currentTime + .01, S.g.ruido); } catch (e) {}
  },
  /* renderização offline (teste e trilha de demonstração): devolve WAV 16 bits estéreo em base64 */
  offline: function(sr, compassos){
    sr = sr || 44100; compassos = compassos || 14;
    var dur = compassos * BAR + 2.5, ctx = new OfflineAudioContext(2, Math.ceil(sr * dur), sr), g = montar(ctx);
    g.master.gain.setValueAtTime(.0001, 0); g.master.gain.linearRampToValueAtTime(.6, 1.2);
    for (var i = 0; i < compassos; i++) compasso(ctx, g.bus, i, .05 + i * BAR);
    return ctx.startRendering().then(function(buf){
      var n = buf.length, L = buf.getChannelData(0), R = buf.getChannelData(1), out = new Uint8Array(44 + n * 4), v = new DataView(out.buffer);
      var w = function(o, s){ for (var k = 0; k < s.length; k++) out[o + k] = s.charCodeAt(k); };
      w(0, 'RIFF'); v.setUint32(4, 36 + n * 4, true); w(8, 'WAVEfmt '); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 2, true);
      v.setUint32(24, sr, true); v.setUint32(28, sr * 4, true); v.setUint16(32, 4, true); v.setUint16(34, 16, true); w(36, 'data'); v.setUint32(40, n * 4, true);
      for (var i = 0; i < n; i++) { var a = L[i], b = R[i]; if (!isFinite(a) || !isFinite(b)) throw new Error('amostra inválida (NaN/Infinity)');
        v.setInt16(44 + i * 4, Math.max(-32768, Math.min(32767, Math.round(a * 32768))), true); v.setInt16(46 + i * 4, Math.max(-32768, Math.min(32767, Math.round(b * 32768))), true); }
      var bin = '', ch = 0x8000; for (var p = 0; p < out.length; p += ch) bin += String.fromCharCode.apply(null, out.subarray(p, p + ch));
      return btoa(bin);
    });
  }
};
function alternar(){ if (BN.Som.estado() === 'tocando') BN.Som.desligar(); else BN.Som.ligar(); }
[].forEach.call(document.querySelectorAll('[data-som]'), function(b){ b.addEventListener('click', alternar); });
/* preferência "ligado" salva: só começa no primeiro toque do visitante (política de autoplay dos navegadores) */
var primeiro = function(e){
  if (e.target && e.target.closest && e.target.closest('[data-som]')) return;
  if (S.bloqueado && S.ctx) { tentar().then(function(){ if (S.ctx && S.ctx.state === 'running' && !S.ativo) iniciar(); }); return; }
  if (pref() && !S.ctx) BN.Som.ligar();
};
document.addEventListener('pointerdown', primeiro, true); document.addEventListener('keydown', primeiro, true);
document.addEventListener('visibilitychange', function(){
  if (document.hidden) { if (S.ativo && !S.pausado && S.ctx) { S.pausado = true; try { S.ctx.suspend(); } catch (e) {} ui(); } }
  else if (S.pausado && S.ctx) { S.pausado = false; tentar().then(function(){ ui(); }); }
});
ui();
})();
