# Rodada 4 — Desempenho, segurança e estabilidade (revisão independente)

Branch `feat/benjamin-final-polish` (HEAD b14e725) **vs** base publicada d3a5512. Somente leitura no código-fonte; scripts e dados brutos em `reports/polish/revisao/rodada4/`.

## Objetivo
Comparar base e atual em peso, requisições, tempo de carga, long tasks, quadros (CPU 4×), animações, vazamentos (DOM/listeners/timers/rAF/heap), aba oculta, segurança e estabilidade; classificar regressões.

## Arquivos analisados
`index.html`, `js/{space,envelope,presentes,config,orbit,countdown,util,links,main,audio}.js`, `css/{space,envelope,scenes,presentes,base,tokens}.css`, plano `docs/superpowers/plans/2026-12-11-final-polish-plan.md`, árvore publicada (raiz do repositório, `.nojekyll`).

## Metodologia
- Playwright Chromium 158, 390×844 DPR 2 mobile (demais viewports na tabela de estabilidade), `python3 -m http.server` em portas próprias (base 8101, atual 8102, sem compressão), fontes do Google com stub (CSS vazio), cache desligado.
- Peso/requisições: CDP `Network.loadingFinished.encodedDataLength` (3 repetições, idênticas), sem contar fontes externas (stub) nem `data:`. Gzip estimado com `gzip -9` (GitHub Pages comprime texto).
- Carga/long tasks: PerformanceObserver `longtask`/`paint`/`largest-contentful-paint`/`layout-shift`, mediana de 3 execuções, CPU 1× e 4× (`Emulation.setCPUThrottlingRate`).
- Quadros: medidor rAF + `Performance.getMetrics`, CPU 4×, dois níveis: normal (`hardwareConcurrency=8`) e fraco (`hardwareConcurrency=2`). Foguetes naturais desligados (`__fogMs`) e lançados de forma forçada e igual nas duas árvores (`foguete({forcar:true,duracao:6000})`).
- Vazamentos: `add_init_script` instrumenta `addEventListener/removeEventListener`, `setTimeout/Interval` e `requestAnimationFrame` (pendentes + pico), `HeapProfiler.collectGarbage` antes de cada leitura de heap, ~99 s com foguetes a cada 1,5 s (`__fogMs=[1500,1500]`), cadente forçada, abrir/fechar presentes, rolagem, aba oculta/visível simulada e resize 390↔360 a cada ciclo.
- Aba oculta: `document.hidden`/`visibilityState` sobrescritos + evento `visibilitychange` (limitação: não é ocultação real do compositor).
- Estabilidade: `pageerror`, `console.error/warning`, `requestfailed`, HTTP ≥400 em 7 viewports; cada JS e cada CSS bloqueado individualmente; 9 APIs ausentes.
- Lighthouse: **indisponível** (`which lighthouse` vazio, sem rede para `npx`); substituído pelas métricas acima (FCP/LCP/CLS, long tasks, TBT aproximado, tracing de raster).
- Limites: headless com rasterização por software, 2 núcleos; os números absolutos não representam um aparelho real, a comparação base×atual é válida (mesmas condições). Uma única rodada por fase para quadros.

## Tabela base → atual (números reais)

| Métrica | Base | Atual | Δ |
|---|---|---|---|
| Peso transferido (sem fontes externas) | 418.114 B | 455.535 B | +37.421 B (+9,0%) |
| Peso de texto (HTML+CSS+JS), bruto | 83.541 B | 120.580 B | +37.039 B (+44%) |
| Peso de texto, gzip -9 | 29.718 B | 42.360 B | +12.642 B (+42%) |
| Imagem (benjamin.webp) | 331.705 B | 331.705 B | 0 |
| Requisições locais | 16 | 18 | +2 (presentes.css, presentes.js) |
| Requisições externas | 1 CSS Google Fonts (+preconnect) | 1 CSS Google Fonts (+preconnect) | 0 |
| index.html | 19.126 B | 27.297 B | +8.171 |
| js/space.js | 13.208 B | 21.703 B | +8.495 |
| js/envelope.js | 2.735 B | 6.111 B | +3.376 |
| js/config.js | 1.079 B | 3.176 B | +2.097 |
| js/presentes.js (novo) | – | 4.674 B | +4.674 |
| css/envelope.css | 5.599 B | 8.862 B | +3.263 |
| css/presentes.css (novo) | – | 6.254 B | +6.254 |
| css/scenes.css | 14.266 B | 14.963 B | +697 |
| css/space.css | 6.494 B | 6.888 B | +394 |
| Demais (orbit, audio, countdown, links, util, main, base, tokens) | inalterados | inalterados | 0 |
| DOMContentLoaded / load (1×, mediana) | 127 / 158 ms | 144 / 176 ms | +17 / +18 ms |
| DOMContentLoaded / load (4×, mediana) | 304 / 352 ms | 406 / 456 ms | +102 / +104 ms |
| FCP = LCP (1× / 4×) | 164 / 284 ms | 164 / 292 ms | ≈0 |
| CLS | 0 | 0 | 0 |
| Long tasks na carga (4×, 3 execuções) | 88, 0, 143 ms | 160, 52, 189 ms | ligeiramente maior |
| Long tasks na abertura do envelope (4×) | 0 | 0 | 0 |
| Nós DOM após carga | 331 | 537 (presentes renderizado) | +206 |
| **Custo do lançamento de um foguete, CPU 1×** | 0,8–1,4 ms | 17–81 ms (18–24 típico; 1º 62–81) | +17 a +80 ms |
| **Custo do lançamento, CPU 4× (normal)** | 1,7–8,3 ms | 43–309 ms (1º 237–309) | até ×35 |
| **Custo do lançamento, 4× + hardwareConcurrency=2** | 3,5–6,3 ms | 126–338 ms | até ×54 |
| Long tasks em 30 s de foguetes naturais, 4× | 0 | 5 (54, 109, 127, 130, 136 ms) | regressão |
| Animações infinitas (document.getAnimations) normal | 20 | 23 (+nome-varre, 2× nome-flare) | +3 |
| Animações infinitas, nível fraco | 12 | 14–15 | +2–3 |
| Animações totais com foguete (normal) | 25 | 29 | +4 |
| Elementos animados (página, normal) | 11 | 14 | +3 |
| Envelope: animações infinitas próprias | 0 | 3 (selo-pulso, selo-respira, toque-respira; somem ao abrir) | +3 temporárias |
| Propriedades não-compositor animadas | `#frase`: filter, background-position (já aprovado) | idem; nome só transform/opacity | 0 |
| Raster do nome (tracing 4×, ms/s) | 16,1 (RasterTask total da página) | 17,2 (14,7 sem as animações do nome) | +1,1 / +2,5 |
| Loops de rAF simultâneos (pico, 99 s) | 2 | 2 (céu + órbita) | 0 |
| rAF pendentes em repouso após a órbita | 1 | 1 | 0 |
| Listeners (instrumentados, estável nos 99 s) | 26 | 36 | +10 (presentes ×3, envelope ×7), sem crescimento |
| Crescimento DOM em 99 s | 315→323 | 473→483 (voo=1 transitório) | +8 / +10, estável |
| Timers pendentes (início → fim) | 2 → 2 | 2 → 3 (cadente de 1,7 s) | sem acúmulo; pico 7 → 9 |
| Heap JS após GC (início → fim, 99 s) | 2.271 → 2.333 KB (+62) | 2.413 → 2.519 KB (+106; platô desde ~26 s) | sem vazamento |
| `Performance.getMetrics` Nodes / JSEventListeners (início → fim) | 667→674 / 45→41 | 1.040→1.053 / 52→51 | estável |
| rAF/timers criados com aba oculta (4 s) | 0 / 0 | 0 / 0 | 0 |
| Foguete/cadente ao ocultar | removidos | removidos | 0 |
| Carregar já oculto, depois ficar visível | céu **nunca inicia** (running=false) | céu inicia (running=true) | melhoria |
| Erros de console/pageerror/requestfailed, 7 viewports (320×568 … 1920×1080) | 0 | 0 | 0 |
| Rolagem horizontal, 7 viewports | não | não | 0 |
| Bloqueio de `space.js` | 2 pageerror (`BN.Espaco` indefinido) | 0 erros, convite abre | melhoria |

**Nível normal (hardwareConcurrency=8, nível de céu 1)** — frame médio ms / fps / quadros >33 ms (base → atual)

| Fase (4×, 390×844) | frame médio (ms) | fps | quadros >33 ms | pior frame (ms) |
|---|---|---|---|---|
| envelope_idle | 16.7 → 16.9 | 60.0 → 59.3 | 0 → 0 | 16.8 → 33.4 |
| abrindo | 16.7 → 16.7 | 60.0 → 60.0 | 0 → 0 | 16.8 → 16.8 |
| orbita | 22.1 → 21.0 | 45.2 → 47.5 | 22 → 11 | 66.6 → 50 |
| pagina_ociosa | 17.4 → 16.8 | 57.5 → 59.5 | 2 → 1 | 50 → 33.4 |
| foguete_voo | 17.1 → 16.9 | 58.3 → 59.2 | 3 → 1 | 33.4 → 33.4 |
| rolagem_com_foguete | 17.8 → 17.1 | 56.2 → 58.6 | 6 → 1 | 33.4 → 33.4 |
| long tasks (sessão toda) | n 3 (máx 114 ms) → n 4 (máx 105 ms) | | | |

**Nível fraco (hardwareConcurrency=2, nível de céu 0, 30 fps)** — frame médio ms / fps / quadros >33 ms (base → atual)

| Fase (4×, 390×844) | frame médio (ms) | fps | quadros >33 ms | pior frame (ms) |
|---|---|---|---|---|
| envelope_idle | 16.7 → 16.7 | 60.0 → 59.8 | 0 → 0 | 16.8 → 33.4 |
| abrindo | 16.7 → 16.7 | 60.0 → 60.0 | 0 → 0 | 16.8 → 16.8 |
| orbita | 16.8 → 17.0 | 59.5 → 58.8 | 1 → 0 | 50 → 33.3 |
| pagina_ociosa | 16.7 → 16.7 | 60.0 → 60.0 | 0 → 0 | 16.8 → 16.8 |
| foguete_voo | 16.7 → 16.7 | 60.0 → 60.0 | 0 → 0 | 16.8 → 16.8 |
| rolagem_com_foguete | 16.7 → 16.7 | 59.8 → 60.0 | 0 → 0 | 33.4 → 16.8 |
| long tasks (sessão toda) | n 2 (máx 93 ms) → n 1 (máx 122 ms) | | | |

Tamanho do conjunto publicável (Pages serve a raiz): `reports/` rastreado 34,8 MB → 43,5 MB (+8,7 MB), além de `entrega/` (2,4 MB), `assets/benjamin-original.png` (1,5 MB), `tests/`, `docs/`, `build/` (não carregados pelos visitantes).

## Achados

### R4-01 — P2 — Lançamento do foguete trava a thread principal (43–338 ms em aparelho lento)
- **Evidência:** `BN.Espaco.foguete()` cronometrado dentro de `setTimeout` (m5/m10): base 1,7–8,3 ms (4×) e 3,5–6,3 ms (4× + 2 núcleos); atual 43–309 ms (4×) e 126–338 ms (4× + 2 núcleos); a 1× custa 17–81 ms. Em 30 s de agenda natural a 4× o PerformanceObserver registrou 5 long tasks (54–136 ms) contra 0 na base. O 1º lançamento é o pior (JIT frio). Com a página aberta (presentes abertos, 2.623 px) o custo permanece 43–83 ms (4×).
- **Causa:** `plano()` avalia `NVAR=120` variantes; cada uma chama `trajetoria()` (amostra 300 pontos de Bézier, até 8 tentativas), `niveis()` (96 pontos × ~35–40 blocos), `tempos()` e `visibilidade()`. Roda inteiro no mesmo tick do `setTimeout`, também no nível fraco (nível 0), que é onde menos se pode pagar. Repete-se a cada 8–15 s.
- **Impacto:** engasgo único de 0,1–0,3 s a cada lançamento em celular fraco (tela congelada e toque sem resposta). Os quadros médios não mudam, ver tabela (o medidor rAF não captura o pico; os long tasks e o cronômetro sim). Não impede o uso.
- **Correção mínima:** reduzir `NVAR` para 12–16 e parar na primeira variante com `score` ≥ limiar (a base já escolhe a melhor entre poucas); e/ou no nível 0 usar `NVAR≈6`; calcular `bloqueios()` uma vez; opcionalmente dividir o cálculo em `requestIdleCallback`/`setTimeout(0)` por blocos de variantes. Alternativa: documentar a justificativa técnica (a visibilidade do foguete) e aceitar o custo, mas o requisito do usuário pede justificativa para regressões significativas.

### R4-02 — P3 — Peso e tempo de carga maiores, aceitáveis mas sem diferimento
- **Evidência:** +37,4 KB (+9%), gzip de texto +12,6 KB, +2 requisições; DCL/load +17 ms (1×) e +102 ms (4×); FCP/LCP/CLS iguais; imagem (73% do total) inalterada.
- **Causa:** `presentes.css/js` e o bloco de dados de `config.js` carregam no início embora a seção comece fechada e abaixo da dobra; `space.js` +8,5 KB (trajetórias).
- **Correção mínima (opcional):** `media`/carga adiada de `presentes.css`, ou carregar `presentes.js` somente quando `details` abrir; minificar JS/CSS (≈-30%). Não bloqueia publicação.

### R4-03 — P3 — Links externos sem `noreferrer`
- **Evidência:** os 3 links (`#wa`, `#map`, `#cal`) têm `target="_blank" rel="noopener"`, https; `window.opener === null` nos três; o Referer capturado em cada destino foi a origem do convite (`http://127.0.0.1:8102/`; em produção `https://faemrasi.github.io/`). Não há `<meta name="referrer">`.
- **Causa:** `rel` sem `noreferrer`; `js/links.js` não define `rel` (os `href` são reescritos, o resto não).
- **Correção mínima:** `rel="noopener noreferrer"` nos três `<a>` e `<meta name="referrer" content="strict-origin-when-cross-origin">` (ou `no-referrer`). Impacto real baixo (vaza só a origem; o convite já é `noindex`), mas o requisito do usuário lista `noopener noreferrer`.

### R4-04 — P3 — Sem CSP, scripts/handlers inline e fontes de terceiros
- **Evidência:** sem `<meta http-equiv="Content-Security-Policy">`; 1 script inline (head) e 1 handler inline (`onload="this.media='all'"` do CSS do Google); Google Fonts com `preconnect`, `display=swap` e pilha de fallback (`system-ui`/`ui-monospace`) corretos; nenhum service worker (`getRegistrations()=0`), nenhum cookie, `localStorage` vazio (só `bn.som` após ligar a música), nenhuma chamada `fetch/XHR`.
- **innerHTML:** `countdown.js` (números de `Date` + texto fixo), `space.js` (constante `SVG_F`) e nenhum em `presentes.js`/`envelope.js` (usam `createElement/textContent`; dados vindos de `BN.PRESENTES`, constante do próprio bundle). Nenhuma fonte de dado externa (sem `location`, `postMessage`, `fetch`) → **sem vetor de XSS**.
- **Correção mínima:** meta CSP com hash do script inline (`default-src 'self'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src 'self' data:; connect-src 'none'; base-uri 'none'`) e `form-action 'none'`; opcional hospedar as fontes (evita envio de IP ao Google, LGPD).

### R4-05 — P3 — Exposição desnecessária pelo GitHub Pages (raiz inteira publicada)
- **Evidência:** `.nojekyll` na raiz; tudo versionado é servido: `reports/` (43,5 MB, +8,7 MB nesta branch), `tests/`, `docs/` (com URL de sessão `claude.ai/code/session_…` em `docs/superpowers/plans/…`), `build/`, `entrega/*.zip` (2,4 MB), `assets/benjamin-original.png` (1,5 MB), `assets/mensagem-whatsapp.txt`. O número de WhatsApp aparece em `index.html` e `js/config.js` (necessário ao RSVP) e também em `tests/`, `reports/relatorio*.md` e `docs/`.
- **Causa:** publicação da raiz do repositório, sem lista de arquivos.
- **Correção mínima:** publicar só uma pasta/ação de deploy com `index.html`, `css/`, `js/`, `assets/{benjamin.webp,favicon.svg}`, `og-benjamin-v2.jpg`; remover a URL de sessão dos docs. Pré-existente na base, agravado pelo volume novo de evidências.

### R4-06 — P3 — Cabeçalho de presentes aparece vazio se `presentes.js`/`config.js` falham
- **Evidência:** com `js/presentes.js` ou `js/config.js` bloqueado, `details.presentes` fica visível (`visivel:true`) e `.pr-cont` com 0 filhos (m10); abrir mostra o cartão sem conteúdo. Sem erro de console.
- **Correção mínima:** `details.presentes{display:none}` por padrão e `d.hidden=false`/classe em `init()` depois de `render()`.

### R4-07 — P3 — Animações infinitas novas sem pausa fora da tela e sem versão econômica
- **Evidência:** +3 infinitas (`nome-varre`, 2× `nome-flare`) que continuam rodando com o nome fora da tela (marcadas "fora da tela" em `getAnimations()`); no envelope, 3 infinitas (`selo-pulso`, `selo-respira`, `toque-respira`) não são desligadas por `.baixo` (a regra só cobre `.neb/.bola/.raios/.halo`). Custo medido pequeno: RasterTask 17,2 vs 14,7 ms/s sem as animações do nome (base 16,1); FPS iguais. Nenhum `filter/blur/drop-shadow` é animado; o SVG do nome usa `feGaussianBlur/feSpecularLighting` estáticos.
- **Correção mínima:** `.baixo .n-varre,.baixo .n-flare,.baixo .selo::after{animation:none}`; opcional `animation-play-state:paused` quando o nome sai da vista.

## Sem achado (verificado)
- Vazamentos: DOM, listeners (36 constantes), timers, intervalos (1, o do contador), rAF (1 em repouso, pico 2) e heap estáveis em ~99 s com foguetes/cadentes/presentes/visibilidade/resize; sem timers órfãos; foguete único (`#voo` ≤ 1 filho).
- Aba oculta: 0 rAF, 0 timers criados em 4 s, foguete/cadente removidos, contador pausado; volta visível retoma 1 loop do céu e 1 da órbita. Melhor que a base ao carregar oculto.
- Estabilidade: 0 erros em 7 viewports nas duas árvores. Com cada JS bloqueado a página fica utilizável (`audio/main/orbit/presentes/space` sem erro novo; `config/countdown/links/util` geram os mesmos pageerrors da base; `envelope.js` e `util.js` caem no fallback `safe` de 7 s, igual à base). CSS bloqueado: página abre sem erros. APIs ausentes (`Element.animate`, `matchMedia`, `localStorage` com exceção, `AudioContext`, `canvas.getContext` nulo, `hardwareConcurrency` indefinido, `getAnimations`/`decode`): sem erro e convite abre; só `URLSearchParams` e `Promise.race` ausentes quebram (iguais na base; navegadores antigos).
- Pequeno: `envelope.js` deixa 2 listeners globais (`document.pointerup`, `window.blur`) após remover o envelope; constantes, sem crescimento.

## Contagem
P0: 0 · P1: 0 · P2: 1 (R4-01) · P3: 6 (R4-02 a R4-07)

## Veredito
**Aprovado com ressalva.** Nenhum bloqueio de publicação e nenhuma regressão de quadros, vazamento ou erro. Quadro médio com CPU 4× igual ou melhor que a base (órbita normal 22,1→21,0 ms; demais 16,7–17,8→16,7–17,1 ms). A única regressão significativa é R4-01 (custo do lançamento do foguete); corrigir antes de publicar ou documentar a justificativa técnica, conforme a exigência do usuário. Os P3 são melhorias de higiene e segurança.

## Correções aplicadas (coordenador)
| Achado | Sev. | Correção | Evidência |
|---|---|---|---|
| R4-01 | P2 | `plano()` avalia 1 forma base + variantes sorteadas: ≤24 (≤12 em aparelho fraco) em vez de 120, com saída antecipada quando a variante já é boa (visível ≥70% e trecho ≥2,5 s); peso da centralidade .12→.28 para manter o voo no meio da tela quando tudo está livre | test_rodada4_planejamento_do_foguete_nao_trava_a_thread (RED→GREEN); bem_visivel e orientação estáveis em 5 repetições |
| R4-03 | P3 | `rel="noopener noreferrer"` nos links externos | grep no index.html |
| R4-02/04/05/06/07 | P3 | registrados. R4-05 (GitHub Pages serve a raiz inteira) é pré-existente; evidências comprimidas para JPEG. R4-06 (cabeçalho de presentes sem corpo se presentes.js falhar) aceito: falha dupla improvável |
Consequência de projeto documentada: com menos variantes, em pontos da página onde nenhuma trajetória fica visível (ex.: fim da página no celular) o foguete NÃO é lançado (a agenda tenta de novo); no envelope e nas áreas livres voa sempre.
