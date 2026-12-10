# Convite do Benjamin — Missão BN-01 — Plano de implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans (inline) to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax.

**Goal:** Entregar localmente, na branch `feat/missao-bn-01`, o convite espacial imersivo do Benjamin Noah (escotilha 3D, 7 capítulos, órbita na rolagem, som opcional), sem publicar.

**Architecture:** Site estático (opção B): `index.html` com todo o conteúdo + `css/*.css` + `js/*.js` clássicos (`defer`, namespace `window.BN`) + `assets/`. Dados em `js/config.js`; tokens em `css/tokens.css`. Só transform/opacity animam.

**Tech Stack:** HTML/CSS/JS puros; Web Audio; Playwright (Chromium) + pytest 9; Pillow e OpenCV (QR) para assets. Sem rede: pip/npm bloqueados, fontes Google stubadas nos testes.

**Spec:** `docs/superpowers/specs/2026-12-09-convite-benjamin-design.md`

## Global Constraints
- Não fazer merge nem publicar (GitHub Pages) sem autorização expressa; não dar push de nada.
- Não alterar dados do evento (tabela do spec §4); WhatsApp = `5592991528911`; fim da agenda = 240 min, marcado `/* PENDENTE VALIDAÇÃO */`.
- Não enviar mensagens reais de WhatsApp nos testes (interceptar navegação para `wa.me`).
- Não alterar a arte do Benjamin (sem filtros; alpha exato); resolução máxima disponível (1285×1224).
- Paleta: #060D29, #10265C, #2465CE, #FFC83D, #FFF5DC, #8064C8; derivados #FFE08A, #B8801A, #7FA6E8 marcados como derivados.
- Fontes: Fredoka (nome), Orbitron (HUD/números), Nunito (textos); máx. 3 famílias.
- Textos de interface exatamente como no briefing (spec §8–9).
- Som desligado por padrão; nunca automático; preferência `bn.som`.
- URLs absolutas de compartilhamento com base `https://faemrasi.github.io/benjamin-noah/`; `og-benjamin.jpg` na raiz, baseline, < 300 KB, sem query string.
- Sem rolagem horizontal em 360×800, 390×844, 430×932, 768×1024, 1440×900, 1920×1080; console sem erros.
- Conteúdo essencial legível sem JS/animação/áudio; rede de segurança `.safe` após 7 s.
- Commits: terminar mensagem com `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>` e `Claude-Session: https://claude.ai/code/session_015LSVVQF5xkVw5Zq3CMs5nU`.

## Review Focus
1. Visitante recorrente: `bn.visto` presente → abertura curta, sem travar; `#abertura` força a completa; `localStorage` bloqueado (modo privado) não quebra.
2. Contagem no limite: exatamente 18:00:00 (−4), 23:59:59 do dia, 00:00 do dia seguinte; nunca negativa; aba oculta/voltando.
3. Prazo RSVP: 12/01/2027 23:59:59 vs 00:00 de 13/01 (UTC-4), inclusive com relógio do aparelho em outro fuso.
4. Rede lenta/imagem do Benjamin falha: abertura não trava (espera ≤ 3,5 s) e página segue completa.
5. Som: AudioContext suspenso/bloqueado (iOS), aba oculta, preferência "ligado" sem gesto → nada toca sozinho.

---

### Task 1: Andaime, tokens, arte e infraestrutura de testes
**Files:** Create `css/tokens.css`, `css/base.css`, `index.html` (esqueleto com conteúdo estático completo dos 7 capítulos e abertura, sem estilos finais), `build/assets.py`, `assets/benjamin.webp`, `tests/conftest.py`, `tests/test_static.py`; Modify (remove) `og.jpg`.
**Interfaces:** Produces: variáveis CSS `--c-fundo --c-superficie --c-orbital --c-ouro --c-lunar --c-violeta --c-ouro-claro --c-ouro-escuro --c-aco`, `--f-nome --f-tech --f-texto`, `--ease-suave`, `--t-curto/--t-medio/--t-longo`; fixtures `site_url`, `make_page(w,h,**kw)`, `viewports`; função `build/assets.py::make_benjamin() -> int` (bytes); ids do HTML usados nas tasks seguintes: `#intro #hatch #btn-iniciar #pular #som #page #cap1..#cap7 #count #wa #map #cal #prazo #orbita #um #nome`.
- [ ] Step 1: escrever `tests/test_static.py` com `test_tokens_match_brief` (os 6 hex + 3 derivados em `tokens.css`), `test_three_font_families_max` (regex em `--f-*`), `test_html_has_all_chapter_copy` (cada texto do briefing presente no HTML estático, incluindo "TRANSMISSÃO ESPECIAL", "MISSÃO BN-01", "INICIAR MISSÃO", "Há quase um ano, uma pequena estrela chegou…", "Nos encontramos nessa missão inesquecível!"), `test_benjamin_webp_faithful` (alpha idêntico ao PNG original; PSNR ≥ 38 dB no RGB onde alpha>0; tamanho 1285×1224 ou redimensionado ≤ 1285 de largura mantendo proporção), `test_old_og_removed`.
- [ ] Step 2: rodar `python3 -m pytest tests/test_static.py -q` — Expected: FAIL (arquivos ausentes).
- [ ] Step 3: criar `tokens.css`/`base.css`/`index.html`/`conftest.py` (copiar o padrão do convite da Cecília: servidor em `ROOT.parent`, stub de Google Fonts, timeout 5 s) e `make_benjamin()` (WebP q90, `alpha_quality=100`, `method=6`, a partir de `assets/benjamin-original.png`); `git rm og.jpg`.
- [ ] Step 4: rodar de novo — Expected: PASS. Se `benjamin.webp` > 350 KB, reduzir q até PSNR ≥ 38.
- [ ] Step 5: commit `feat: andaime, tokens e arte oficial`.

### Task 2: Dados, links e contagem
**Files:** Create `js/config.js`, `js/util.js`, `js/links.js`, `js/countdown.js`, `tests/test_data.py`.
**Interfaces:** Produces `BN.EVENTO{nome,inicio,duracaoMin,local,endereco,mapsUrl,whatsapp,mensagemWa,prazoRsvp}`; `BN.links.build(e)->{wa,maps,cal}`; `BN.Contagem.calc(now:Date,alvo:Date)->{d,h,m,s,estado:'antes'|'hoje'|'passou'}`; `BN.Contagem.render(el,alvo)->resultado`; `BN.Contagem.start()`; `BN.Prazo.encerrado(now:Date)->boolean` (true após 2027-01-12T23:59:59-04:00); `BN.store.get/set(chave,valor)` (try/catch); `BN.reduce:boolean`; `BN.perf.baixo:boolean`.
- [ ] Step 1: `test_data.py`: `test_evento_values_unchanged` (início, endereço, mapsUrl oficial, whatsapp `5592991528911`, duracaoMin 240 e comentário PENDENTE no config); `test_wa_link_encodes_message_and_number`; `test_cal_link_boa_vista` (ctz, datas 20270122T180000/20270122T220000, location); `test_static_hrefs_match_js_hrefs`; `test_contagem_estados` (via `window.BN.Contagem.calc` com datas: 22/01 17:59:59 → antes d0 h0 m0 s1; 18:00:00 → hoje zeros; 23:59:59 → hoje; 23/01 00:00 → passou; nunca negativo); `test_prazo_limites` (12/01 23:59:59-04 → não encerrado; 13/01 00:00:00-04 → encerrado; independente do fuso do navegador, rodar com `timezone_id` Tokyo e Los_Angeles); `test_store_works_when_localstorage_throws`.
- [ ] Step 2: rodar — Expected: FAIL. Step 3: implementar (UTC-4 fixo: offset 4 h; `hoje` = dia local da festa). Step 4: rodar — Expected: PASS. Step 5: commit.

### Task 3: Camada espacial (fundo, parallax, estrelas cadentes, revelar)
**Files:** Create `css/space.css`, `js/space.js`, `js/reveal.js`, `tests/test_space.py`.
**Interfaces:** Produces `BN.Espaco.start()/stop()/n` (n=0 se reduce; 24/60/110 estrelas canvas por perf: baixo/mobile/≥768); `BN.Revelar.init()` (`.rv`/`.bloom` ganham `.rv--in`; sem IntersectionObserver mostra tudo).
- [ ] Step 1: testes: `test_no_horizontal_scroll_all_viewports` (6 viewports, após abertura forçada), `test_reduced_motion_no_particles` (emulate reduced → `BN.Espaco.n===0` e `animationName==='none'` nos planetas), `test_low_end_fewer_particles` (hardwareConcurrency=2 via init script), `test_pauses_when_hidden`, `test_planets_rotate_transform_only` (animações de planetas usam apenas `transform`), `test_reveal_fallback_without_io`.
- [ ] Step 2: FAIL. Step 3: implementar fundo (3 camadas de estrelas, 2 nebulosas, 2 planetas CSS com terminador de luz, estrelas cadentes a cada 9–16 s, no máx. 1 por vez). Step 4: PASS. Step 5: commit.

### Task 4: Escotilha 3D (estado inicial)
**Files:** Create `css/hatch.css`; Modify `index.html` (markup da escotilha); Test `tests/test_hatch_static.py`.
**Interfaces:** Produces markup: `#intro[role=dialog]` > `#hatch` com `.anel.a1..a3`, `.led×8`, `.porta` com 6 `.lamina`, `.vidro`, `.bn`, textos, `#btn-iniciar`, `#pular`, `#som` (aria-pressed); classes de estado `s-leds s-trinco s-iris s-luz s-camera` consumidas pela Task 5.
- [ ] Step 1: testes: `test_hatch_texts_and_controls_visible` (TRANSMISSÃO ESPECIAL, MISSÃO BN-01, frase, INICIAR MISSÃO, Pular, som desligado `aria-pressed=false`), `test_hatch_has_depth_layers` (≥ 3 anéis com `background-image` contendo `conic-gradient`; ≥ 8 LEDs; ≥ 6 lâminas; sombras `box-shadow` multicamada em ≥ 3 elementos), `test_touch_targets_48px` (INICIAR, Pular, som), `test_hatch_fits_viewports` (sem corte nos 6 viewports; botão dentro da viewport), `test_focus_visible_on_buttons`, `test_page_hidden_from_at_while_intro` (`#page[aria-hidden=true]`).
- [ ] Step 2: FAIL. Step 3: implementar a escotilha 3D (anéis em `conic-gradient` com chanfros por sombras internas/externas, rebites, parafusos, aro de vedação, vidro com reflexo, monograma BN dourado; íris de 6 lâminas com `clip-path`; leve `perspective`). Step 4: PASS + captura `reports/depois/abertura-*.png`. Step 5: commit.

### Task 5: Sequência de abertura
**Files:** Create `js/hatch.js`, `js/main.js`; Test `tests/test_hatch_flow.py`.
**Interfaces:** Consumes `BN.store`, `BN.reduce`, `BN.Revelar`, `BN.Espaco`, `BN.Som` (opcional, Task 8). Produces `BN.Abertura.open()/skip()/replay()` e `body[data-aberto]`; chave `bn.visto='1'`.
- [ ] Step 1: testes: `test_full_sequence_about_5s` (classes `s-leds→s-camera` em ordem; `data-aberto` entre 4,2 e 6,2 s; `#nome` visível ao final), `test_skip_immediate` (≤ 0,6 s após clicar Pular, mesmo no meio da sequência), `test_returning_visitor_short` (com `bn.visto` ⇒ abertura ≤ 1,6 s sem clique e botão "Rever abertura" presente), `test_hash_abertura_forces_full` (`#abertura` com `bn.visto` ⇒ escotilha completa), `test_localstorage_blocked_still_opens`, `test_reduced_motion_direct_swap` (≤ 0,8 s), `test_waits_for_image_max_3500` (rota que atrasa `benjamin.webp` 10 s ⇒ abre em ≤ 4,5 s), `test_safety_net_without_js` (script bloqueado ⇒ após 7,2 s tudo visível e rolável), `test_no_console_errors`.
- [ ] Step 2: FAIL. Step 3: implementar `BN.Abertura` (timers cancelados no pulo; `finish()` espera a imagem até 3,5 s; marca `bn.visto` ao concluir) e `main.js` (compõe módulos; ligações de links). Step 4: PASS + capturas por etapa (`abertura-leds`, `-iris`, `-camera`, `-nome` × 390×844 e 1440×900). Step 5: commit.

### Task 6: Capítulo 1 e número 1 dourado
**Files:** Modify `css/scenes.css` (criar), `index.html`; Test `tests/test_cap1.py`.
**Interfaces:** Produces `#um` (SVG com id de gradientes `gOuro`, `gOuroBorda`, camadas `use.ext`), `#benjamin` img, `.halo`.
- [ ] Step 1: testes: `test_benjamin_img_intact` (src `assets/benjamin.webp`, nenhum `filter`/`mix-blend-mode`/`opacity<1` aplicado ao `<img>` ou ancestrais diretos, `naturalWidth ≥ 1200`), `test_gold_one_is_3d` (≥ 6 camadas de extrusão, gradiente com ≥ 4 stops, borda em gradiente, animação de brilho só `transform`), `test_floating_animation_gravity_zero` (animação `transform` com translateY e rotate; duração ≥ 5 s), `test_chapter1_copy_and_contrast` (3 textos; contraste ≥ 4.5), `test_name_uses_fredoka_gold_stroke`.
- [ ] Step 2: FAIL. Step 3: implementar capítulo 1 (halo azul/dourado separado atrás da imagem; 1 dourado: face + extrusão por `<use>` deslocados + bisel + brilho). Step 4: PASS + captura; avaliar na rodada 1 se o 1 está convincente, senão gerar recurso dedicado em `build/make_um.py`. Step 5: commit.

### Task 7: Órbita na rolagem (cap. 2) e capítulos 3–7
**Files:** Create `js/orbit.js`; Modify `css/scenes.css`, `index.html`; Test `tests/test_chapters.py`, `tests/test_orbit.py`.
**Interfaces:** Produces `BN.Orbita.progresso(scrollY,secaoTop,secaoAlt,vh)->0..1`, `BN.Orbita.dia(p)->1..365`, `BN.Orbita.init()`; `#prazo` (aviso discreto) controlado por `BN.Prazo`; `#foguete` (decolagem no cap. 7).
- [ ] Step 1: `test_orbit.py`: `test_progress_math` (p=0→dia 1; p=1→365; clamp), `test_earth_follows_scroll` (rolando 25/50/75/100 % da seção, a posição da Terra gira monotonicamente e `#dia` atualiza), `test_orbit_sticky_section_height`, `test_orbit_only_transform_opacity`, `test_orbit_static_when_reduced` ("365 dias" visível, sem listeners de scroll pesados), `test_orbit_no_jank_on_resize`. `test_chapters.py`: `test_hud_data_exact` (todos os campos do cap. 3 com texto exato), `test_countdown_ui_states` (relógio falso: antes/hoje/passou), `test_rsvp_button_href_and_note` (antes do prazo sem aviso; relógio em 13/01 ⇒ botão ainda funcional e aviso "O prazo regular de confirmação foi encerrado em 12/01/2027." visível e discreto), `test_wa_click_not_sent` (rota intercepta `wa.me`, nada é enviado), `test_maps_official_link`, `test_calendar_link`, `test_rocket_launches_on_scroll`, `test_closing_copy`, `test_essential_info_visible_without_js`.
- [ ] Step 2: FAIL. Step 3: implementar capítulos 2–7 (órbita SVG com Sol, elipse, Terra, 12 marcos, rótulo "DIA n / 365"; HUD com ícones SVG; contagem em Orbitron com troca suave; cartão de embarque; destino; encerramento afetuoso com estrelas que acendem em sequência e foguete). Step 4: PASS + capturas por capítulo. Step 5: commit.

### Task 8: Som (sfx, trilha, preferência)
**Files:** Create `js/audio.js`; Test `tests/test_audio.py`.
**Interfaces:** Produces `BN.Som.estado()->'desligado'|'tocando'|'bloqueado'`, `BN.Som.ligar()->Promise`, `BN.Som.desligar()`, `BN.Som.sfx(nome:'boot'|'trinco'|'bip'|'iris'|'whoosh'|'tap')`, `BN.Som.offline()->Promise<base64 WAV>`; `#som`, `#som-mini` sincronizados (`aria-pressed`, `aria-label`); `localStorage bn.som`.
- [ ] Step 1: testes: `test_default_off_no_audiocontext` (nenhum `AudioContext` criado ao carregar nem ao abrir com som desligado), `test_toggle_on_plays_after_click` (estado `tocando`, `aria-pressed=true`), `test_preference_persists_but_needs_gesture` (recarrega com `bn.som=on` ⇒ estado não toca até 1º toque), `test_blocked_state_when_context_suspended`, `test_stops_when_hidden`, `test_no_clipping_offline_render` (peak ≤ 0,9; centróide espectral 600–4000 Hz; sem NaN; duração ≥ 30 s), `test_sfx_silent_when_off`, `test_controls_accessible`.
- [ ] Step 2: FAIL. Step 3: implementar (cadeia com compressor + reverb; sfx; trilha em Ré maior 4/4 ≈ 96 bpm: pad triangle desafinado, arpejo de celesta com parciais inarmônicas, melodia; agendador com lookahead; `visibilitychange` desliga). Step 4: PASS + `reports/trilha-benjamin.wav` para o usuário ouvir. Step 5: commit.

### Task 9: Compartilhamento, favicon, QR e mensagem
**Files:** Modify `build/assets.py`, `index.html` (head); Create `og-benjamin.jpg`, `assets/favicon.svg`, `assets/qr-cartaz.png`, `assets/mensagem-whatsapp.txt`; Test `tests/test_share.py`.
**Interfaces:** Produces `make_og()`, `make_favicon()`, `make_qr()`, `make_message()`.
- [ ] Step 1: testes: `test_og_meta_complete` (title "Benjamin Noah — Minha Primeira Volta ao Sol", description ≥ 40 chars, `og:image` = `…/benjamin-noah/og-benjamin.jpg`, `og:image:type`, width 1200, height 630, `alt`, `og:url`, canonical, twitter card/image, `theme-color` #060D29, nenhuma `?` na URL da imagem), `test_og_file` (existe na raiz, 1200×630, JPEG baseline [sem marcador `FFC2`], < 300 KB), `test_og_shows_benjamin_and_gold_one` (comparar região central com a arte: correlação), `test_qr_decodes_to_url` (OpenCV decodifica `https://faemrasi.github.io/benjamin-noah/`; legível a 50 % de redução e com borda ≥ 4 módulos), `test_qr_not_on_page`, `test_no_stale_urls` (nada de `/maria-cecilia`, `og.jpg` antigo), `test_favicon_svg`.
- [ ] Step 2: FAIL. Step 3: gerar assets (OG via Playwright com a arte + 1 dourado em 1200×630, `quality=82`, `progressive=False`). Step 4: PASS. Step 5: commit.

### Task 10: Qualidade transversal, revisões e entrega
**Files:** Create `tests/test_a11y.py`, `tests/test_perf.py`, `tests/test_visual.py`, `reports/relatorio.md`, `reports/decisoes.md`, `entrega/convite-benjamin.zip`.
- [ ] Step 1: testes: `test_contrast_aa_text_tokens`, `test_all_images_have_alt_or_aria_hidden`, `test_landmarks_and_heading_order`, `test_keyboard_flow_hatch_to_page`, `test_html_weight` (HTML+CSS+JS ≤ 160 KB; `benjamin.webp` ≤ 350 KB; total inicial ≤ 700 KB), `test_slow_3g_reveals_within_6s`, `test_console_clean_all_viewports`, `test_screenshots_all_stages` (gera capturas "depois" por etapa × 6 viewports).
- [ ] Step 2: rodar a suíte inteira `python3 -m pytest tests -q` — corrigir regressões.
- [ ] Step 3: **Rodada 1 (artística):** inspecionar capturas (escotilha, 1 dourado, composição, tipografia, motion); registrar achados e corrigir; gerar comparativos antes/depois.
- [ ] Step 4: **Rodada 2 (técnica):** funcionalidades, responsividade, a11y, desempenho, estabilidade; corrigir.
- [ ] Step 5: relatórios, zip (index.html, css, js, assets sem o PNG original, og-benjamin.jpg), commit final. Sem push/merge.
