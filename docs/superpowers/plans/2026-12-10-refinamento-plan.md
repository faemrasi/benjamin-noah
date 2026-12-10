# Refinamento artístico — plano de execução

Spec: docs/superpowers/specs/2026-12-10-refinamento-design.md · Branch: feat/refinamento (a partir de main 7300b85)

- T1 Céu (js/space.js, css/space.css, index.html #fundo): camadas, sprites, parallax, adaptativo; testes test_space.py.
- T2 Foguetes e cadentes (js/space.js → BN.Espaco.foguete/cadente, guarda de colisão); testes.
- T3 Órbita (index.html svg, css/scenes.css, js/orbit.js): Sol/Terra/rastro/marcos/contador, celebração, revelação; testes test_volta.py.
- T4 Benjamin e tipografia (index.html, css/scenes.css): nome 3D, 1 aninho, planetinhas, 1 premium, destaques; testes test_layout/test_a11y.
- T5 Informações e botões (css/scenes.css): acabamento; garantir layout/altura.
- T6 Revisão 1 (Playwright visual+funcional, 6 viewports), correções.
- T7 Revisão 2 (suíte completa, reduced-motion, baixo desempenho, aba oculta), correções.
- T8 Comparativo v1/v2/v3, relatório, pacote de homologação, commit na branch (sem merge, sem publicar).
