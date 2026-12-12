# Relatório — Task 3: Nome premium (Agente 02)

Branch: `feat/final-nome`. Arquivos tocados: `index.html` (só o `<h1 class="nome">`), `css/scenes.css` (só `.nome`, `.nome-art`, `.n-*`, `.spk.t1/.t2`), `tests/test_layout.py` (só testes do nome), novo `tests/test_nome.py`, capturas em `reports/polish/nome/`.

## Causa raiz confirmada
O "marrom" não vinha só do `-webkit-text-stroke` e das sombras: o `.nome::before` (cópia do texto em `#B8801A` + extrusão `#8a5d12…#5e3d08`) fica em `z-index:-1`, mas **acima** do `background-clip:text` do próprio `<h1>`. O degradê dourado era literalmente coberto pela cópia marrom. Captura "antes": luminância média do preenchimento 132/255 e 32% dos pixels quentes marrons.

## Solução: arte SVG em camadas dentro do `<h1>`
Avaliei SVG vs. CSS puro e escolhi SVG: dá controle real de camadas (contorno + aro + extrusão + bisel), `clipPath` para a varredura de luz com `transform` (CSS puro exigiria animar `background-position`, proibido) e largura independente da fonte.
- Semântica: `<h1 id="nome" class="nome" data-t="Benjamin Noah" aria-label="Benjamin Noah">`; o SVG é `aria-hidden`; o texto real aparece uma única vez (`<text id="nm">`, as demais camadas são `<use>`), então `textContent` continua "Benjamin Noah".
- Camadas (fundo para frente): sombra suave azul-noite, halo dourado difuso, contorno azul escuro (#10265C/#0A1A4A, 26 un. em 100 un. de corpo, com degraus de profundidade), aro fino luminoso (#8DB8FF), extrusão dourada leve (#E8A317 a #D88F0E, sem tons escuros), face com degradê #FFF1A8, #FFDC5E, #FFC83D, #F5AA1E, #E8A317 e bisel por `feSpecularLighting`, reflexo de gloss no topo e varredura de brilho, mais 2 flares de 4 pontas sobre as letras.
- Robustez de fonte: `textLength="717"` + `lengthAdjust="spacingAndGlyphs"` com `letter-spacing:4`. Medi Fredoka 700 (717 un. com o espaçamento) e a fonte de fallback (~10% mais larga). Com o Google Fonts bloqueado, o nome ocupa exatamente a mesma largura (testado).
- Tamanho: `.nome{font-size:clamp(2.4rem,13vw,5.6rem);width:min(7.77em,100%)}` — cabe de 320 a 1920 px sem corte, sem rolagem horizontal, uma linha; continua o maior elemento tipográfico.
- Estrelas de 4 pontas: `.spk.t1/.t2` mantidas e reposicionadas (agora `pointer-events:none`), mais 2 flares dentro das letras.

## Animação (só transform/opacity, tudo em CSS, gatilho `body[data-aberto]`)
- `nome-entra` 1,15 s, uma vez: opacidade 0 para 1 e escala .86, 1.025, 1 (estabiliza).
- `nome-varre` + `nome-flare`: período 10,5 s, primeiro disparo em 1 s (a luz percorre as letras) e depois um brilho discreto a cada 10,5 s (≥ 8 s). Sem rotação nem pulsação.
- `prefers-reduced-motion`: sem animações, estado final (opacidade 1, sem transform; flares visíveis estáticos, varredura fora do quadro).
- Sem JS/sem abertura: nome estático e visível.

## Testes
- `python3 -m pytest tests/test_nome.py -q` → 9 passed. Cobrem: luminância média do preenchimento ≥170 (medido ~204), saturação ≥ .6, marrom ≤ 9% (medido 5,5%; antes 32% e luma 132), contorno azul presente, 7 viewports sem corte/rolagem/quebra, h1 acessível, entrada única + brilho ≥ 8 s, varredura horizontal, reduce-motion, `pointer-events:none`, keyframes só transform/opacity, fallback de fonte.
- `python3 -m pytest tests/test_layout.py -q` → 23 passed (ajustados só os testes do nome: estrutura SVG, `PERMITIDAS` ganhou `nome-varre`/`nome-flare`). `test_envelope.py -k keyframes` também passa (rodei só esse para checar a regra de keyframes).

## Capturas (`reports/polish/nome/`)
- `antes-*` (HEAD), `final-*` (novo); sufixos `fredoka` (Fredoka real, injetada só na captura via rota, vinda do pacote npm `@fontsource/fredoka`, nada no repositório) e `fallback` (Google Fonts bloqueado, como no sandbox). Viewports: 320×568, 360×800, 390×844, 430×932, 768×1024, 1440×900, 1920×1080; @2x (e @3x nos móveis).
- `frames-entrada-contato.png` + `frame-entrada-*.png`: frames determinísticos da entrada (0, 350, 850, 1400, 2000, 2600 ms) pausando a Web Animations API.
- `ferramentas/`: scripts de captura (`cap.py`, `frames.py`) e o controle negativo (`neg.py`, roda a amostragem de pixels contra o HEAD antigo).

## Preocupações
1. Em telas curtas a seção do nome fica abaixo da primeira dobra; como o gatilho é só `body[data-aberto]` (sem IntersectionObserver, conforme o plano), a revelação e a primeira varredura podem acontecer antes de o usuário rolar até lá. Os brilhos periódicos (10,5 s) compensam, mas a entrada em si pode passar despercebida. Se quiserem, dá para disparar por IntersectionObserver em `main.js` (fora do meu escopo).
2. O `<h1>` agora tem `aria-label`; leitores de tela leem o rótulo e ignoram o SVG. O texto indexável (`<text>`) está dentro do SVG.
3. Teste de cor depende do Chromium/Playwright (screenshot); limiares têm folga (204 vs 170, 5,5% vs 9%).
4. As capturas pesam ~14 MB (PNG); podem ser podadas antes do merge se necessário.
