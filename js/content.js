'use strict';

const icon = (name, flight = '') => `<span class="icon" ${flight ? 'data-flight="' + flight + '"' : ''}>
  <img src="assets/icons/3d/${name}.png" alt="" decoding="async">
</span>`;

const features = [
  {id:'explorar', icon:'search', title:'Explorar', intro:'Encontre lugares que cabem no seu dia.', text:'Combine busca, categoria, bairro e faixa de preço. Abra os detalhes para consultar horários e acessar a rota.', note:'Mostre a busca combinada e use o Mercado Ver-o-Peso para exemplificar o caminho até a tela de detalhes.'},
  {id:'roteiro', icon:'route', title:'Meu Roteiro', intro:'Organize as paradas antes de sair.', text:'A linha do tempo reúne paradas, duração e estimativa de gasto, com sugestão de almoço, otimização da ordem e checklist.', note:'Demonstre a leitura da linha do tempo e explique que a rota pode ser aberta no Google Maps.'},
  {id:'temporada', icon:'calendar', title:'Temporadas', intro:'Escolha o mês com mais contexto.', text:'Consulte o calendário do Pará, a prévia do mês seguinte e a simulação de sazonalidade de preços.', note:'Use julho e outubro como exemplos descritos no material, sem prometer preços futuros.'},
  {id:'tour', icon:'map', title:'Tour 3D', intro:'Veja a cidade de outro ângulo.', text:'O Tour 3D abre no navegador a partir de Meu Roteiro. Inclui controles de câmera, modos de mapa e acesso ao Street View.', note:'A captura mostra o botão que abre o Tour 3D. Na demonstração ao vivo, acione esse botão em Meu Roteiro.'},
  {id:'guia', icon:'guide', title:'Ranking e guia', intro:'Descubra o que está em alta.', text:'Veja o Top 3 por categoria e pergunte ao guia sobre meses, categorias, preços ou turnos. As respostas usam regras em Python e consultas ao MySQL.', note:'Mostre que o guia fica na aba Mais Visitados e que não exige uma IA externa.'}
];

const captures = {
  explorar: [
    ['Catálogo', '7d67e01f-e4eb-4693-ad20-5c72d530a269.jpg', 'Explorar Belém com busca, filtros e cartões de locais'],
    ['Detalhes', '363ce761-7a55-4fd7-b34a-f7c9cf5fe5e5.png', 'Detalhes do Mercado Ver-o-Peso'],
    ['Início', '6b36f130-1892-4da5-9ab3-f3b95bb7da93.jpg', 'Tela inicial com categorias de turismo']
  ],
  roteiro: [
    ['Linha do tempo', '7282df87-e7b9-4f32-8427-71243b4173ed.jpg', 'Meu Roteiro com indicadores, paradas e mapa'],
    ['Checklist', '20c84aed-78bb-4885-9a68-9428b0ea92e7.jpg', 'Continuação do roteiro com checklist e paradas sugeridas']
  ],
  temporada: [
    ['Calendário', '7742fc53-6733-43bc-b084-80242e799ea0.jpg', 'Calendário Turístico do Pará com seletor de meses'],
    ['Hub de destaques', '31d7cba0-8f92-4b17-ba42-8a22572af6af.jpg', 'Hub com atalhos para Locais em Alta e calendário']
  ],
  tour: [
    ['Onde abrir o Tour 3D', '7282df87-e7b9-4f32-8427-71243b4173ed.jpg', 'Meu Roteiro com o botão Explorar Tour 3D em Belém']
  ],
  guia: [
    ['Mais Visitados e guia', 'e620e90d-f5cb-42a4-b1e2-f2346443bb76.jpg', 'Ranking Mais Visitados com o guia aberto']
  ],
  dados: [
    ['Painel administrativo', '1c3190e2-020e-437b-a7b2-a4a53b10fe33.png', 'DataInsight com quatro indicadores, gráfico mensal e ranking de pontos turísticos']
  ]
};

// Two PNGs still sit beside index.html. The other captures are in Prints.
const capturePath = file => file.endsWith('.png') ? file : 'Prints/' + file;

function gallery(id) {
  const items = captures[id];
  return `<figure class="capture">
    <div class="capture-window">${items.map(([label, file, alt], index) =>
      `<img src="${capturePath(file)}" alt="${alt}" data-capture="${index}" ${index ? 'hidden' : ''}>`).join('')}
      ${id === 'tour' ? '<span class="tour-focus" data-step="1" aria-hidden="true"></span>' : ''}
    </div>
    <figcaption><span>Captura do aplicativo</span>
      ${items.length === 1 ? '<strong>' + items[0][0] + '</strong>' :
        '<div class="capture-controls" role="group" aria-label="Escolher captura">' +
          items.map(([label], index) => `<button type="button" data-picture="${index}" aria-pressed="${index === 0}">${label}</button>`).join('') + '</div>'}
    </figcaption>
  </figure>`;
}

const copy = (title, description = '') => `<div class="copy"><h1>${title}</h1>${description ? '<p>' + description + '</p>' : ''}</div>`;

const slides = [
  {id:'abertura2',chapter:'Mosqueiro',label:'Abertura 2.0',note:'Aguarde a entrada do título, da frase e do botão. Clique em Começar apresentação quando estiver pronto.',html:mosqueiro.html},
  {id:'viagem',chapter:'Turismo no Pará',label:'Da Terra ao Pará',steps:journey.labels.length-1,html:journey.html},
  narrative.context, narrative.idea, narrative.problem, narrative.solution, narrative.city,
  {id:'funcionalidades', background:'docas', chapter:'Experiência', label:'Explore as funcionalidades', note:'Abra qualquer cartão para demonstrar a funcionalidade. A seta esquerda na primeira etapa do detalhe retorna à grade. Use a navegação para seguir pela sequência.',
    html:`<div class="hub">${copy('Explore as funcionalidades.','Selecione um cartão para abrir a demonstração.')}<div class="bento">${features.map(f=>`<button class="feature" data-go="${f.id}">${icon(f.icon, f.id)}<strong>${f.title}</strong><span>${f.intro}</span></button>`).join('')}</div></div>`},
  ...features.map(f=>({id:f.id, chapter:'Demonstração', label:f.title, note:f.note, steps:1,
    html:`<div class="detail"><div class="detail-copy"><button class="back" data-go="funcionalidades">Funcionalidades</button>${icon(f.icon, f.id)}${copy(f.title,f.intro)}<p class="explain" data-step="1">${f.text}</p></div>${gallery(f.id)}</div>`})),
  {id:'dados', chapter:'Inteligência de dados', label:'DataInsight', steps:1, note:'Explique que os dados são consultados no MySQL. Use a captura para apontar os indicadores e os gráficos. O painel tem acesso restrito no aplicativo.',
    html:`<div class="detail"><div class="detail-copy">${icon('chart')}${copy('DataInsight','O painel administrativo reúne indicadores de uso e ajuda a identificar picos de interesse.')}<p class="explain" data-step="1">Evolução mensal, ranking de locais e insights automáticos.</p></div>${gallery('dados')}</div>`},
  narrative.architecture, narrative.team, narrative.teamComplete, closing.slide
];

