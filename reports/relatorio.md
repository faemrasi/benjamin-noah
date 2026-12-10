# Relatório de implementação — Convite Benjamin Noah · "Missão BN-01 — Primeira Volta ao Sol"

Branch local `feat/missao-bn-01`. **Nada foi publicado, enviado ao GitHub nem mesclado.** Nenhuma mensagem real de confirmação foi enviada (testes interceptam `wa.me`).

## Entregue
- Abertura cinematográfica com escotilha 3D (metal, LEDs, parafusos, íris de 6 lâminas, luz, zoom) ≈5 s, com "Pular" imediato; quem volta vê abertura curta e o botão "Rever abertura".
- Capítulo 1: arte do Benjamin **intacta** (sem filtro/blend/edição), número 1 dourado em SVG com extrusão, brilho e flutuação; nome em Fredoka dourado.
- Capítulo 2: Terra orbita o Sol acompanhando a rolagem (DIA n/365, 12 marcos); estático com "365 dias" em movimento reduzido.
- Capítulos 3–7: controle da missão, contagem (Orbitron, troca suave), cartão de embarque (botão funcional; após 12/01/2027 aviso discreto), destino (mapa oficial + agenda), encerramento com estrelas e foguete.
- Som desligado por padrão; música original em Ré maior (96 bpm) sintetizada; sfx; preferência salva (só toca após 1º toque).
- Prévia WhatsApp `og-benjamin.jpg` (1200×630, baseline, 89 KB), favicon, QR de cartaz (só impressão, validado), mensagem de compartilhamento.
- Dados do evento preservados.

## Testes
Playwright + pytest: **96 passando** (dados, espaço, escotilha, cap. 1, órbita, capítulos, áudio, compartilhamento, a11y, desempenho, console limpo em 6 viewports, capturas). Capturas em `reports/depois/` (antes em `reports/antes/`). Peso: HTML+CSS+JS+imagem ≈ 428 KB.

## Revisões (autorrevisão)
- Rodada 1 (artística): corrigido botão "Rever abertura" fantasma na primeira visita; legibilidade dos rótulos sobre planetas; escala em telas grandes.
- Rodada 2 (técnica): ordem de títulos; contraste AA; navegação por teclado; console limpo; 3G lento; sem overflow horizontal em nenhum viewport.

## Pendências / não verificável aqui
- WhatsApp: número 5592991528911 mantido do projeto anterior — **confirmar**.
- Fim do evento 22h (agenda) — **PENDENTE VALIDAÇÃO**, não aparece para convidados.
- Sem iOS/Safari/WebKit nem aparelhos reais nem WhatsApp in-app; fontes reais só carregam online.
- Música avaliada numericamente (pico 0,55, centróide ≈860 Hz), não de ouvido — ouça `trilha-benjamin.wav`.
- Prévia do WhatsApp só se confirma após publicar (cache do WhatsApp).
- Menores adiados: luz atrás da íris é gradiente simples; revisão final feita pelo próprio autor.

## Revisão ampliada (5 rodadas) — antes da publicação
R1 leitura de código (hatch/space/countdown/orbit/audio) · R2 casos extremos (Esc, foco, duplo clique, replay, 320×568, paisagem, rotação) · R3 acessibilidade (movimento reduzido, zoom 200%, alvos 44 px, nomes) · R4 desempenho (CPU 6× mais lenta, 30 fps no scroll, aba oculta, sem crescimento do DOM) · R5 publicação (links/caixa de letras, .nojekyll, sem restos de dev, dados do evento).
Correções: Esc pula a abertura; foco vai para a página após abrir. Suíte final: 116 testes passando.
