# Convite do Benjamin Noah — "Primeira Volta ao Sol" — Design definitivo

Data: 2026-12-09 · Branch: `feat/missao-bn-01` · Status: direção criativa aprovada pelo usuário com 12 complementações (abaixo).
Fontes de verdade: briefing do usuário (`78a8a43f-attachment.txt`), conceito aprovado em 09/12/2026 e as 12 complementações.

## 1. Intenção
Transformar o convite de 1 ano do Benjamin Noah em uma experiência espacial imersiva, cinematográfica e emocional, vista sobretudo pelo navegador interno do WhatsApp. Não é um template de convite infantil com tema espacial: composição, profundidade, iluminação e direção de arte precisam parecer feitas só para ele. O protagonista é a arte oficial do Benjamin astronauta, sem qualquer alteração.

## 2. Metas, não-metas, anti-metas
- **Metas:** escotilha 3D convincente; sequência de ~5 s com pulo imediato; capítulos 01–07 com narrativa; órbita ligada à rolagem; contagem correta em America/Boa_Vista; confirmação por WhatsApp; mapa; agenda; som opcional; OG correto; QR só para impressão; mobile-first.
- **Não-metas:** reescrever dados do evento; mudar contatos; biblioteca de animação; backend; publicar.
- **Anti-metas (falha mesmo que "funcione"):** aparência de jogo/neon; escotilha chapada; rosto do Benjamin alterado; informação essencial dependendo de animação ou áudio; rolagem horizontal; áudio automático.

## 3. Restrições (verbatim do usuário)
- "Não realize merge nem publique no GitHub Pages sem minha autorização expressa."
- "Não altere nenhuma informação do evento sem autorização." / "Não presuma nem altere informações sem autorização."
- "Não envie mensagens reais de confirmação de presença durante os testes."
- "Caso alguma skill solicitada esteja indisponível, informe o impedimento e não simule sua utilização."
- "Preserve integralmente a arte personalizada do Benjamin astronauta. Não modifique seu rosto, expressão ou características originais."
- Implementar em branch separada (`feat/missao-bn-01`), ambiente local. Duas rodadas de revisão (1ª artística, 2ª técnica). Playwright. Capturas antes/depois. Entrega para homologação com relatório, testes e pendências.

## 4. Dados do evento (preservados do projeto atual ou do briefing; fonte única `js/config.js`)
| Campo | Valor | Origem |
|---|---|---|
| Início | 2027-01-22T18:00:00-04:00 (sexta) | atual + briefing |
| Local | Alcântara's Festas & Eventos | briefing |
| Endereço | Av. João Liberato, 610 — Caranã, Boa Vista — RR, CEP 69311-107 | briefing |
| Mapa | https://maps.app.goo.gl/3s75SvYQvBAu6dHVA?g_st=ac | briefing (substitui a busca por endereço) |
| WhatsApp | 5592991528911 (+55 92 99152-8911) | **mantido do projeto atual** |
| Mensagem WA | "Olá! Confirmo minha presença na missão especial de 1 aninho do Benjamin Noah! 🚀" + Nome/Quantas pessoas | sugerida no briefing (número intacto) |
| Prazo RSVP | 12/01/2027 | briefing |
| Duração (agenda) | 240 min (fim 22h) | **mantido do projeto atual; PENDENTE VALIDAÇÃO** (não exibido ao convidado) |
| URL | https://faemrasi.github.io/benjamin-noah/ | repositório |

Textos de interface: exatamente os do briefing (TRANSMISSÃO ESPECIAL, MISSÃO BN-01, INICIAR MISSÃO, capítulos 01–07 etc.).

## 5. Abordagens consideradas
- **A) Arquivo único evoluído** — simples e leve; separa mal conteúdo/estilo/animação (pedido do briefing).
- **B) Estático em módulos, sem build (ESCOLHIDA pelo usuário)** — `index.html` + `css/` + `js/` + `assets/`; GitHub Pages puro; scripts clássicos com `defer` e namespace `BN` (não ES modules: máxima compatibilidade com WebViews antigas do WhatsApp).
- **C) Vite/bundler** — sem benefício concreto aqui.

## 6. Arquitetura
```
index.html            conteúdo estático completo (tudo essencial legível sem JS)
css/tokens.css        design tokens (cores, tipografia, espaço, sombras, luz, tempos, easings)
css/base.css          reset, tipografia, utilitários, safe areas
css/hatch.css         escotilha 3D + sequência
css/scenes.css        capítulos, HUD, cartões, contagem, encerramento
css/space.css         camadas de fundo, planetas, nebulosas, estrelas cadentes
js/config.js          BN.EVENTO (única fonte de dados) 
js/util.js            BN.$, BN.reduce, BN.perf, BN.store (localStorage com try/catch)
js/links.js           BN.links.build(EVENTO) -> {wa, maps, cal}
js/countdown.js       BN.Contagem {calc, render, start}, BN.Prazo {encerrado}
js/space.js           BN.Espaco (estrelas canvas, estrelas cadentes, parallax)
js/reveal.js          BN.Revelar (IntersectionObserver)
js/orbit.js           BN.Orbita (progresso por rolagem → Terra em volta do Sol, "dia N" de 365)
js/audio.js           BN.Som (Web Audio sintetizado; sfx + trilha; preferência)
js/hatch.js           BN.Abertura (sequência, pular, visitante recorrente, rever)
js/main.js            composição e inicialização
assets/benjamin.webp  arte oficial (derivada do PNG 1285×1224, alpha exato, sem retoque)
assets/benjamin-original.png  matriz (não publicada na zip de entrega)
og-benjamin.jpg       prévia 1200×630 na RAIZ, JPEG baseline < 300 KB (lição do convite da Cecília)
```
Regras globais: só `transform`/`opacity` animados; `prefers-reduced-motion` = versão estática; aparelhos fracos (`hardwareConcurrency≤4` ou `deviceMemory≤2`) = menos partículas; rede de segurança (`.safe` após 7 s sem `body[data-aberto]`) mostra tudo; `localStorage` sempre em try/catch.

## 7. Direção de arte
- **Paleta** (tokens): #060D29 fundo, #10265C superfície, #2465CE orbital, #FFC83D dourado, #FFF5DC branco lunar, #8064C8 violeta. Derivados (marcados no tokens.css): ouro claro #FFE08A, ouro escuro #B8801A, azul-aço #7FA6E8 para reflexos metálicos.
- **Tipografia:** Fredoka (nome, dourado com contorno azul e profundidade), Orbitron (rótulos HUD, títulos técnicos, números), Nunito (textos e informações). Orbitron nunca em texto longo. Máx. 3 famílias.
- **Escotilha 3D (compl. 1):** anéis concêntricos em `conic-gradient` (metal escovado) com chanfros por sombras internas/externas em camadas, rebites, parafusos, aro de vedação, vidro central com reflexo curvo, 8 luzes azuis com halo, monograma BN em ouro gravado; porta de 6 lâminas de íris com bordas chanfradas; profundidade por sombras projetadas e leve perspectiva (3D transform no conjunto). Sem imagens externas.
- **Número 1 dourado (compl. 3):** SVG com face em gradiente linear de ouro, extrusão por camadas empilhadas (`<use>` deslocados, ouro escuro), chanfro por traço gradiente, brilho especular que atravessa (animação de transform). Critério de aprovação na rodada 1; se insatisfatório, recurso gráfico dedicado gerado em `build/`.
- **Cenário:** estrelas em 3 camadas (canvas + CSS), 2 nebulosas (gradientes radiais violeta/azul), 2 planetas CSS com rotação lenta e terminador de luz, estrelas cadentes ocasionais, foguetes cruzando raramente.
- **Personagem:** `benjamin.webp` sem filtros no rosto; flutuação em gravidade zero (rotate ±2°, translateY ±14 px, 7 s); halo azul-dourado atrás (elemento separado, nunca na imagem).

## 8. Capítulos
1. **A missão começou** — Benjamin central + 1 dourado; "Benjamin Noah", "Minha primeira volta ao Sol", "Prepare-se para uma aventura espacial!".
2. **Uma volta ao Sol** — texto do briefing; seção "sticky" (≈260 vh): a Terra percorre a órbita acompanhando a rolagem de forma suave (compl. 4), marcador "DIA n/365" e 12 marcos de mês; no fim "1 ano". Reduzido: órbita estática com "365 dias".
3. **Controle da missão** — painel HUD: Identificação MISSÃO BN-01 · Tripulante Benjamin Noah · Objetivo · Data da decolagem "22 de janeiro de 2027, sexta-feira" · Horário 18h · Base espacial · Coordenadas (endereço). Ícones SVG próprios; informação legível de relance.
4. **Contagem regressiva** — "CONTAGEM REGRESSIVA PARA A DECOLAGEM"; dias/horas/min/seg (Orbitron, `tabular-nums`); estados antes/hoje/passou; nunca negativa; fuso UTC-4 fixo; `role="timer"`.
5. **Confirme seu embarque** — cartão de embarque; texto e prazo do briefing; botão "Confirmar meu embarque" (WhatsApp, mesmo número). Após 12/01/2027 23:59 (UTC-4): botão continua ativo e aparece aviso discreto "O prazo regular de confirmação foi encerrado em 12/01/2027." (compl. 6).
6. **Destino da missão** — "DESTINO DA MISSÃO", nome do local, "Traçar rota até a base" (link oficial), "Adicionar à agenda" (Google Calendar, ctz America/Boa_Vista).
7. **Encerramento (compl. 9)** — Benjamin + foguete; ao rolar, o foguete decola entre as estrelas; "Nosso universo ficará ainda mais especial com a sua presença!", "Nos encontramos nessa missão inesquecível!", "Com carinho, Família do Benjamin Noah." Tom afetivo: luz dourada suave, pequenas estrelas que acendem uma a uma.

## 9. Abertura (compl. 2)
Estado inicial: escotilha, "TRANSMISSÃO ESPECIAL", "MISSÃO BN-01", frase do briefing, botão INICIAR MISSÃO, "Pular" discreto, controle de som (desligado). Sequência (~5 s): 0,0 luzes acendem em cascata · 0,9 trinco gira · 1,6 íris abre · 2,2 luz inunda · 2,6–3,8 câmera entra (estrelas aceleram, parallax) · 3,6 Benjamin surge flutuando · 4,3 o 1 dourado se revela · 4,8 o nome aparece. "Pular" encerra em ≤ 0,4 s. Visitante recorrente (`bn.visto`): abertura curta automática (~1 s) e botão "↺ Rever abertura" que reabre o convite com a sequência completa (`#abertura`). Reduzido: troca direta (~0,4 s). Pré-carrega `benjamin.webp` durante a sequência; espera no máx. 3,5 s.

## 10. Som (compl. 8)
Sintetizado por Web Audio (original, sem licenças): inicialização (zumbido ascendente), trinco (clique + grave), transmissão (dois bips), íris, whoosh de foguete, toques de UI; trilha instrumental de aventura/descoberta (Ré maior, 4/4 ≈ 96 bpm: pad suave + arpejo de celesta + melodia). Desligado por padrão; controle visível na escotilha e botão fixo discreto depois; preferência em `localStorage` (`bn.som`). Se a preferência for "ligado", a trilha só começa no primeiro toque do visitante (INICIAR MISSÃO ou qualquer toque). Nunca automático.

## 11. Compartilhamento
Título "Benjamin Noah — Minha Primeira Volta ao Sol"; descrição personalizada; `og:image` = `https://faemrasi.github.io/benjamin-noah/og-benjamin.jpg` (1200×630, baseline, < 300 KB, `og:image:type`, `og:image:alt`, sem query string); Twitter card; favicon SVG temático; `theme-color` #060D29; URLs absolutas; canonical. O `og.jpg` antigo da raiz é removido (nome novo evita cache do WhatsApp). A prévia só é verificável após publicar.

## 12. QR Code (compl. 7)
Gerado por código (OpenCV QRCodeEncoder) para `https://faemrasi.github.io/benjamin-noah/`, usado somente em `assets/qr-cartaz.png` (impressão); validado por decodificação em teste; não aparece na página.

## 13. Acessibilidade e robustez
Conteúdo essencial em HTML estático; foco visível; áreas de toque ≥ 48 px; contraste AA; `aria-label` nos controles; `role="dialog"` na abertura, `#page` com `aria-hidden` enquanto fechada; sem rolagem horizontal 360–1920; áreas seguras (`env(safe-area-inset-*)`); se animações, áudio ou JS falharem o convite continua completo.

## 14. Verificação
Playwright (Chromium; sem WebKit/iOS reais): viewports 360×800, 390×844, 430×932, 768×1024, 1440×900, 1920×1080; testes de abertura, pulo, recorrente, capítulos, órbita, contagem (antes/hoje/depois), RSVP sem envio real, mapa, agenda, QR, áudio (estados e preferência), OG, a11y, console limpo, peso. Capturas antes (feitas em `reports/antes/`) e depois. Duas rodadas de revisão com correções.

## 15. Pendências a sinalizar ao usuário
Número de WhatsApp (mantido); término da festa (agenda usa 4 h, não exibido); fontes reais só carregam no celular; WebKit/iOS e navegador do WhatsApp não testados de verdade; melodia avaliada só numericamente; prévia do WhatsApp só após publicar; revisão final feita pelo próprio autor se não houver revisor independente.
