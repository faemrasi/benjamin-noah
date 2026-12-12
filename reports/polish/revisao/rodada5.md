# Revisão independente — Rodada 5 (gate final de publicação)

**Revisor:** Code Reviewer independente final (somente leitura no código-fonte)
**Data:** 12/12/2026
**Branch:** `feat/benjamin-final-polish`. O pedido citava o HEAD `4cd3c42`; durante a revisão entrou `cc687b0` (só `README.md`, +87 linhas), que também foi revisado. **Commit revisado: `cc687b0`.**
**Base publicada / rollback:** `d3a5512` (= `origin/main` = `main` local; commit de merge; tag local `estavel-v3` → `d3a5512`)

## 1. Objetivo

Decidir se a branch pode ir para produção (GitHub Pages `https://faemrasi.github.io/benjamin-noah/`). Para isso, confirmar com execução real:

- que os dados do evento e os links estão idênticos à base;
- que nada corrigido nas rodadas 1–4 voltou;
- metadados, caminhos de recursos, `.nojekyll`/404, configuração do Pages e rollback;
- as três queixas originais (foguete, nome, envelope) e a seção de presentes, com capturas lado a lado base × HEAD.

## 2. Arquivos analisados

- **Diff completo `d3a5512..cc687b0`:** 191 arquivos. Fora de `reports/` e `docs/`, ficam 17:
  - CSS: `css/envelope.css`, `css/presentes.css` (novo), `css/scenes.css`, `css/space.css`
  - Página e dados: `index.html`, `js/config.js`
  - JS: `js/envelope.js`, `js/presentes.js` (novo), `js/space.js`
  - Testes: `tests/test_envelope.py`, `test_layout.py`, `test_nome.py` (novo), `test_presentes.py` (novo), `test_space.py`, `test_static.py`
  - Outros: `README.md` (novo), `entrega/convite-benjamin-v3.zip` (novo, ver R5-02)
- **Sem alteração (confirmado com `git diff --quiet`):** `js/orbit.js`, `js/countdown.js`, `js/links.js`, `js/main.js`, `js/audio.js`, `js/util.js`, `assets/*`, `og-benjamin-v2.jpg`, `.nojekyll`.
- **`/home/claude/convite-cecilia`:** nenhum arquivo dele está no diff. Esse repositório tem uma modificação não commitada em `entrega/convite-cecilia.zip`, mas com data de 09/12 23:17, anterior ao polimento (11/12). Nada foi tocado por este trabalho.
- **Código relido para checar regressões (5+ correções):**
  - R2-01: `bloqueios()` evita o envelope (`space.js:122-127`)
  - R2-02: `MIN_VIS` (`space.js:198`)
  - R3-01: `espaco()` com try/catch (`envelope.js:9,51,83`)
  - R3-03: `visibilitychange` (`space.js:250`)
  - R1-04: o `resize` só cancela o voo se a largura mudar (`space.js:251`)
  - R4-01: saída antecipada em `plano()` (`space.js:163-175`)
  - R3-04: `env(safe-area-inset-*)` (`envelope.css:3,61,63`)
  - R3-02: `<main>` sem `aria-hidden` (`index.html:76`)
  - R4-03: `noopener noreferrer`
  - R2-03: `.fx-ab` (`envelope.css:57`)

  Todas presentes e intactas. Os testes de regressão existem: `test_rodada1_*` (3), `test_rodada2_*` (4), `test_rodada3_*` (4), `test_rodada4_*` (1).

## 3. Testes executados

| # | O que foi executado | Resultado |
|---|---|---|
| T1 | `python3 -m pytest tests/test_static.py tests/test_envelope.py tests/test_nome.py tests/test_presentes.py -q` | **55 passed** (130,8 s) |
| T2 | `rodada5/r5_checks.py`: dados/links em tempo de execução base × HEAD, hrefs estáticos, recursos, console, rede, rolagem horizontal, sem JS | ver §8 / `r5_checks.json` |
| T3 | `rodada5/r5_shots.py`: capturas lado a lado + medições do foguete, nome, envelope 15 s, abertura, Pular, presentes | ver §8 / `r5_shots.json` |
| T4 | `rodada5/r5_overlap.py`: cobertura do CORPO do foguete (caixa do SVG) sobre texto, rosto e botões; 120 voos | ver R5-01 / `r5_overlap.json` |

Ambiente dos testes:
- Chromium (Playwright), com stub do Google Fonts.
- `http.server` em `/home/claude`; HEAD em `/benjamin-noah/`, base no worktree `/wt/base/benjamin-noah/`.

## 4. Diff mecânico: dados do evento e links (base × HEAD)

- **`js/config.js`:** o diff é **somente aditivo**, com o novo bloco `BN.PRESENTES` depois do `};` de `BN.EVENTO`. Nenhuma linha de `BN.EVENTO` mudou.
- **`BN.EVENTO` em tempo de execução** (`JSON.stringify`): **idêntico**. Conteúdo:
  - início `2027-01-22T18:00:00-04:00`
  - local `Alcântara's Festas & Eventos`
  - endereço `Av. João Liberato, 610 - Caranã, Boa Vista - RR, 69311-107`
  - Maps `https://maps.app.goo.gl/3s75SvYQvBAu6dHVA?g_st=ac`
  - WhatsApp `5592991528911`
  - mensagem: idêntica
  - prazo `2027-01-12T23:59:59-04:00`
- **`href` estáticos** de `#wa`, `#map` e `#cal` no `index.html` (parse do HTML): `static_href_iguais = true`.
- **`href` depois do JS** (`#wa`, `#map`, `#cal`), `target=_blank`, texto do prazo e bloco `.info` (data/hora/local/CEP): **todos `true`** em `runtime_iguais`.
- **Única mudança nos links:** `rel="noopener"` passou a `rel="noopener noreferrer"` (R4-03). Não afeta destino nem mensagem.
- **Metadados (linhas 1–32 do `index.html`: title, description, canonical, og:*, twitter:*, favicon, preload):** `diff` sem nenhuma diferença em relação à base.

## 5. Publicação: metadados, recursos, Pages, rollback

- **Metadados:**
  - `og:image`, `og:image:secure_url` e `twitter:image` apontam em URL **absoluta** para `https://faemrasi.github.io/benjamin-noah/og-benjamin-v2.jpg`. É o correto para Open Graph.
  - O arquivo existe na raiz: **1200×630**, 88 KB, JPEG. Coincide com `og:image:width/height`.
  - `canonical` e `og:url` = `https://faemrasi.github.io/benjamin-noah/` (com a barra final do subcaminho).
  - O favicon também usa URL absoluta do Pages, e o arquivo `assets/favicon.svg` existe.
- **Recursos:**
  - Todo `src`/`href` local do `index.html` é **relativo** (`css/…`, `js/…`, `assets/benjamin.webp`) e existe no disco. Por isso funciona em `/benjamin-noah/`.
  - O único `url()` "faltante" nos CSS é falso positivo: `url(%23n)` dentro de um SVG `data:` (filtro de ruído do papel).
  - O JS referencia só `assets/benjamin.webp`, que existe.
  - Na execução real: **0 respostas ≥ 400 e 0 requisições com falha** em 7 viewports.
- **`.nojekyll`:** presente e igual à base.
- **404 / workflows / CNAME:** não há `404.html` (o Pages usa a página 404 padrão; aceitável). Não há `.github/workflows` nem `CNAME`. A publicação é por "Deploy from a branch".
- **Configuração do Pages:** não foi possível verificar pela API (`gh api repos/faemrasi/benjamin-noah/pages` → 403 do proxy). O README indica `main` / raiz, e o site publicado hoje corresponde a `origin/main = d3a5512`. **Pendência:** confirmar em Settings → Pages que a fonte é `main` e `/ (root)`.
- **Rollback:**
  - `d3a5512` existe, é ancestral do HEAD e é exatamente `origin/main`.
  - A tag `estavel-v3` → `d3a5512` existe **apenas localmente**: `git ls-remote origin` não lista tags (ver R5-03).

  Comandos exatos de rollback (sem force push):
  ```
  # A) merge do PR com commit de merge (padrão do GitHub):
  git checkout main && git pull
  git revert -m 1 <sha-do-merge-do-PR> && git push origin main
  # B) PR mesclado por squash/rebase, ou caminho genérico que restaura a árvore exata de d3a5512 (inclusive removendo arquivos novos):
  git checkout main && git pull
  git restore --source=d3a5512 --staged --worktree :/
  git commit -m "rollback: volta ao convite estável d3a5512" && git push origin main
  ```
  Depois do push, o Pages republica em cerca de 1–2 min. Validar em aba anônima com `?v=<timestamp>`.

## 6. Problemas encontrados

| ID | Sev. | Problema | Evidência | Causa | Correção sugerida |
|---|---|---|---|---|---|
| R5-01 | **P3** | Em parte do voo, o corpo/rastro do foguete encosta na borda de blocos de texto com opacidade alta. Isso nunca acontece sobre o rosto do Benjamin nem sobre botões: 0 amostras em 120 voos. | `r5_overlap.json` (critério: ≥ 25% da caixa do SVG sobre texto com opacidade ≥ .6):<br>• 390×844: 4% do tempo no topo, 17% no meio<br>• 360×800: até 23% (com 25% de rolagem), 0% no topo<br>• sobreposição máxima de 34% da caixa<br>Recorte `r5-foguete-360x800-meio.jpg`, quadro "head C 50%": o rastro cruza "Prepare-se para uma"; o texto continua legível. | `niveis()` (`space.js:134-141`) testa só o **centro** do foguete, com folga `tam*.2` ≈ 9 px para texto. O foguete tem 44×95 px, mais o rastro. | Usar folga ≈ `hgt/2` para blocos de texto, ou testar 3 pontos do eixo (nariz, centro, cauda). Não bloqueia: é passagem breve e o texto segue legível. |
| R5-02 | **P3** | `entrega/convite-benjamin-v3.zip` (1,97 MB, build antigo da v3) entrou no repositório nesta branch e ficará baixável em `/benjamin-noah/entrega/convite-benjamin-v3.zip`. | `git log d3a5512..HEAD -- entrega/` → `487bc6f` ("fix: rodada 1"), commit sem relação com o zip. `unzip -l`: 23 arquivos (index/css/js/assets da v3). Sem segredos: o conteúdo já é público, inclusive `assets/benjamin-original.png`. | Arquivo não versionado de 10/12 incluído por engano num `git add` amplo. | Antes do merge: `git rm --cached entrega/convite-benjamin-v3.zip` e commit. Ou aceitar, já que o conteúdo já é público. |
| R5-03 | **P3** | A tag de rollback `estavel-v3` não está no remoto. O README a cita como referência de rollback. | `git rev-parse estavel-v3` = `d3a5512`; `git ls-remote origin` mostra só `HEAD` e `refs/heads/*`, nenhuma tag. | Tag criada localmente e não enviada. | `git push origin estavel-v3`, ou usar o SHA `d3a5512` (comandos da §5). |
| R5-04 | **P3** | A alternativa de rollback do README (`git checkout estavel-v3 -- .`) não remove arquivos criados depois da base (`js/presentes.js`, `css/presentes.css`, `README.md`, novos `reports/`). | `README.md`, seção "Publicação e rollback". | `git checkout <rev> -- .` só sobrescreve; não apaga. | Trocar por `git restore --source=d3a5512 --staged --worktree :/` (§5). Sem efeito funcional: o `index.html` da base não referencia esses arquivos. |
| R5-05 | **P3** (info; pré-existente, = R4-05) | Tudo o que está versionado é servido pelo Pages: `reports/` (52 MB), `docs/`, `tests/`, `build/`. Commits e `docs/…plan.md` trazem o trailer `Claude-Session: https://claude.ai/code/session_…`. | `git log --format=%b d3a5512..HEAD` (15 ocorrências); a base já tinha 22. `rodada4.md:124`. | Convenção de commit do plano; o Pages publica a raiz inteira. | Não bloqueia: a URL de sessão exige autenticação e não é segredo; não há tokens nem senhas (grep negativo para `ghp_`, `github_pat`, `AKIA`, `BEGIN … KEY`, `password`). Opcional: no futuro, publicar a partir de uma pasta `site/` ou de um workflow que copie só os arquivos do site. |

Pendências P3 de rodadas anteriores continuam registradas e aceitas: R3-05 (chip de som sobre texto ao rolar, visível em `r5-foguete-390x844-natural.jpg`), R3-06 a R3-10, R2-06 a R2-08, R4-02/04/06/07.

**Contagem desta rodada:** P0 = 0 · P1 = 0 · P2 = 0 · P3 = 5.

## 7. Correções

Rodada somente leitura: nenhuma correção aplicada. As sugestões estão na tabela acima. Nenhuma é pré-requisito de publicação. Recomendo R5-02 e R5-03 antes do merge porque custam um comando cada.

## 8. Evidências

Todos os arquivos estão em `reports/polish/revisao/rodada5/`.

**Foguete (queixa 1)** — `r5-foguete-390x844-topo.jpg`, `r5-foguete-390x844-meio.jpg`, `r5-foguete-360x800-topo.jpg`, `r5-foguete-360x800-meio.jpg`, `r5-foguete-390x844-envelope.jpg`, `r5-foguete-360x800-envelope.jpg` e `r5-foguete-390x844-natural.jpg` (voo natural, sem forçar).

Cada folha tem, na 1ª linha, a base em 30/50/70% do voo e, em seguida, o HEAD com A, B e C. Conferido com Read:
- **Base:** foguete sempre colado à borda (x = −12…+5 ou 362…368 px) e voo de 10 s. Esta é a queixa original.
- **HEAD:**
  - A sobe na diagonal pelo céu;
  - B cruza horizontalmente (x 96→264 em 360 px; 106→284 em 390 px);
  - C entra pela direita e sobe à esquerda (x 366→5).
- **Duração:** 6,5–7,0 s (requisito 4–7 s); `INT_FOG = [8000, 15000]`; um voo por vez (`fogAtivo`).
- **No envelope:** o foguete fica visível no céu acima e abaixo do envelope e passa a opacidade 0 quando cruzaria por trás dele (R2-01 preservado).
- **Rosto e botões:** 0 amostras cobertas (R5-01).

**Nome (queixa 2)** — `r5-nome-390.jpg`, `r5-nome-1440.jpg`.
- Base: dourado opaco/amarronzado.
- HEAD: dourado luminoso com gradiente e bisel, contorno azul espesso, aro azul-claro fino luminoso, extrusão 3D e halo.
- `h1` com texto real "Benjamin Noah" e `aria-label`.
- Largura: 358 px em 390 e 696 px em 1440 (cresce com a tela, R2-05).

**Envelope após 15 s (queixa 3)** — `r5-envelope-15s.jpg`.
- Base: fundo escuro liso.
- HEAD: céu vivo (planetas, estrelas, nebulosa), constelações no papel, selo BN metálico com halo, "Pular" no lugar.
- Envelope **fisicamente estático:** posição `[31, 271, 328, 234]` idêntica 1 s depois, `transform: none`, 0 animações no `#envelope`.
- Abertura medida (clique → `#intro` removido): **2.252 ms**, cerca de 2 s incluindo o fade de 500 ms. **Pular:** 424 ms.

**Presentes (pedido 4)** — `r5-presentes-390x844.jpg`, `r5-presentes-360x800.jpg` (fechada / aberta no topo / meio / fim).
- Fechada por padrão (`open = false`); abre e fecha de novo pelo summary.
- Contém "2 ou 3", "G ou GG" e "17/18 ou superior".
- Sem "R$", 0 links dentro, sem identificação.
- Conteúdo idêntico ao texto oficial em `BN.PRESENTES`.

**Sem JS** — `r5-semjs-390.jpg`.
- Página completa e legível, envelope oculto.
- `#wa` e `#map` com `href` estático correto.
- Árvore de acessibilidade populada (2.064 caracteres).
- Presentes oculta (é opcional).

**Console, rede e rolagem** — `r5_checks.json`. Viewports: 320×640, 360×800, 390×844, 430×932, 768×1024, 1440×900 e 844×390 (paisagem).

Roteiro em cada um: abrir pelo envelope, abrir presentes, rolar a página inteira e lançar um foguete.
- **0 erros ou avisos de console, 0 `pageerror`, 0 falhas de rede.**
- `scrollWidth == clientWidth` em todos: **sem rolagem horizontal**.

**Scripts reprodutíveis:** `r5_checks.py`, `r5_shots.py`, `r5_overlap.py` (argumento: porta do `http.server` servindo `/home/claude`).

## 9. Checklist de publicação

1. [ ] (recomendado) `git rm --cached entrega/convite-benjamin-v3.zip` e commit (R5-02).
2. [ ] `git push origin estavel-v3` (R5-03).
3. [ ] `git push origin feat/benjamin-final-polish` → abrir PR para `main` → conferir o diff (17 arquivos de site/testes, mais reports/docs).
4. [ ] Merge **com commit de merge**, para facilitar `git revert -m 1`. Nunca usar force push.
5. [ ] Settings → Pages: Source = "Deploy from a branch", `main`, `/ (root)`. Aguardar o build do Pages ficar verde.
6. [ ] Validação pós-publicação em aba anônima, no celular, em `https://faemrasi.github.io/benjamin-noah/?v=<ts>`:
   - envelope e céu aparecem; abertura ≈ 2 s; Pular funciona;
   - foguete cruza a tela;
   - nome dourado;
   - presentes fechada → abre;
   - "Confirmar presença" abre o WhatsApp com a mensagem;
   - "Como chegar" abre o Maps oficial;
   - "Salvar na agenda" com 22/01/2027 18:00.
7. [ ] Prévia de compartilhamento: colar o link no WhatsApp e conferir título e imagem OG. Por causa do cache, o WhatsApp pode manter a prévia antiga; a OG não mudou em relação à base.
8. [ ] Se algo falhar: rollback da §5 (A ou B) e revalidar.

## 10. Resultado / veredito

**LIBERADO para publicação.**

Justificativa:
- Não há P0, P1 nem P2.
- Dados do evento, links, mensagem do WhatsApp e metadados estão byte a byte iguais à base, conferido por diff mecânico e em execução.
- Todos os recursos são relativos e existem; 0 erros de console e de rede; sem rolagem horizontal em 7 viewports; a página funciona sem JS.
- `orbit.js`, a contagem, a agenda, a trilha, a arte e `/convite-cecilia` estão intocados.
- As correções das rodadas 1–4 continuam no código e cobertas por teste, e os 55 testes do recorte passam.
- As três queixas originais foram resolvidas, com evidência visual lado a lado.

Pendências não bloqueantes, todas P3:
- R5-02 e R5-03, recomendadas antes do merge;
- R5-01 e R5-04, melhorias;
- R5-05, informativa e pré-existente;
- confirmar a fonte do Pages no painel, já que a API não ficou acessível daqui.

## Tratamento dos achados (coordenador)
- Veredito do revisor: **LIBERADO** (P0=P1=P2=0, P3=5).
- R5-02: zip antigo `entrega/convite-benjamin-v3.zip` removido do repositório. R5-03: tag `estavel-v3` enviada ao remoto. R5-04: comando de rollback do README trocado por `git restore --source=estavel-v3 --staged --worktree :/`.
- R5-01 (corpo/rastro do foguete encostando na borda de texto por ≤23% do voo; texto legível) e R5-05 (Pages publica a raiz; pré-existente): aceitos como P3 documentados.
