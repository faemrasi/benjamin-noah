# Simplificação — Convite Benjamin Noah (v2)

Princípio: menos elementos, mais significado. Design: `docs/superpowers/specs/2026-12-10-simplificacao-design.md` · Plano: `docs/superpowers/plans/2026-12-10-simplificacao-plan.md`.

## Quatro momentos
1. **Envelope** azul com textura de papel, filete dourado, selo de cera BN, poucas estrelas, "Toque para abrir seu convite"; abre em ≈2 s; "Pular" e Esc.
2. **Primeira volta ao Sol** no topo: a Terra dá a volta sozinha em ≈10 s, rastro dourado, 12 meses acendendo em sincronia, contador de dias até 365 e "Minha primeira volta ao Sol" ao final. Não depende da rolagem nem a bloqueia.
3. **Benjamin**: nome, arte original intacta com o 1 dourado, flutuação suave e a mensagem do aniversário.
4. **Festa**: data, horário, local e endereço num bloco só; contagem compacta; "Confirmar presença" em destaque; "Como chegar" e "Salvar na agenda" como secundários; prazo e aviso pós-prazo; despedida curta.

## Removido
Escotilha, 7 capítulos e seus rótulos, "MISSÃO BN-01", painel de controle, cartão com código de barras, foguete, estrelas cadentes, parallax, revelações na rolagem, brilho do 1, halos pulsantes, efeitos sonoros e "Rever abertura". Orbitron ficou só nos números da contagem.

## Números (comparativo em `reports/comparativo/`)
| | v1 Missão | v2 Simples |
|---|---|---|
| Altura da página no celular 390×844 | ≈5 telas (6,5 com animação) | 1,9 tela |
| HTML+CSS+JS | ≈100 KB | 49 KB |
| Animações contínuas | 10+ | 4 (envelope, órbita, flutuação, estrelas) |
| Estrelas no celular | 60 + cadentes | 40 |

## 5 rodadas de revisão
1. **Direção artística/hierarquia:** ícone de música ambíguo → nota dupla; planeta cobria os meses → reposicionado; "0 meses" → "mês 1…12"; envelope pequeno no desktop → maior; CEP quebrando linha → não quebra mais.
2. **Funcionalidades:** leitura do código de envelope/órbita/som; duplo toque, pular no meio da abertura, Esc, aba oculta (órbita pausa e retoma), prazo, relógio falso antes/no dia/depois; cliques no WhatsApp interceptados (nada enviado).
3. **Responsividade:** 6 tamanhos + 320×568, 360×640 e paisagem (844×390, 667×375); sem rolagem lateral; envelope e botões sempre visíveis.
4. **Acessibilidade:** contraste AA, um h1 e ordem de títulos, foco vai para a página ao abrir, teclado alcança todos os botões, alvos ≥ 44 px, zoom 200 %, movimento reduzido mostra a volta completa sem animar, órbita com descrição.
5. **Desempenho e publicação:** CPU 4–6× mais lenta (abre e conclui a órbita sem erros, ≥ 30 fps), sem crescimento do DOM, console limpo, 3G lento, links/arquivos com caixa exata, sem restos de desenvolvimento, dados do evento intactos.

Suíte: **90 testes Playwright/pytest passando.**

## Pendências
- WhatsApp 5592991528911 e término às 22h na agenda continuam a confirmar.
- Não testado em iPhone/Safari nem no navegador do WhatsApp real (só Chromium).
- A imagem de prévia mudou de nome (`og-benjamin-v2.jpg`) para o WhatsApp não usar a antiga em cache; a confirmação só vem ao enviar o link.
