(function(){
  var oSetT=window.setTimeout, oClrT=window.clearTimeout, oSetI=window.setInterval, oClrI=window.clearInterval, oRaf=window.requestAnimationFrame, oCaf=window.cancelAnimationFrame;
  var S=window.__I={timers:{},intervals:{},raf:{},rafPeak:0,tmCreated:0,rafCreated:0,listeners:new Map(),lAdded:0,lRemoved:0,tmPeak:0, hiddenRaf:0, hiddenTm:0};
  var ids=new WeakMap(), nid=1; function idOf(o){ if(o===window) return 'W'; if(o===document) return 'D'; try{ if(typeof o==='object'||typeof o==='function'){ if(!ids.has(o)) ids.set(o,nid++); return ids.get(o);} }catch(e){} return String(o); }
  function tag(o){ try{ if(o===window) return 'window'; if(o===document) return 'document'; if(o&&o.nodeType===1) return o.tagName.toLowerCase()+(o.id?'#'+o.id:'')+(o.className&&typeof o.className==='string'?'.'+o.className.split(' ')[0]:''); return (o&&o.constructor&&o.constructor.name)||'?'; }catch(e){return '?';} }
  window.setTimeout=function(fn,ms){ var a=[].slice.call(arguments,2); var id; S.tmCreated++; if(document.hidden) S.hiddenTm++;
    var wrapped=typeof fn==='function'?function(){ delete S.timers[id]; return fn.apply(this,a); }:fn; id=oSetT.call(window,wrapped,ms); S.timers[id]={ms:ms,t:performance.now(),src:(typeof fn==='function'?String(fn).slice(0,60):'str')}; var n=Object.keys(S.timers).length; if(n>S.tmPeak)S.tmPeak=n; return id; };
  window.clearTimeout=function(id){ delete S.timers[id]; return oClrT.call(window,id); };
  window.setInterval=function(fn,ms){ var id=oSetI.apply(window,arguments); S.intervals[id]={ms:ms,src:String(fn).slice(0,60)}; return id; };
  window.clearInterval=function(id){ delete S.intervals[id]; return oClrI.call(window,id); };
  window.requestAnimationFrame=function(cb){ var id; S.rafCreated++; if(document.hidden) S.hiddenRaf++; id=oRaf.call(window,function(t){ delete S.raf[id]; return cb(t); }); S.raf[id]={src:String(cb).slice(0,50)}; var n=Object.keys(S.raf).length; if(n>S.rafPeak)S.rafPeak=n; return id; };
  window.cancelAnimationFrame=function(id){ delete S.raf[id]; return oCaf.call(window,id); };
  var oAdd=EventTarget.prototype.addEventListener, oRem=EventTarget.prototype.removeEventListener;
  EventTarget.prototype.addEventListener=function(type,fn,opt){ try{ var cap=(opt===true)||!!(opt&&opt.capture); var k=idOf(this)+'|'+type+'|'+idOf(fn)+'|'+cap; if(!S.listeners.has(k)){ S.listeners.set(k,{type:type,tgt:tag(this)}); S.lAdded++; if(opt&&opt.once){} } }catch(e){} return oAdd.apply(this,arguments); };
  EventTarget.prototype.removeEventListener=function(type,fn,opt){ try{ var cap=(opt===true)||!!(opt&&opt.capture); var k=idOf(this)+'|'+type+'|'+idOf(fn)+'|'+cap; if(S.listeners.delete(k)) S.lRemoved++; }catch(e){} return oRem.apply(this,arguments); };
  window.__snap=function(){ var byT={}; S.listeners.forEach(function(v){ var key=v.tgt+':'+v.type; byT[key]=(byT[key]||0)+1; });
    return { dom:document.getElementsByTagName('*').length, voo:(document.getElementById('voo')||{children:[]}).children.length, foguetes:document.querySelectorAll('.foguete').length, cad:document.querySelectorAll('.cad').length, lum:document.querySelectorAll('.lum,.fx').length,
      listeners:S.listeners.size, lAdded:S.lAdded, lRemoved:S.lRemoved, listenersBy:byT, timers:Object.keys(S.timers).length, intervals:Object.keys(S.intervals).length, raf:Object.keys(S.raf).length, rafPeak:S.rafPeak, tmPeak:S.tmPeak, tmCreated:S.tmCreated, rafCreated:S.rafCreated,
      anims:document.getAnimations().length, animsRun:document.getAnimations().filter(function(a){return a.playState==='running'}).length, hidden:document.hidden, hiddenRaf:S.hiddenRaf, hiddenTm:S.hiddenTm,
      pendingRafSrc:Object.keys(S.raf).map(function(k){return S.raf[k].src.replace(/\s+/g,' ')}), pendingTm:Object.keys(S.timers).map(function(k){return Math.round(S.timers[k].ms)+':'+S.timers[k].src.replace(/\s+/g,' ')}).slice(0,12), ivs:Object.keys(S.intervals).map(function(k){return S.intervals[k].ms+':'+S.intervals[k].src}) }; };
})();
