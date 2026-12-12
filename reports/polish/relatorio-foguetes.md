# Relatório — Task 1: Foguetes (Agente 03, Motion Design)

Branch `feat/final-foguetes` (worktree `/home/claude/wt/foguetes/benjamin-noah`). Base: `main` d3a5512 + plano f024481.

## Resumo
Causa raiz corrigida: `faixa()`/`lacunas()` restringiam o centro do foguete a colunas laterais (mobile -3,5%..1,5% da largura), por isso ele só aparecia nos cantos. Foram removidas. Agora o foguete percorre três trajetórias determinísticas calculadas a partir de W/H reais, atravessando a tela, com rotação tangente, rastro dourado/alaranjado que se dissipa e escurecimento (opacidade 0,26) sobre blocos importantes.

- **A** diagonal ascendente: entra embaixo-esquerda, sai em cima-direita (Bézier com leve S, passa pelo centro).
- **B** travessia horizontal esq→dir com inclinação suave e ondulação pequena de altitude (amplitude min(5%H, 6%W)).
- **C** entra pela lateral direita (≈70% da altura), sobe em curva até o alto-esquerdo (≈4% da altura).

## Arquivos
- `js/space.js` — novo bloco "foguetes" (trajetoria, montaKf, foguete, reOpacidade); `intervalo()`; hook no `varre()`; limpeza no resize.
- `css/space.css` — `.rastro-f` reescrito (cone afilado com gradiente dourado→laranja→transparente + núcleo claro).
- `tests/test_space.py` — bloco de foguetes reescrito (a premissa "faixa lateral" deixou de valer).
- `reports/polish/foguetes/*.png` — 18 capturas (390×844 e 1440×900).

## Decisões
- Bézier cúbica por trajetória, reamostrada por **comprimento de arco** em 64 pontos (≥12 exigidos): velocidade uniforme e keyframes igualmente espaçados. Rotação = tangente analítica da Bézier (+90° porque o nariz do SVG aponta para cima), normalizada em [0,360) — para A/B/C nunca cruza 0/360, então a interpolação do `rotate()` não dá "cambalhota".
- Pontos inicial/final ficam a `2,4×tamanho` além da borda (fora da tela). Tamanho: 34 px (<900) / 42 px.
- `BN.Espaco.trajetoria(nome[,w,h])` → `{nome, comprimento, pontos:[{x,y,ang}], cobertura:{x,y}}`; sem aleatoriedade. `cobertura` = fração de W/H coberta pelos pontos dentro do viewport. `foguete({traj, duracao})`; sem `traj` sorteia entre as duas diferentes da última (alternância garantida). `forcar` é aceito e ignorado (compat.). `ultimaRota()` devolve 'A'|'B'|'C'.
- Duração padrão = comprimento/280 px/s limitado a 4–7 s. Easing `cubic-bezier(.33,0,.67,1)` no total; offsets dos keyframes de posição e opacidade coincidem, então o escurecimento fica alinhado à posição mesmo com easing.
- **Dimming**: no lançamento, para cada uma das 64 amostras testa-se interseção (raio 0,95×tam+8 px) com os retângulos do seletor BLOQ; amostra escura = 0,26, com 1 amostra de folga de cada lado (a interpolação linear não deixa opacidade alta dentro do bloco). Entrada/saída: opacidade 0→0,95 e escala 0,55→1 nas 3 primeiras/últimas amostras.
- **Rolagem durante o voo**: o listener de scroll já existente (passivo, rAF) chama `effect.setKeyframes` com a opacidade recalculada, preservando o tempo da animação. Resize cancela o foguete em voo.
- `bloqueios()` retorna `[]` antes de `body[data-aberto]` (a `#page` está `visibility:hidden` no envelope) e ignora elementos `visibility:hidden` → no envelope o foguete cruza com opacidade plena.
- Intervalo entre lançamentos: `intervalo()` = 8–15 s (exposto para teste); primeiro lançamento 4,5 s após o start; `window.__fogMs=[primeiro,intervalo]` continua valendo. Um por vez (`fogAtivo`), cancelado com aba oculta (`stop()`), `BN.reduce` → `foguete()` devolve false e nada é agendado.
- Só transform/opacity animados (translate3d/rotate/scale + opacity; rastro usa `sopro` transform+opacity, `chama` transform).

## Testes
`python3 -m pytest tests/test_space.py -q` → **67 passed** (130 s). Cobrem: A/B/C × 7 viewports (320×568, 360×800, 390×844, 768×1024, 1024×768, 1440×900, 1920×1080) para cobertura ≥60%, determinismo, extremos fora da tela/formato (monotonia de A, ondulação de B, C direita→alto-esquerdo), rotação tangente (≤14° vs diferença finita) e curva suave (≤18° por passo); orientação cardinal; recálculo com viewport real; voo real no DOM (passa pelo meio da tela, rotação computada acompanha o deslocamento); duração 4–7 s e ≥12 keyframes; um por vez; alternância (9 lançamentos, nenhum repetido, 3 distintas); fade/escala de entrada e saída; dimming ≤0,3 sobre blocos (mobile e desktop, trajetórias A/B/C) e visibilidade fora deles; reavaliação ao rolar; envelope sem blocos com opacidade plena; rastro dourado→transparente; aba oculta (sem DOM/animação/timer); sem vazamento (`#orbes` volta a 3 filhos, 0 animações); intervalo 8–15 s; agendamento natural; reduce-motion. Testes de camadas/planetas/parallax/cadente/robustez (sem WAAPI, sem canvas) intactos. `test_parallax_discreto_um_unico_listener` ficou intermitente sob carga (aguardava só 200 ms); agora espera a variável `--py` aparecer.

## Capturas (reports/polish/foguetes/)
`{A,B,C}-{390x844,1440x900}-envelope.png` e `...-aberto-30.png` / `-aberto-70.png` (animação pausada em 50%, 30% e 70% do voo). Verificadas visualmente: foguete no meio da tela, nariz na direção do movimento, rastro dourado atrás. Observação: nas capturas "envelope" o `#intro` foi ocultado por CSS injetado (`visibility:hidden`) porque neste worktree o `#intro` ainda é opaco (Task 2, outro agente, torna-o transparente); com a Task 2 integrada o foguete aparecerá atrás do envelope sem essa injeção. Nas capturas "aberto", onde o foguete passa por trás de blocos (ex.: Benjamin/mensagem) ele fica a 26% de opacidade e, por estar em z 2 < `#page` 5, atrás da arte — por isso 30%/70% mostram trechos livres.

## Problemas / limitações
- Em celular a coluna de conteúdo ocupa quase toda a largura (blocos 16–374 px), então na página aberta o foguete fica quase sempre esmaecido e visível sobretudo nas bordas e entre blocos; no envelope e em telas largas aparece plenamente. É consequência direta da regra "nunca cobre rosto/botões/texto" com camada atrás do conteúdo.
- Os retângulos de BLOQ são caixas (ex.: `.msg` de largura total), não o texto exato: o escurecimento é conservador.
- Cobertura é medida por amostras (erro ≤ ~5%); o teste usa essa tolerância.
- WebKit/Firefox indisponíveis: só Chromium testado. `effect.setKeyframes` é protegido por try/catch; sem ele a opacidade segue a do lançamento.
- O foguete não é recalculado em resize (é cancelado; o próximo lançamento usa o novo W/H).
