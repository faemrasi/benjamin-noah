# Simplificação do convite Benjamin Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans.

**Goal:** Reduzir o convite a quatro momentos (envelope, órbita automática, Benjamin, festa/RSVP) sem perder dados nem funções.
**Architecture:** Mesmo site estático (scripts clássicos `defer`, namespace `BN`). `hatch.js/css` → `envelope.js/css`; `orbit.js` passa a ser temporizado; `scenes.css` reescrito; `space.js` enxuto; `audio.js` sem sfx; `reveal.js` removido.
**Tech Stack:** HTML/CSS/JS puros, Playwright + pytest.
**Spec:** docs/superpowers/specs/2026-12-10-simplificacao-design.md

## Global Constraints
- Dados do evento idênticos (inicio 2027-01-22T18:00:00-04:00, prazo 2027-01-12T23:59:59-04:00, WhatsApp 5592991528911, Maps 3s75SvYQvBAu6dHVA, CEP 69311-107).
- Arte `assets/benjamin.webp` sem filtro/blend/edição.
- Animações só transform/opacity (exceto o rastro da órbita, 1 atributo SVG).
- Nenhuma mensagem real enviada nos testes (rota intercepta wa.me). Convite da Maria Cecília intocado.

## Review Focus
1. Envelope travado (JS falha / imagem lenta) → página deve aparecer.
2. Órbita com aba em segundo plano → não pode "pular" nem travar; termina em 365.
3. Celular pequeno/paisagem → envelope e botões cabem na tela.
4. Após o prazo → botão segue funcionando com aviso discreto.
5. Movimento reduzido → estado final estático e completo.

### Task 1: Testes novos e remoção dos obsoletos
Files: remover tests de escotilha/capítulos/órbita por rolagem; criar `tests/test_envelope.py`, `tests/test_volta.py`, `tests/test_layout.py`; adaptar `test_static.py`, `test_audio.py`, `test_a11y.py`, `test_perf.py`, `test_share.py`, `test_space.py`, `test_review_*`.
- [ ] RED: rodar e ver falhar.
### Task 2: Envelope (`css/envelope.css`, `js/envelope.js`, markup `#intro`)
Produces `BN.Abertura {open, skip}`; `body[data-aberto]`; evento `bn:aberto`.
### Task 3: Órbita automática (`js/orbit.js`)
Produces `BN.Orbita {dia(p), meses(p), init(), iniciar(), estado()}`; duração `BN.Orbita.DUR=10000`.
### Task 4: Benjamin + festa (`index.html`, `css/scenes.css`), espaço e som enxutos
### Task 5: Compartilhamento (`og-benjamin-v2.jpg`, cartaz, mensagem)
### Task 6: Capturas comparativas, 5 rodadas de revisão, publicação
Run: `python3 -m pytest tests -q` → all pass.
