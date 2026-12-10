# Refinamento final — Convite Benjamin Noah (v3)

Branch: `feat/refinamento` (a partir de `main` 7300b85). **Nada foi mesclado nem publicado.**

## O que mudou
- Estrutura da v2 mantida (envelope, volta ao Sol automática, 12 meses/365 dias, Benjamin, evento, contagem, RSVP, Maps, agenda, trilha opcional). Sem 7 capítulos, sem eclosão, sem painel.
- Céu em camadas (canvas): estrelas distantes, médias cintilantes, grandes douradas de 4 pontas nas bordas, poeira, paralaxe discreta.
- Nebulosas suaves, 3 planetas com luz/textura/anéis nas laterais.
- Foguetes (trajetória curva, rastro luminoso, intervalos naturais, só em faixas livres, um por vez) e estrelas cadentes ocasionais.
- Nome "Benjamin Noah" em dourado 3D (gradiente, contorno, extrusão, brilho) com protagonismo; selo "1 aninho".
- Órbita: Sol com raios e halo, Terra com atmosfera/continentes/sombra voltada ao Sol, rastro dourado, marcadores de mês, contador "DIAS" em destaque, celebração em 365 e revelação de "Minha primeira volta ao Sol".
- Benjamin: arte original intacta; luz cósmica, estrelas, 2 planetas pequenos, flutuação, "1" dourado.
- Info/botões: mesmo layout compacto, só acabamento (medalhões, bordas, superfícies, brilho no RSVP).
- Frases destacadas distribuídas sem repetição.

## Dados do evento
Inalterados (`js/config.js`).

## Testes
- Suíte completa: **120 passaram** (Chromium/Playwright), incluindo movimento, pausa com aba oculta, reduced-motion, CPU fraca, vazamento de DOM, foguetes sem colisão com conteúdo, botões não cobertos, ausência de WAAPI/canvas.
- Altura da página: 390×844 = 2,1 telas (v2: 1,9; v1: ≈5,0).
- Nenhuma mensagem real de RSVP foi enviada.

## Capturas
`reports/comparativo/`: `v1-*`, `v2-*`, `v3-*`, `lado-a-lado-390.jpg`, `lado-a-lado-1440.jpg`, `v3-com-movimento-*`.

## Limites
Não testado: iOS/Safari, aparelhos reais, navegador interno do WhatsApp, fontes reais (Fredoka/Nunito/Orbitron stubadas no sandbox), GPU real.
Honestidade de processo: testes de espaço escritos junto com o código; os de órbita/tipografia, depois da implementação.

## Pendências de confirmação
Número de WhatsApp do RSVP; horário de término (22h) usado na agenda.
