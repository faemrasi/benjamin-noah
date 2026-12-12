# Convite Benjamin Noah — 1 aninho

Convite interativo estático (HTML + CSS + JS, sem build) publicado no GitHub Pages:
https://faemrasi.github.io/benjamin-noah/

## Estrutura

```
index.html            marcação única (envelope #intro, #fundo/#sky/#orbes/#voo, #page)
css/tokens.css        design tokens (paleta, tipografia, espaçamentos)
css/*.css             envelope, cenas, espaço (céu/planetas/foguete), presentes
js/config.js         ÚNICA fonte dos dados: BN.EVENTO (evento) e BN.PRESENTES (presentes)
js/space.js          céu compartilhado: canvas de estrelas, paralaxe, foguetes, cadentes
js/envelope.js       abertura (~2 s), partículas, Pular/Esc
js/orbit.js          primeira volta ao Sol (365 dias) — aprovada, não alterar
js/presentes.js      renderiza o accordion a partir de BN.PRESENTES
tests/               Playwright + pytest (Chromium)
reports/             capturas e relatórios de revisão (evidências)
```

Camadas (z-index): `#fundo` 0 → `canvas#sky` 1 → `#orbes` 2 (planetas) → `#page` 5 → `#voo` 6 (foguete) → `#intro` 50 (envelope, fundo transparente: o mesmo céu aparece na abertura e na página). Todas as camadas decorativas usam `pointer-events:none`.

## Design System

Paleta: `#060D29` azul espacial · `#10265C` azul profundo · `#2465CE` azul orbital · `#FFC83D` dourado · `#FFF5DC` branco lunar · `#8064C8` violeta cósmico. Fontes: Fredoka (títulos), Nunito (texto), Orbitron só na contagem. O nome é uma arte SVG em camadas dentro do `<h1>` (texto real + `aria-label`).

## Linguagem de movimento

Só `transform` e `opacity` (exceções aprovadas: `revela`/`brilha`). O envelope nunca se move; o movimento vem do universo (estrelas, nebulosas, foguete, cadentes) e do brilho do selo BN. `prefers-reduced-motion`: estado final, sem foguete, cadentes, partículas nem brilhos animados.

## Sistema de partículas e desempenho

Três níveis adaptativos (aparelho fraco / celular / ≥768 px) definem estrelas, poeira e taxa de quadros. Um único loop `requestAnimationFrame` do céu; pausa com a aba oculta (retoma ao voltar); redesenho estático com movimento reduzido.

## Foguetes — trajetórias

`BN.Espaco.foguete({traj:'A'|'B'|'C'})`, calculadas a partir do viewport real:
- **A** diagonal ascendente: embaixo-esquerda → alto-direita.
- **B** travessia horizontal esquerda → direita, inclinação suave e pequenas variações de altitude.
- **C** entra pela lateral direita e sobe até o alto-esquerdo.

Cada voo dura 4–7 s, intervalo de 8–15 s contado do fim do voo, um por vez, rotação tangente à trajetória, rastro dourado. A cada lançamento são avaliadas poucas variantes (≤24; ≤12 em aparelho fraco) e voa a de maior visibilidade. Opacidade: ≈.95 em áreas livres, ≈.35 sobre blocos de texto, 0 sobre o Benjamin, botões e RSVP. Se nenhuma variante for visível (≥30%), o lançamento é adiado (ex.: fim da página no celular). `BN.Espaco.trajetoria(nome)` e `BN.Espaco.ultimoVoo()` existem para testes determinísticos.

## Envelope

Fundo transparente sobre o céu compartilhado; planeta parcialmente visível, nebulosa, estrelas e foguete ocasional. Selo BN metálico com pulso discreto e feedback ao toque. Sequência de abertura ≈2 s (selo → brilho → aba → carta → partículas → volta ao Sol). “Pular” e `Esc` preservados. Se o céu falhar, o convite abre mesmo assim.

## Sugestões de presentes

`<details class="presentes">` entre os botões de local/agenda e a mensagem final, **fechado por padrão**. Todo o conteúdo vem de `BN.PRESENTES` em `js/config.js`:
- trocar tamanhos de roupa/calçado: editar `tamanho.chips` das categorias “Roupinhas” e “Calçados” (`categorias` em `BN.PRESENTES`);
- adicionar/remover sugestões: editar `itens` da categoria;
- nova categoria: acrescentar objeto em `categorias` com `id`, `icone`, `nome`, `tamanho` (opcional: `rotulo` + `chips`), `itens`;
- textos de abertura/fechamento: `titulo`, `subtitulo`, `tituloAberto`, `intro`, `fim`.
Não há preços, links de compra, reservas nem identificação. Sem JS a seção fica oculta (é opcional).

## Dados do evento

Somente em `js/config.js` (`BN.EVENTO`): data/hora, local, endereço, prazo do RSVP, WhatsApp e mensagem, link do Maps, evento da agenda. Alterações exigem autorização do responsável.

## Executar localmente

```
python3 -m http.server 8000      # na pasta PAI do repositório
# abrir http://localhost:8000/benjamin-noah/
```

## Testes

```
pip install pytest playwright && playwright install chromium
python3 -m pytest tests -q                  # suíte completa (~8 min)
python3 -m pytest tests/test_presentes.py -q # um arquivo
```
Apenas Chromium é exercitado. WebKit/Firefox e o navegador interno do WhatsApp **não** foram testados.

## Publicação (GitHub Pages) e rollback

Publicação: PR → checks → merge em `main` → Pages republica a raiz. Validar o endereço oficial em sessão limpa (aba anônima).

Rollback: a última versão estável anterior ao polimento é o commit `d3a5512` (tag `estavel-v3`):
```
git revert -m 1 <commit-do-merge>      # preferido: preserva o histórico
# ou, se necessário:
git restore --source=estavel-v3 --staged --worktree :/ && git commit -m "rollback para estavel-v3" && git push origin main
```
Nunca use force push.
