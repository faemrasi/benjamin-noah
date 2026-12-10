# Refinamento artístico — Convite Benjamin Noah (design aprovado)

Fonte: brief "Refinamento final da direção artística" (10/12/2026). Escopo aprovado pelo usuário; decisões técnicas reversíveis delegadas.
Princípio: **simplificar a navegação, não a direção artística.** Estrutura da v2 intacta (envelope → volta ao Sol → Benjamin → festa); a riqueza da v1 volta como camada de acabamento.

## Equilíbrio v1 × v2 (o que cada versão ensinou)
- v1 tinha: nebulosas com deriva, planetas com bandas e giro, estrelas em 4 cores + cadentes, parallax por variável CSS, foguete SVG, número 1 com brilho, nome com contorno azul. Pesada por ser 7 capítulos + HUD + sons + animação em tudo.
- v2 tem: estrutura limpa, mas céu quase vazio (40 pontos), 2 círculos como planetas, nome sem profundidade.
- v3 = estrutura v2 + arte v1 reorganizada em **camadas que nunca disputam atenção**: o que se move é só o fundo, as laterais e o Benjamin; textos e botões ficam parados.

## Metas
1. Céu em 5 camadas: nebulosas · estrelas distantes · estrelas médias com cintilação · estrelas grandes douradas de 4 pontas · poeira cósmica.
2. 3 planetas com luz, textura e profundidade (gigante azul com bandas, planeta anelado violeta, lua dourada com crateras), nas laterais.
3. Foguetes ocasionais (v1 reaproveitado) com rastro suave, trajetórias variadas, só em faixas laterais, atrás do conteúdo, sem eventos de ponteiro; não lançam se a faixa colide com texto/botão/imagem importante.
4. Estrelas cadentes ocasionais na parte alta da tela.
5. Parallax discreto (planetas e camadas de estrelas), sem listeners custosos: um único `scroll` passivo + rAF.
6. Volta ao Sol: Sol com coroa e brilho, Terra com atmosfera/terminador, rastro dourado em dois traços, marcos de mês elegantes, contador em destaque, celebração em 365 dias e revelação dourada de "Minha primeira volta ao Sol".
7. Benjamin: arte original intacta; luz cósmica, estrelas douradas, 2 planetas pequenos que flutuam em fases diferentes, número 1 premium (bisel, brilho ocasional).
8. Tipografia: nome em degradê dourado com extrusão 3D e contorno; faixa "1 aninho"; título "Prepare-se para uma aventura espacial!"; destaques dourados em palavras-chave; ornamentos de 4 pontas junto aos títulos.
9. Informações/botões: mesmo layout, novo acabamento (superfícies de vidro azul, filete dourado, ícones em medalhão, botão principal em ouro com brilho).

## Não-metas / anti-metas
Voltar a capítulos, escotilha, HUD, sons de efeito; mexer no texto/dados do evento; tocar na arte do Benjamin; efeitos que cansem ou atrapalhem a leitura; quebrar o convite da Maria Cecília.

## Orçamento de movimento
Contínuo: cintilação (canvas), flutuação do Benjamin e dos 2 planetinhas, deriva lenta das nebulosas, giro lento da textura dos planetas. Ocasional: foguete (≈ a cada 14–26 s), cadente (≈ 9–16 s), brilho do 1 (≈ 6 s). Uma vez: órbita, celebração, revelação da frase.

## Desempenho e robustez
Quantidades adaptativas (baixo/médio/alto), canvas com sprites pré-renderizados, 30 fps em aparelhos fracos, pausa total com aba oculta, `prefers-reduced-motion` = céu estático (sem foguete/cadente/parallax/celebração), `pointer-events:none` em todas as camadas decorativas, sem `backdrop-filter`, animações só em transform/opacity (exceção: rastro SVG e desfoque único da frase).

## Calls do construtor (minhas, reversíveis)
- Foguetes via Web Animations API (`el.animate`); sem suporte → não lança (convite segue completo).
- Frase "Prepare-se para uma aventura espacial!" vira o título da seção da festa; "Venha celebrar com a gente!" passa a subtítulo curto (+1 frase pedida, nada removido).
- Faixa "1 aninho" sob o nome; "Nosso universo…" segue como fecho (sem repetir em outro lugar).
- O texto do nome ganha `data-t` para a extrusão (o h1 continua "Benjamin Noah").
- Homologação: pacote local + prévia privada; **nada é mesclado em `main` nem publicado** sem autorização.
