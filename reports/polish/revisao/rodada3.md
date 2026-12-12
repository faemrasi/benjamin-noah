# Revisão independente — Rodada 3: responsividade, acessibilidade e compatibilidade

Projeto: convite "Benjamin Noah" · branch `feat/benjamin-final-polish` (HEAD 487bc6f + árvore de trabalho com correções das rodadas 1–2, não commitadas). Revisor somente leitura: nenhum arquivo de código foi alterado, nada foi commitado, a suíte `pytest` NÃO foi rodada (a execução em andamento não foi tocada; servidor próprio `python3 -m http.server 8765` em `/home/claude`, encerrado ao final). Observação: `git status` mostra `reports/v3-refinada/*.jpg` modificados; não foi esta revisão (vem da execução de testes em andamento).

## Objetivo
Verificar com execução real (Playwright 1.63 + Chromium 158 headless, fontes do Google com stub vazio) responsividade (9 viewports), emulação mobile e áreas seguras, contraste WCAG, teclado, semântica/leitor de tela, áreas de toque, `prefers-reduced-motion`, degradação (sem WAAPI / sem canvas / sem JS / script que falha) e aba oculta.

## Ambientes efetivamente testados (e não testados)
- **Testado**: Chromium 158.0.8127.107 (Linux, headless), Playwright 1.63.0, `hardwareConcurrency` forçado a 8 (nível gráfico cheio), fontes Fredoka/Nunito/Orbitron **substituídas por fallback** (stub), rede externa bloqueada.
- **Emulado sobre Chromium (NÃO é Safari/Android WebView real)**: Pixel 7 (UA Android + `isMobile`/`hasTouch`, 412×915 dpr 2,6), iPhone (UA iOS Safari 17.4 + `isMobile`/`hasTouch`, 390×844 dpr 3), iPhone SE (320×568); áreas seguras via CDP `Emulation.setSafeAreaInsetsOverride`; `forced_colors=active`; `reduced_motion=reduce`; aba oculta simulada sobrescrevendo `document.hidden` + evento `visibilitychange` (a aba nunca ficou realmente oculta).
- **NÃO instalados / NÃO testados**: WebKit (`/opt/pw-browsers/webkit-2359/pw_run.sh` inexistente) e Firefox (`/opt/pw-browsers/firefox-1543/firefox/firefox` inexistente); `launch()` falhou nos dois. Portanto **não há prova de compatibilidade com iOS/Safari, Firefox, WhatsApp in-app (WKWebView/Android WebView) nem leitores de tela reais** (VoiceOver/TalkBack/NVDA). A "árvore de acessibilidade" foi lida via `aria_snapshot()` e CDP `Accessibility.getFullAXTree` (Chromium), não via tecnologia assistiva real.
- Limitação adicional: com as fontes em fallback, larguras de texto/quebras de linha reais (Fredoka/Nunito/Orbitron) podem diferir levemente; o nome usa `textLength`, então sua largura é estável.

## Arquivos analisados
`index.html`, `css/{tokens,base,space,envelope,scenes,presentes}.css`, `js/{util,config,links,countdown,presentes,space,orbit,audio,envelope,main}.js`, `docs/superpowers/plans/2026-12-11-final-polish-plan.md`, `reports/polish/revisao/rodada2.md`.

## Verificações executadas e resultados

### 1. Responsividade (320×568, 360×800, 384×832, 390×844, 412×915, 430×932, 768×1024, 1440×900, 1920×1080)
- Envelope e página aberta: `scrollWidth == clientWidth` nos 9 viewports; nenhum elemento (exceto camadas decorativas) fora de `0..innerWidth`; 0 erros de console/pageerror.
- Nome (h1): `.nome-art` ocupa a largura útil (288 px @320 … 696 px @≥768), centralizado, sem corte nem quebra; estrelas `.spk.t1/.t2` dentro do viewport. **R2-05 (nome com 300 px fixos) está corrigido.** Evidências `01`, `02`.
- Accordion de presentes aberto: sem overflow horizontal em nenhum dos 9 viewports; nenhum `li/chip/título` com `scrollWidth > clientWidth`; cartão com largura `viewport-32` (≤600 px) e 520/600 px em telas grandes; altura aberta 2017 px @320, 1678 px @390, 1103 px @1440. Evidência `04`.
- Envelope: `#pular`, `#envelope`, `.toque`, `#som` sem sobreposição entre si em todos os viewports (ex.: 320×568: envelope 154–346, toque 372–398, som 508–556).
- Paisagem (844×390, 932×430, 667×375, 568×320): sem overflow horizontal, envelope + dica + Pular + som cabem sem sobrepor.
- Escala de fonte (raiz 20 e 24 px em 320 e 390): sem overflow, sem corte (medição por script; sem imagem anexa, limite de 15 arquivos).

### 2. Emulação mobile e áreas seguras
- Android/iPhone/SE com toque (`touchscreen.tap`): abre o envelope por toque (dado `data-aberto` em ~1,6 s; `#intro` removido em ~2,2 s), toque no summary abre/fecha o accordion, toque no chip de som liga (`aria-pressed=true`), sem overflow, 0 erros. Evidência `12`. `meta viewport` = `width=device-width, initial-scale=1, viewport-fit=cover` (zoom do usuário permitido).
- Retrato com insets top 47/bottom 34: `#pular` desce para y=47, chip de som sobe para `bottom:34`, `#intro` e `#page` com padding-top 47; no fim da página o texto termina em y=756 e o chip começa em 762 (sem colisão). **OK.**
- Paisagem com insets left/right 47 (844×390): **`#pular` (768–836) e chip de som (784–832) ficam dentro da zona insegura (>797)** — ver R3-04. O conteúdo da página (centralizado, max-width) fica fora da zona insegura. Evidência `06`.

### 3. Contraste (WCAG 2.x; cálculo analítico com cores reais dos tokens + amostragem de pixels com o texto oculto)
Todos os textos principais passam (AA 4.5:1 texto / 3:1 grande e UI):
| item | razão |
|---|---|
| `.toque` #FFE08A, pior caso da animação (opacidade .68) sobre #060D29 | 7,1:1 (pixels reais: 6,5–6,96 em 6 viewports) |
| `.pr-s` subtítulo (rgba(255,245,220,.78)) sobre o topo do cartão | 7,8:1 |
| `.pr-nota` | 9,2:1 |
| chips de tamanho (#1a1204 sobre #FFF1BD→#E5A21F) | 16,4:1 a 8,4:1 (pior degrau) |
| `.pr-rot`, `.pr-faixa`, `.pr-itens li` | 12,1 / 9,2 / 11,9:1 |
| `#pular` (texto-2) sobre fundo escuro; pixels reais | 10,0–10,7:1 |
| botão principal #1a1204 sobre #E5A21F | 8,4:1 |
| `.btn-sec`, `.cd span` (11,5 px), `.sub` | 10,4 / 8,4 / 13,6:1 |
| texto em degradê (`#frase`, `.pr-titulo`, `.cd b`, `#dia`) no pior degrau #E5A21F | 6,4 a 8,7:1 |
| anel de foco #FFE08A sobre fundo / cartão | 14,8 / 9,9:1 |
Exceções: numerais dos meses sobre o planeta gigante (R3-09). `.toque` a .68 sobre um halo azul claro hipotético (#1d3d88) daria 4,46:1; as amostras reais não chegam a isso.

### 4. Teclado
- Envelope: Tab → Pular → envelope → chip de som → (sai para a UI do navegador) → Pular…; sem armadilha. Foco inicial no `body` (nenhum foco automático). Enter/Espaço no envelope abre; Esc em qualquer ponto pula; após abrir, o foco vai para `#page` (`tabindex=-1`), e o primeiro Tab chega a `#wa` → `#map` → `#cal` → summary → fim. Shift+Tab volta ao summary/chip de som. Foco não fica perdido (durante ~1,6 s da animação por Enter o foco está no `body` porque o envelope é `disabled`, depois é recuperado).
- Foco visível em Pular, envelope (offset 10 px), chip de som, `#wa`, `#map`, `#cal`, summary: outline sólido 3 px #FFE08A, offset 3 px, sem recorte (evidência `05`).
- Accordion: Enter e Espaço abrem/fecham (`open` + `.on`, foco permanece no summary); toggle rápido (duas teclas em 60 ms) termina consistente (fechado). Nenhum elemento focável dentro do conteúdo aberto (só texto).

### 5. Semântica e leitor de tela (Chromium AX tree)
- `lang="pt-BR"`, 1 `h1` (nome; nome acessível "Benjamin Noah" via `aria-label`, SVG interno `aria-hidden`), `h2` (festa) → `h3` (presentes) → `h4` (categorias): sem saltos. 1 `main`; regiões nomeadas: "Minha primeira volta ao Sol", "Benjamin Noah", "Prepare-se para uma aventura espacial!"; `#intro` = `dialog` nomeado.
- `details/summary` exposto como DisclosureTriangle com `expanded=false/true` e nome "Sugestões de presentes Algumas dicas para presentear o Benjamin". `#count` = `timer` com rótulo. Camadas decorativas (`#fundo`, `#sky`, `#orbes`, `#voo`, `.foguete`, `.cad`, `.fx-ab`, SVGs de ornamento, `.mini`, `.luz`) todas `aria-hidden`. Nenhum SVG decorativo exposto sem `aria-hidden`/`role`.
- Observações (não são achados): "Minha primeira volta ao Sol" (`#frase`) é `<p>`, não título, e vem antes do h1; `#orbita role=img` e `#um role=img` têm rótulo próprio (os numerais e o contador de dias não são lidos separadamente).

### 6. Áreas de toque
Todos os controles ≥44×44 em todos os viewports (menores: `#som` 48×48, `#pular` 68×48, `.btn-sec` 174×50, summary 356×66,5, `#wa` 358×60, envelope 328×234 @390). `elementFromPoint` no centro de cada controle retorna o próprio controle (nenhuma camada decorativa intercepta).

### 7. `prefers-reduced-motion`
Estado final correto e sem movimento: `getAnimations()` vazio no envelope e na página; abertura direta (`data-aberto` em 48 ms, `#intro` removido em 394 ms); sem partículas, sem foguete (`lancados=0`), sem cadente; canvas estático (`estatico=true`); órbita já em `fim` (dia 365, "12 meses", 12 marcos acesos, `#frase` opacidade 1); nome visível (`animation:none`, opacidade 1); `.pr-corpo/.pr-cont/.pr-seta` com transição `0s`, accordion abre/fecha instantaneamente (1678 px/69 px); `scroll-behavior:auto`. Caminho "Pular" idêntico. Evidência `10`.

### 8. Falha de animações / JS
- **Sem WAAPI** (`delete Element.prototype.animate`): envelope abre, sem partículas, `foguete()` devolve `false`, órbita termina (365), accordion funciona, 0 erros.
- **Sem canvas** (`getContext → null`): abre, órbita termina, `BN.Espaco.running()=false`, `foguete()=false`, 0 erros (céu só com nebulosas/planetas CSS).
- **Sem JS**: `#intro` oculto, página visível e legível (evidência `09`); `#wa/#map/#cal` com `href` estático funcionando; chip de som oculto; contagem vazia; **seção de presentes oculta (`display:none`)**. Aceitável: é conteúdo opcional (sugestão: `<noscript>` com uma linha, R3-11). **Mas `<main aria-hidden="true">` permanece**: ver R3-02.
- **Script que falha ao carregar** (bloqueio de `js/space.js`, `orbit.js`, `presentes.js`, `config.js`): ver R3-01 (space.js) e R3-11 (presentes.js). `orbit.js` e `config.js` ausentes: o convite abre normalmente.

### 9. Aba oculta
Com `visibilitychange` simulado: ao ocultar, `BN.Espaco.running()=false`, foguete em voo removido, órbita `pausado` (progresso congelado em 0,1730 durante 2,5 s), contagem parada, `foguete()`/`cadente()` recusados; ao voltar, tudo retoma (órbita sem salto, contagem volta). Falha ao **carregar** em aba oculta: R3-03.

### 10. Outros
- `forced-colors: active` (Chromium): textos com degradê continuam legíveis (o navegador sobrepõe), mas o ícone do chip de som some (R3-10). Evidência `14`.
- Texto pequeno: ver R3-08.

## Achados

| id | sev | evidência | causa | correção mínima |
|---|---|---|---|---|
| R3-01 | P2 | Bloqueando só `js/space.js`: pageerror "Cannot read properties of undefined (reading 'start')" e, após tocar no envelope, `body[data-aberto]` vira true mas `#intro` permanece com `opacity:1` (classes `abrindo carta-sobe`) cobrindo a página; **Pular e Esc não resolvem** (`after_pular: true, after_esc: true` = intro ainda presente). Imagem `08`. Convite inutilizável nesse cenário. | `js/envelope.js:48` (`abrirPagina`) e `:82` chamam `BN.Espaco.start()` sem proteção; a exceção ocorre dentro do `.then` de `finish()` antes de `intro.classList.add('is-out')` e do `removeChild`; `skip()` não reentra porque `fin` já é true. | `try{BN.Espaco&&BN.Espaco.start()}catch(e){}` em `abrirPagina()` e na l.82 (idem `bn:aberto` já está em try), ou mover o `add('is-out')`/remoção para antes das chamadas opcionais. |
| R3-02 | P2 | Sem JS: `aria_snapshot()` do `body` vazio; `#page` `aria-hidden="true"` com a página visualmente completa (evidência t7/`09`). Leitor de tela não lê nada do convite quando JS está desligado/não executa. | `index.html:76` `<main id="page" aria-hidden="true">`; só `envelope.js` (`abrirPagina`) ou o fallback `safe` (ambos JS) removem o atributo. | Remover `aria-hidden="true"` do HTML (a ocultação durante o envelope já é feita por `visibility:hidden` em `html.js:not(.safe) body:not([data-aberto]) #page`, que também sai da árvore de acessibilidade). |
| R3-03 | P2 | Página carregada com a aba oculta (simulada): depois de ficar visível, o canvas `#sky` continua 300×150 com **0 px pintados** após 2,5 s (visível: 390×844, 5 529 px), `BN.Espaco.running()=false`: envelope sem estrelas e sem foguete/cadente até o toque de abrir. Imagem `07` (esquerda = oculta no load, direita = normal). | `js/space.js:240` `start()` retorna cedo com `document.hidden` sem marcar `started`; `js/space.js:247` o handler de `visibilitychange` só chama `start()` se `started` já é true. | `else if (!estatico) start();` (remover a condição `started`). |
| R3-04 | P2 | Com `viewport-fit=cover` e insets laterais de 47 px (paisagem 844×390): `#pular` ocupa x 768–836 e o chip de som x 784–832, ambos além de 797 (zona sob a notch/cantos). Retrato ok. Imagem `06` (vermelho = zona insegura). | `css/envelope.css:61` `#pular{right:8px}`, `:63` `.chip-som{right:12px}`; paddings laterais fixos em `#intro` (20 px, l.3) e `#page` (16 px, `scenes.css:1`); só top/bottom usam `env()`. | `right:max(8px,env(safe-area-inset-right))`, `right:max(12px,env(safe-area-inset-right))`; paddings laterais `max(20px,env(safe-area-inset-left/right))`. |
| R3-05 | P3 | Chip de som fixo cobre conteúdo ao rolar (≤430 px): sobrepõe até 44×47 px do botão "Confirmar presença", de "Salvar na agenda" e do summary, e cobre 2 linhas de `.msg` já na primeira tela (360–430). Toque nessa faixa aciona a música, não o botão. Imagens `11`, `01`. | `.chip-som` 48 px `position:fixed` no canto inferior direito acima do conteúdo (z 60), conteúdo com 16 px de padding lateral. | Reduzir opacidade/tamanho quando parado fora do hover/foco, ocultar durante a rolagem, ou mover para o fim do fluxo após abrir; ou reservar a faixa do chip (padding-right) nos blocos de texto/botões. |
| R3-06 | P3 | `aria-pressed` e rótulo mudam juntos: após ligar, `aria-pressed="true"` + `aria-label="Desligar música"` ("Desligar música, botão alternar, pressionado" = mensagem contraditória). | `js/audio.js:54-55` `ui()` troca o `aria-label` conforme o estado e também usa `aria-pressed`. | Rótulo fixo ("Música") com `aria-pressed`, ou manter o rótulo dinâmico e remover `aria-pressed`. |
| R3-07 | P3 | `#intro role=dialog aria-modal` sem foco inicial (`document.activeElement` = `body`), o botão de som (fora do diálogo) segue visível e focável; "Pular" sem contexto; durante a abertura por Enter/Espaço o foco cai no `body` por ~1,6 s (envelope `disabled`). | `index.html:46`, `js/envelope.js:61,69` (`env.setAttribute('disabled')`). | `env.focus({preventScroll:true})` no carregamento, usar `aria-disabled` em vez de `disabled`, rótulo "Pular introdução", e/ou mover `#som` para dentro do diálogo ou tirar `aria-modal`. |
| R3-08 | P3 | Textos < 12 px: numerais dos meses 9,2 px @320 (11,2 @390), "dias" (`#contador .u`) 9,6 px, rótulos do cronômetro 11,5 px, subtítulo de presentes 12,2 px @320. | `css/scenes.css:19` (SVG escalado), `:32` `.6rem`, `:117` `.72rem`; `presentes.css` `.pr-s`. | `.u` ≥ `.72rem`, `.cd span` ≥ `.78rem`; numerais dos meses ≥ 12 px efetivos (ajustar `font-size` do SVG por viewport). |
| R3-09 | P3 | Numerais dos meses sobre o planeta gigante (3, 2, 4 em 360–430 px): contraste 1,9:1 (sobre #7FA6E8) a 4,3:1 (sobre #2465CE); pixel mediano 1,77 no "3" @390. Decorativo (`#orbita role=img`, número redundante). Imagem `13`. | Planeta `.p1` (z 2, `right:-56%`) passa atrás do aro direito da órbita. | Contorno/halo escuro nos numerais (`paint-order:stroke` com `stroke:#060D29`) ou afastar o planeta do aro. |
| R3-10 | P3 | `forced-colors: active`: o chip de som vira um círculo vazio (ícone invisível). Imagem `14` (canto inferior direito). | `css/envelope.css:64` ícone por `mask` + `background:currentColor`; em forced-colors o fundo é removido. | `@media (forced-colors:active){.chip-som::before{background:CanvasText}}` ou usar SVG inline com `fill:currentColor`. |
| R3-11 | P3 | Sem JS a seção de presentes some por completo (`display:none`, aceitável por ser opcional); se só `js/presentes.js` falhar, o accordion aparece e abre **vazio** (`open=true`, conteúdo 0 caracteres, altura 69 px). | `css/presentes.css` `html:not(.js) .presentes{display:none}`; `index.html` traz só o `<summary>`, corpo `.pr-cont` vazio. | Opcional: `<noscript>` com uma frase (ex.: "Peça sugestões de presente à família") e/ou esconder `details.presentes` por padrão e revelar só após `render()` (`d.hidden=false`). |

## Resumo
P0: 0 · P1: 0 · P2: 4 (R3-01 a R3-04) · P3: 7 (R3-05 a R3-11).

## Evidências visuais (`reports/polish/revisao/rodada3/`, 14 JPEG q70, todos < 200 KB)
`01-topo-mobile-6-viewports.jpg`, `02-nome-9-larguras.jpg`, `03-envelope-320-390.jpg`, `04-presentes-aberta-320-390-768.jpg`, `05-foco-teclado-envelope-e-summary.jpg`, `06-paisagem-safe-area-zonas-inseguras.jpg`, `07-aba-oculta-no-load-ceu-vazio-vs-normal.jpg`, `08-falha-space-js-envelope-preso.jpg`, `09-sem-js-pagina-inteira.jpg`, `10-reduce-motion-envelope-e-pagina.jpg`, `11-chip-som-cobre-botao-confirmar.jpg`, `12-emulacao-android-iphone-chromium.jpg`, `13-contraste-numerais-sobre-planeta.jpg`, `14-forced-colors-texto-degrade-invisivel.jpg`.

## Veredito
**Aprovado com ressalvas.** Em Chromium, a responsividade (9 viewports, sem overflow, nome sem cortes, accordion aberto sem overflow), os alvos de toque (todos ≥44 px), o contraste dos textos principais, o teclado (foco visível, Enter/Espaço/Esc, foco recuperado após abrir), a semântica (h1 único, hierarquia sem saltos, landmarks, `details/summary` expandido/recolhido, camadas decorativas `aria-hidden`) e o `prefers-reduced-motion` (estado final correto, sem animações) estão sólidos, e R2-05 está resolvido. Não há P0/P1. Recomendo corrigir antes de publicar os quatro P2, todos de correção curta: R3-01 (envelope preso se `BN.Espaco` falhar), R3-02 (`aria-hidden` permanente sem JS), R3-03 (céu não inicia se carregado em aba oculta) e R3-04 (safe-area lateral em paisagem). Os P3 são melhorias. **A compatibilidade com Safari/iOS, Firefox, WhatsApp in-app e leitores de tela reais NÃO está provada**: apenas Chromium foi executado; sugere-se uma passada manual em iPhone (Safari e WhatsApp), Android (Chrome e WhatsApp) e VoiceOver/TalkBack antes da divulgação ampla. Pontos de risco para esses ambientes (hipóteses não testadas): `<clipPath>` com `<use>` referenciando `<text>` e filtros SVG (`feSpecularLighting`) do nome, `text-wrap`, `grid-template-rows` animado, `100svh`, `overflow-x:clip`.

## Correções aplicadas (coordenador)
| Achado | Sev. | Correção | Evidência (RED→GREEN) |
|---|---|---|---|
| R3-01 | P2 | `envelope.js` chama o céu via `espaco()` com try/catch | test_rodada3_se_o_ceu_falhar_o_convite_abre_mesmo_assim |
| R3-02 | P2 | `aria-hidden` removido do `<main>` (já oculto por `visibility` antes de abrir) | test_rodada3_main_nao_nasce_aria_hidden |
| R3-03 | P2 | `visibilitychange` inicia o céu mesmo que `started` seja falso | test_rodada3_pagina_aberta_em_aba_oculta_inicia_o_ceu_ao_ficar_visivel |
| R3-04 | P2 | `env(safe-area-inset-*)` em #pular, .chip-som e paddings do #intro | test_rodada3_safe_area_lateral_em_paisagem |
P3 (R3-05…R3-11): registrados (chip de som sobre o RSVP ao rolar, foco inicial do diálogo, textos pequenos da órbita, etc.). Compatibilidade: apenas Chromium foi testado (WebKit/Firefox indisponíveis); iOS/Safari/WhatsApp in-app NÃO verificados.
