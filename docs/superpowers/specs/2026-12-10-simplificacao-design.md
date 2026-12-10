# Simplificação — Convite Benjamin Noah (design aprovado)

Fonte: brief "Revisão de direção artística e simplificação" (10/12/2026), conceito aprovado pelo usuário; decisões técnicas reversíveis delegadas.
Princípio: **menos elementos, mais significado.** O protagonista é o Benjamin, não a tecnologia.

## Quatro momentos
1. **Envelope** (`#intro`): azul espacial escuro, textura de papel (SVG feTurbulence estático), filetes dourados discretos, selo de cera com monograma BN, poucas estrelas, texto "Toque para abrir seu convite", botão "Pular" (e tecla Esc). Abertura ≈ 2 s: selo some → aba gira → cartão sobe → envelope desaparece.
2. **Primeira volta ao Sol** (`#volta`, topo da página): órbita automática ≈ 10 s, sem depender da rolagem; Terra percorre a elipse deixando rastro dourado; 12 marcos de mês acendem em sincronia; contador "dia n de 365" e "n meses"; ao fim surge "Minha primeira volta ao Sol". Não bloqueia a rolagem. Movimento reduzido: estado final imediato.
3. **Benjamin** (`#benjamin-sec`): nome (h1, Fredoka dourado), arte original intacta + número 1 dourado, flutuação suave, mensagem principal do aniversário.
4. **Festa e confirmação** (`#festa`): data 22/01/2027 (sexta-feira), 18h, local, endereço completo, contagem regressiva compacta (Orbitron só aqui), botão principal "Confirmar presença" (WhatsApp configurado), prazo 12/01/2027 (aviso discreto após o prazo, botão segue funcionando), secundários "Como chegar" (Maps) e "Salvar na agenda"; fecho curto com assinatura.

## Removido
Escotilha, capítulos e rótulos de capítulo, "MISSÃO BN-01", HUD/painéis, cartão de embarque com código de barras, foguete, estrelas cadentes, parallax, revelação na rolagem, brilho do 1, halo pulsante, animação da contagem, efeitos sonoros, botão "Rever abertura".

## Movimento (só quatro)
Envelope, órbita, flutuação do Benjamin, cintilação das estrelas (canvas, menos partículas). Tudo respeita `prefers-reduced-motion`.

## Preservado
Dados do evento (config.js), links (WhatsApp, Maps, agenda), trilha opcional desligada por padrão com preferência salva, arte original, paleta, Fredoka/Nunito (+Orbitron restrito), og/favicon/QR de impressão (textos sem código de missão; nova imagem `og-benjamin-v2.jpg` para furar o cache do WhatsApp).

## Calls do construtor
- Envelope sempre aparece (também para quem volta); são só ~2 s e o toque libera o áudio.
- Rede de segurança: se o JS não carregar, a página aparece sozinha (não pula o envelope de quem está só olhando).
- Marcos de mês posicionados por comprimento de arco (sincronia exata com a Terra).
- Botão principal "Confirmar presença" (texto mais claro que "Confirmar meu embarque"); mensagem do WhatsApp inalterada.
