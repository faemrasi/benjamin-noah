# Relatório — Agente 02/03: Envelope vivo (Task 2)

## Resumo
`#intro` agora é transparente (só luz ambiental azul/dourada com alfa ≤ .2): nebulosas, estrelas e planetas das camadas compartilhadas (`#fundo`/`canvas#sky`/`#orbes`) aparecem atrás do envelope, sem duplicar partículas. O envelope é estático (sem hover/flutuar/rotacionar); o movimento vem do cenário. Papel premium, dobras com profundidade, constelações, selo BN metálico em relevo com pulso discreto, feedback ao toque e sequência de abertura ≈1,55 s até `data-aberto` (envelope removido em ≈2,15 s).

## Arquivos
- `css/envelope.css` (reescrito, mantendo bloco do `.chip-som` e regras de página escondida)
- `js/envelope.js` (partículas WAAPI, `.tocado`, nova temporização)
- `index.html` — somente o trecho `<div id="intro">…</div>` (envelope: SVGs de dobras/constelações/forro)
- `tests/test_envelope.py`
- `reports/polish/envelope/` (capturas) e este relatório

## Decisões
- Removido o `filter: drop-shadow` do `#envelope` (repintaria a cada quadro do pulso do selo e achata o 3D); sombra de contato/halo azul via `box-shadow` em `.costas`.
- Dobras: SVG (viewBox 140×100, mesma proporção 7:5) com gradientes nas três dobras, costuras escura+realce, sombra da aba sobre a frente, reflexo diagonal suave, duas constelações. Textura de ruído compartilhada via `--ruido` (também no forro das costas, com padrão diagonal dourado sutil).
- Selo: aro cônico dourado + disco biselado (`::before`), halo que respira (`.halo`, opacity/transform), anel pulsante (`::after`, ciclo 4,6 s, ativo só ~35 %). Tudo animado só com transform/opacity. Texto "BN" mantém `inner_text == "BN"`.
- Toque: `pointerdown` adiciona `.tocado` no `#intro` (selo escala .9, halo acende); `:active` como reforço; removido em pointerup/cancel/leave/blur. Não move o envelope.
- Sequência (ms desde o toque): 0 selo responde + flash dourado → 120 selo some → 280–880 aba abre → 640 carta emerge → 720 partículas (18; 8 em nível fraco `BN.perf.baixo`) + `BN.Espaco.cadente()` → 1550 `finish` (fade 500 ms para `#volta`, `bn:aberto` dispara a órbita) → 2150 `#intro` removido. Partículas: WAAPI, removidas no `onfinish`, em `limpaFx()` (timer, skip e antes de remover o intro).
- Dica "Toque para abrir…": entrada (opacity/translateY) + respiração leve de opacity; some na abertura. `prefers-reduced-motion`: regra global de base.css zera animações; opacidade base permanece 1; sem partículas.
- Pular/Esc preservados; sem mudanças em space.js/space.css, seções, nome ou presentes.

## Testes (`python3 -m pytest tests/test_envelope.py -q` → 18 passed)
Novos/adaptados (escritos antes; o de fundo transparente falhou no estado antigo): fundo transparente + estrelas visíveis fora do envelope + planeta parcialmente visível (z 50 vs 2); envelope estático em dois instantes após 15 s e com hover (rects de envelope/selo/carta/aba/dica idênticos, `transform:none`, sem animações); selo metálico + pulso + `.tocado`; todas as animações do `#intro` só transform/opacity; etapas da sequência (`abrindo`, `carta-sobe`) e partículas ≥8 e removidas ao fim; menos partículas em nível fraco e limpeza ao pular durante a abertura; abertura medida dentro da página (1,2–2,3 s até `bn:aberto`, ≤2,5 s até remover o intro); reduce-motion sem animações/partículas. Os demais testes originais seguem verdes.

## Verificação visual (reports/polish/envelope/)
`envelope-{390x844,360x800,320x568,430x932,768x1024,1440x900}-15s.png` (após 15 s: estrelas, nebulosa, planeta azul/violeta/dourado e, às vezes, foguete aparecem atrás). Sequência de abertura em câmera lenta (8×) `seq-NN-<ms>.png` e `sequencia-contato.png`; `seq-0*`/toque pressionado também.

## Problemas / limitações
- Partículas são sutis (ouro sobre céu escuro); com 18 em ~1 s ficam discretas em capturas estáticas.
- Só Chromium testado (WebKit/Firefox indisponíveis). Fontes do Google stubadas: tipografia dos capturas usa fallback.
- Não rodei a suíte completa (test_visual/test_a11y/test_perf podem ter expectativas antigas do envelope; não encontrei dependência de fundo opaco ou `.pt` via grep).
- O foguete visível nas capturas vem do space.js atual (Task 1 o reescreve).
