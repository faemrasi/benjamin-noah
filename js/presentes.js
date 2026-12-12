(function(){'use strict';
/* Sugestões de presentes: renderiza o corpo a partir de BN.PRESENTES (config.js = única fonte) e anima o <details>.
   O cabeçalho (summary) já vem no HTML para não haver salto de layout antes do JS; sem JS a seção fica oculta (opcional). */
var BN = window.BN, D = BN && BN.PRESENTES, NS = 'http://www.w3.org/2000/svg';
var ICONES = {
  camiseta: 'M9 3 3.5 6 5.5 10.5 8 9.3V20.5H16V9.3L18.5 10.5 20.5 6 15 3C14.5 4.6 13.4 5.5 12 5.5S9.5 4.6 9 3Z',
  calcado: 'M3 16.5v-6.2h3.3l2.2 2.6c.5.6 1.2.9 2 .9h2.4c3.2 0 6 1 7.1 2.7v1H3zM3 20h18M9.6 9.6l1.5 1.7',
  brinquedo: 'M3.5 13.5h7.5v7.5H3.5zM13 13.5h7.5v7.5H13zM8.2 4.3l7.3 1.1-1.1 7.3-7.3-1.1z',
  livro: 'M12 6.6C10 5.1 7 4.6 3.5 5.1v13c3.5-.5 6.5 0 8.5 1.5 2-1.5 5-2 8.5-1.5v-13c-3.5-.5-6.5 0-8.5 1.5zM12 6.6v13'
};
function el(tag, cls, txt){ var e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; }
function icone(nome){
  var s = document.createElementNS(NS, 'svg'); s.setAttribute('viewBox', '0 0 24 24'); s.setAttribute('aria-hidden', 'true'); s.setAttribute('focusable', 'false');
  if (nome === 'estrela') { s.setAttribute('class', 'pr-ico est'); var u = document.createElementNS(NS, 'use'); u.setAttribute('href', '#e4'); s.appendChild(u); return s; }
  s.setAttribute('class', 'pr-ico'); var p = document.createElementNS(NS, 'path'); p.setAttribute('d', ICONES[nome]); s.appendChild(p); return s;
}
function chips(t){
  var w = el('p', 'pr-tam'), v = el('span', 'pr-vals'); w.appendChild(el('span', 'pr-rot', t.rotulo)); w.appendChild(v);
  t.chips.forEach(function(c, i){
    if (i) { var sep = el('span', 'pr-sep', '|'); sep.setAttribute('aria-hidden', 'true'); v.appendChild(sep); }
    v.appendChild(el('b', 'pr-chip', c));
  });
  return w;
}
function faixa(f){
  var p = el('p', 'pr-faixa'), i = f.texto.indexOf(f.destaque);
  if (i < 0) { p.textContent = f.texto; return p; }
  p.appendChild(document.createTextNode(f.texto.slice(0, i))); p.appendChild(el('b', null, f.destaque)); p.appendChild(document.createTextNode(f.texto.slice(i + f.destaque.length)));
  return p;
}
function categoria(c){
  var s = el('section', 'pr-cat'), h = el('div', 'pr-cab'), m = el('i', 'pr-med'); s.setAttribute('data-cat', c.id);
  m.appendChild(icone(c.icone)); h.appendChild(m); h.appendChild(el('h4', 'pr-nome', c.nome));
  s.appendChild(h);
  if (c.tamanho) s.appendChild(chips(c.tamanho));
  if (c.faixa) s.appendChild(faixa(c.faixa));
  var ul = el('ul', 'pr-itens'); c.itens.forEach(function(t){ ul.appendChild(el('li', null, t)); }); s.appendChild(ul);
  if (c.nota) s.appendChild(el('p', 'pr-nota', c.nota));
  return s;
}
function render(raiz){
  raiz.textContent = '';
  raiz.appendChild(el('h3', 'pr-titulo', D.tituloAberto));
  raiz.appendChild(el('p', 'pr-intro', D.intro));
  var g = el('div', 'pr-cats'); D.categorias.forEach(function(c){ g.appendChild(categoria(c)); }); raiz.appendChild(g);
  raiz.appendChild(el('p', 'pr-fim', D.fim));
}
function init(){
  var d = document.querySelector('details.presentes'); if (!d || !D) return;
  var corpo = d.querySelector('.pr-corpo'), raiz = d.querySelector('.pr-cont'), sum = d.querySelector('summary'), timer = 0;
  render(raiz);
  function parar(){ if (timer) { clearTimeout(timer); timer = 0; } }
  function abrir(){
    parar(); d.open = true;
    if (BN.reduce) { d.classList.add('on'); return; }
    void corpo.offsetHeight; d.classList.add('on');
    timer = setTimeout(function(){ timer = 0; verVisivel(); }, 560);
  }
  function fechar(){
    parar(); d.classList.remove('on');
    if (BN.reduce) { d.open = false; return; }
    timer = setTimeout(function(){ timer = 0; if (!d.classList.contains('on')) d.open = false; }, 560);
  }
  function verVisivel(){ /* depois de aberto: se o fim do cartão ficou fora da tela, traz o cabeçalho para o topo */
    if (d.getBoundingClientRect().bottom > window.innerHeight) d.scrollIntoView({ behavior: BN.reduce ? 'auto' : 'smooth', block: 'start' });
  }
  sum.addEventListener('click', function(e){ e.preventDefault(); (d.classList.contains('on') ? fechar : abrir)(); });
  d.addEventListener('toggle', function(){ /* abertura/fechamento por outros meios (ex.: d.open = true) */
    if (d.open && !d.classList.contains('on') && !timer) d.classList.add('on'); else if (!d.open) d.classList.remove('on');
  });
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
