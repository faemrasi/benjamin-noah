/* Dados do evento — ÚNICA fonte. Alterar aqui (e os hrefs estáticos de #wa/#map/#cal no index.html). */
window.BN = window.BN || {};
BN.EVENTO = {
  nome: 'Benjamin Noah',
  inicio: '2027-01-22T18:00:00-04:00',          /* sexta-feira, America/Boa_Vista (UTC-4 fixo) */
  duracaoMin: 240,                               /* PENDENTE VALIDAÇÃO: término não informado; mantido do projeto atual; só usado na agenda */
  local: "Alcântara's Festas & Eventos",
  endereco: 'Av. João Liberato, 610 - Caranã, Boa Vista - RR, 69311-107',
  mapsUrl: 'https://maps.app.goo.gl/3s75SvYQvBAu6dHVA?g_st=ac',
  whatsapp: '5592991528911',                     /* número mantido do projeto atual: +55 92 99152-8911 */
  mensagemWa: 'Olá! Confirmo minha presença na missão especial de 1 aninho do Benjamin Noah! 🚀\nNome: \nQuantas pessoas: ',
  prazoRsvp: '2027-01-12T23:59:59-04:00'
};

/* Sugestões de presentes (seção opcional) — ÚNICA fonte do conteúdo; js/presentes.js renderiza. Sem preços, links ou reservas. */
BN.PRESENTES = {
  titulo: 'Sugestões de presentes',
  subtitulo: 'Algumas dicas para presentear o Benjamin',
  tituloAberto: 'Presentes para o pequeno astronauta',
  intro: 'Sua presença já é um presente muito especial! Mas, caso queira presentear o Benjamin, preparamos algumas sugestões com carinho.',
  fim: 'Independentemente do presente, o que mais desejamos é ter você conosco nessa missão tão especial! 🚀',
  categorias: [
    { id: 'roupas', icone: 'camiseta', nome: 'Roupinhas', tamanho: { rotulo: 'Tamanho', chips: ['2 ou 3', 'G ou GG'] },
      itens: ['Conjuntos infantis', 'Camisetas', 'Shorts e bermudas', 'Macacões', 'Pijamas', 'Roupas de passeio', 'Bodys infantis'] },
    { id: 'calcados', icone: 'calcado', nome: 'Calçados', tamanho: { rotulo: 'Numeração', chips: ['17/18 ou superior'] },
      itens: ['Tênis infantis', 'Sandálias', 'Sapatinhos confortáveis'] },
    { id: 'brinquedos', icone: 'brinquedo', nome: 'Brinquedos', faixa: { texto: 'Adequados para crianças de 12 meses ou mais', destaque: '12 meses ou mais' },
      itens: ['Brinquedos educativos', 'Brinquedos sensoriais', 'Blocos grandes de montar', 'Brinquedos musicais', 'Carrinhos infantis', 'Brinquedos de encaixe',
        'Brinquedos de empilhamento', 'Cubos de atividades', 'Bolas infantis', 'Brinquedos de banho', 'Brinquedos que estimulem a coordenação motora'],
      nota: 'Priorize brinquedos adequados à faixa etária, certificados pelo Inmetro quando aplicável e sem peças pequenas que possam oferecer riscos.' },
    { id: 'livros', icone: 'livro', nome: 'Livrinhos infantis',
      itens: ['Livros sensoriais', 'Livros interativos', 'Livros ilustrados', 'Livros cartonados', 'Livros de tecido', 'Livros de banho'] },
    { id: 'outras', icone: 'estrela', nome: 'Outras sugestões',
      itens: ['Toalhas infantis', 'Mochilinhas', 'Copos de treinamento', 'Acessórios para alimentação', 'Itens infantis personalizados'] }
  ]
};
