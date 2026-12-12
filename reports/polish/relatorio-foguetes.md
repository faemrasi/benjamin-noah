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
`python3 -m pytest tests/test_space.py -q` → **77 passed** após a revisão (ver "Revisão 2"; primeira entrega: 67). Cobrem: A/B/C × 7 viewports (320×568, 360×800, 390×844, 768×1024, 1024×768, 1440×900, 1920×1080) para cobertura ≥60%, determinismo, extremos fora da tela/formato (monotonia de A, ondulação de B, C direita→alto-esquerdo), rotação tangente (≤14° vs diferença finita) e curva suave (≤18° por passo); orientação cardinal; recálculo com viewport real; voo real no DOM (passa pelo meio da tela, rotação computada acompanha o deslocamento); duração 4–7 s e ≥12 keyframes; um por vez; alternância (9 lançamentos, nenhum repetido, 3 distintas); fade/escala de entrada e saída; dimming ≤0,3 sobre blocos (mobile e desktop, trajetórias A/B/C) e visibilidade fora deles; reavaliação ao rolar; envelope sem blocos com opacidade plena; rastro dourado→transparente; aba oculta (sem DOM/animação/timer); sem vazamento (`#orbes` volta a 3 filhos, 0 animações); intervalo 8–15 s; agendamento natural; reduce-motion. Testes de camadas/planetas/parallax/cadente/robustez (sem WAAPI, sem canvas) intactos. `test_parallax_discreto_um_unico_listener` ficou intermitente sob carga (aguardava só 200 ms); agora espera a variável `--py` aparecer.

## Capturas (reports/polish/foguetes/)
`{A,B,C}-{390x844,1440x900}-envelope.png` e `...-aberto-30.png` / `-aberto-70.png` (animação pausada em 50%, 30% e 70% do voo). Verificadas visualmente: foguete no meio da tela, nariz na direção do movimento, rastro dourado atrás. Observação: nas capturas "envelope" o `#intro` foi ocultado por CSS injetado (`visibility:hidden`) porque neste worktree o `#intro` ainda é opaco (Task 2, outro agente, torna-o transparente); com a Task 2 integrada o foguete aparecerá atrás do envelope sem essa injeção. Nas capturas "aberto", onde o foguete passa por trás de blocos (ex.: Benjamin/mensagem) ele fica a 26% de opacidade e, por estar em z 2 < `#page` 5, atrás da arte — por isso 30%/70% mostram trechos livres.

## Problemas / limitações
- Em celular a coluna de conteúdo ocupa quase toda a largura (blocos 16–374 px), então na página aberta o foguete fica quase sempre esmaecido e visível sobretudo nas bordas e entre blocos; no envelope e em telas largas aparece plenamente. É consequência direta da regra "nunca cobre rosto/botões/texto" com camada atrás do conteúdo.
- Os retângulos de BLOQ são caixas (ex.: `.msg` de largura total), não o texto exato: o escurecimento é conservador.
- Cobertura é medida por amostras (erro ≤ ~5%); o teste usa essa tolerância.
- WebKit/Firefox indisponíveis: só Chromium testado. `effect.setKeyframes` é protegido por try/catch; sem ele a opacidade segue a do lançamento.
- O foguete não é recalculado em resize (é cancelado; o próximo lançamento usa o novo W/H).

## Revisão 2 (feedback do coordenador: foguete quase invisível no celular com a página aberta)
Causa: a camada ficava atrás de `#page` e em celular os blocos cobrem toda a largura. Mudanças (js/space.js, css/space.css, tests/test_space.py):
1. **Tamanho**: 44 px (<900 px) / 52 px (desktop) (antes 34/42).
2. **Planejador de variantes**: a cada lançamento são geradas `NVAR=120` variantes da forma sorteada (pontos de passagem, altitude, curvatura; `trajetoria(nome,w,h,v)`, v=0 é a forma base, v>=1 determinística por semente; variantes com cobertura <60% são descartadas) e voa a de maior pontuação com o scroll atual = fração de tempo visível (dentro da tela e opacidade >=.7) + bônus pelo maior trecho contínuo (até 2 s) + leve preferência por cruzar o centro + ruído (desempate aleatório). Custo: poucos ms por lançamento. Mantidas: rotação tangente, curva suave (<12°/passo), cobertura >=60%, alternância A/B/C.
3. **Camada e regra de opacidade**: o foguete agora vive em `#voo` (criado em `start()`, fixo, `z-index:6`, `pointer-events:none`): acima de `#page` (5), abaixo do envelope (50), `#orbes` volta a ter só os planetas. Opacidade pré-calculada por amostra (96 amostras + 1 de folga): .95 em área livre, .25 sobre blocos de texto (BLOQ), 0 sobre `#benjamin`/`#um`/botões/RSVP/`summary` (folga maior de 0,6×tamanho). O rastro vai junto (está dentro do elemento). Nenhuma interação é bloqueada (camada sem pointer-events; teste de toque existente passa). Sem `data-aberto` (envelope) não há blocos: opacidade plena. O tempo é redistribuído (easing `linear`; offsets de keyframe por amostra): devagar nos trechos livres, rápido sobre blocos/fora da tela, suavizado (ainda 6,5–7 s por voo). Durante o voo, a rolagem recalcula só a opacidade.
4. **Medição (390×844 e 360×800, scroll topo/meio/fim, A/B/C = 18 voos, keyframes reais)**: fração visível (tempo dentro da tela com opacidade >=.7) média ≈ 0,56 (min 0,21 em C ao fim da página; B ≈ 0,4–0,87); maior trecho contínuo visível >= 1,37 s em todos os voos (a maioria 2–5 s). Os testes exigem média >=45% e trecho >=1,2 s em cada voo, opacidade <=.01 com o centro sobre rosto/botões e <=.26 sobre texto, e há um teste em tempo real do rosto (opacidade <=.05 sobre `#benjamin`).
Testes novos/alterados: variantes (forma, cobertura, extremos, rotação, suavidade, determinismo) em 3 viewports × A/B/C; tamanho; visibilidade mobile; rosto em tempo real; variante muda com o scroll; camada `#voo` z6; sem vazamento (`#voo` vazio).
Capturas: substituídas por 11 JPEG (qualidade 70, 576 KB no total) em `reports/polish/foguetes/`, congeladas no ponto mais central do trecho visível: mobile aberto 390×844 (A topo, B meio, A fim, C meio, C topo) e 360×800 (B topo, C meio), envelope 390 (A) e 1440 (B), desktop aberto 1440 (A topo, B meio). Verificadas com Read: nas 4 mobile abertas conferidas (A topo, B meio, A fim, C meio) o foguete é claramente visível, inteiro, com rastro.
Limitações atualizadas: em celular no meio/fim da página a fração visível fica perto do limite (C ao fim ≈ 20–35%); o foguete "mergulha" depressa por trás/sobre blocos e passeia nos vãos. Sem WebKit/Firefox.
