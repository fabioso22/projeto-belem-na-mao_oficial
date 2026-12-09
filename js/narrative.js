'use strict';

const narrative = (() => {
  const title=(heading,description='')=>`<div class="story-heading"><h1>${heading}</h1>${description?'<p>'+description+'</p>':''}</div>`;
  const scene=(id,chapter,heading,html,steps=0,note='')=>({id,chapter,label:heading,html:`<div class="story story-${id}">${html}</div>`,steps,note});
  const glass=(text,step=0,extra='')=>`<div class="story-glass ${extra}"${step?' data-step="'+step+'"':''}>${text}</div>`;
  const pic=(file,alt='')=>`<img src="assets/${file}" alt="${alt}" decoding="async">`;
  const source2026='https://agenciapara.com.br/noticia/79260/em-alta-turismo-do-para-estima-alcancar-804-mil-postos-abertos-em-2026';
  const studyCoverage='https://www.oliberal.com/economia/turismo-movimenta-r-1-1-bilh-o-e-gera-5-6-mil-empregos-formais-no-para-em-2025-aponta-dieese-1.1159563';
  const device=(content='',extra='')=>`<div class="story-phone ${extra}"><div class="story-phone-screen">${content}</div></div>`;
  const brand=(asset,label='')=>`<img class="brand-symbol brand-${asset}" src="assets/icons/brands/${asset}.svg" alt="${label}">`;
  const glyphs={
    hotels:'<path d="M4 20V6h16v14M8 9v1m8-1v1M8 13v1m8-1v1m-6 6v-3h4v3"/>',
    booking:'<rect x="4" y="5" width="16" height="15" rx="3"/><path d="M4 9h16m-11 5 2 2 4-4"/>',
    review:'<path d="m12 3 3 6 6.5.9-4.8 4.6 1.2 6.5-5.9-3.1-5.9 3.1 1.1-6.5-4.7-4.6L9 9Z"/>',
    tours:'<path d="M4 18 9 8l4 6 3-4 4 8H4Z"/><circle cx="17" cy="6" r="2"/>',
    images:'<rect x="4" y="4" width="16" height="16" rx="3"/><path d="m4 15 5-5 4 4 2-2 5 5"/><circle cx="15.5" cy="8" r="1"/>'
  };
  const glyph=(name,label='')=>`<svg class="brand-symbol" viewBox="0 0 24 24" ${label?'role="img" aria-label="'+label+'"':'aria-hidden="true"'} fill="none" stroke="currentColor" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round">${glyphs[name]}</svg>`;
  const crop=(x,label)=>`<svg class="app-photo" viewBox="${x} 274 300 139" role="img" aria-label="${label}"><image href="Prints/7d67e01f-e4eb-4693-ad20-5c72d530a269.jpg" width="1024" height="575"/></svg>`;
  const mobile=`<div class="app-top"><i></i>BelémNaMão</div><strong>Descubra Belém</strong><div class="app-find">O que você quer conhecer?</div>
    <div class="app-categories">${[['Pontos turísticos','tours'],['Gastronomia','hotels'],['Cultura','images'],['Experiências','review']].map(([name,asset])=>'<div>'+glyph(asset)+name+'</div>').join('')}</div>
    <div class="app-places"><div>${crop(30,'Mercado Ver-o-Peso')}<b>Ver-o-Peso</b></div><div>${crop(356,'Estação das Docas')}<b>Estação das Docas</b></div></div>`;
  const topics=[['Instagram','instagram',true],['Tripadvisor','tripadvisor',true],['Google','google',true],['Google Maps','googlemaps',true],['Sites de hotéis','hotels'],['Avaliações','review'],['Reservas','booking'],['Passeios','tours']];
  const capabilities=[['Descobrir lugares','tours'],['Consultar informações','review'],['Explorar mapas','images'],['Planejar visitas','booking']];
  const topicCard=([name,asset,branded],i,step=0)=>glass((branded?brand(asset):glyph(asset))+'<b>'+name+'</b>',step,'fragment fragment-'+i);
  const people=[
    ['Fábio Oliveira','fabio oliveira1.png','fabio oliveira2sem fundo.png'],
    ['Fábio Souza','fabio souza1.png','fabio souza2semfundo.png'],
    ['Keven Donald','keven donald1.png','keven donald2sem fundo.png'],
    ['Nathasha Brito','nathasha brito1.png','nathasha brito2sem fundo.png']
  ];
  const shutters='<i class="portrait-shutter" aria-hidden="true"></i><i class="portrait-shutter" aria-hidden="true"></i>';
  const portraits=people.map(([name,file])=>`<figure class="story-person"><div>${pic('images/equipe/'+file,name)}${shutters}</div></figure>`).join('');
  const forecastIcons=[
    '<rect x="12" y="23" width="56" height="40" rx="9"/><path d="M29 23v-8h22v8M12 39h56M36 39v6h8v-6"/>',
    '<ellipse cx="38" cy="25" rx="23" ry="8"/><path d="M15 25v13c0 4 10 8 23 8s23-4 23-8V25M15 38v13c0 4 10 8 23 8s23-4 23-8V38M21 59c4 3 10 5 17 5 15 0 26-5 27-10"/>',
    '<path d="M64 34c0 17-24 33-24 33S16 51 16 34a24 24 0 1 1 48 0Z"/><circle cx="40" cy="34" r="8"/>'
  ];
  const forecastIcon=i=>'<svg class="forecast-icon" aria-hidden="true" viewBox="0 0 80 80" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">'+forecastIcons[i]+'</svg>';

  const context=scene('contexto','Turismo em 2026','2026, o turismo continua em alta.',
    title('2026, o turismo continua em alta.')+
    `<div class="story-forecast">${[
      ['80.413','Vínculos formais previstos','2026'],
      ['R$ 1,182 bilhão','Movimentação turística estimada','2026'],
      ['1,63 milhão','Turistas previstos','2026']
    ].map(([value,heading,period],i)=>glass(forecastIcon(i)+
      '<strong data-story-number="'+value+'">'+value+'</strong><b>'+heading+'</b><small>'+period+'</small>',i,'story-metric')).join('')}</div>
    <p class="story-source">Projeções · Observatório do Turismo do Pará / Setur e Dieese · <a href="${source2026}" target="_blank" rel="noopener">Agência Pará</a> · <a href="${studyCoverage}" target="_blank" rel="noopener">Cobertura do levantamento</a></p>`,2,
    'São projeções de 2026. A Agência Pará confirma vínculos e gasto estimados. A cobertura do mesmo levantamento publica também a estimativa anual de turistas.');
  const idea=scene('ideia','Origem','Como surgiu a ideia?',
    title('Como surgiu a ideia?','Mais visitantes, gastos e empregos revelaram espaço para facilitar o planejamento turístico.')+
    `<div class="market-diorama">
      ${journeyMap.marketMap()}
      <svg class="market-connectors" aria-hidden="true" viewBox="0 0 1400 490" preserveAspectRatio="none">
        <path data-step="1" d="M400 112 L530 112 614 103 H785"/>
        <path data-step="2" d="M400 112 L530 112 666 247 H785"/>
        <path data-step="3" d="M400 112 L530 112 686 395 H785"/>
      </svg>
      <div class="market-indicators">${[
        ['1.574.766','Turistas em 2025','Fluxo registrado'],
        ['R$ 1,143 bilhão','Movimentação turística em 2025','Gasto presumido'],
        ['80.413','Vínculos formais previstos para dezembro de 2026','Projeção']
      ].map(([number,label,tag],i)=>glass('<small>'+tag+'</small><strong>'+number+'</strong><b>'+label+'</b>',i+1)).join('')}</div>
    </div>
    <p class="story-source">Observatório do Turismo do Pará / Setur e Dieese · <a href="${source2026}" target="_blank" rel="noopener">Agência Pará</a></p>`,3,
    'Avance para cada indicador. Os dados de 2025 descrevem o mercado; o número de vínculos de 2026 é uma projeção.');

  const problem=scene('problema','Produto','O problema',title('O problema')+
    `<div class="story-fragments"><figure class="tourist-scene">${pic('images/narrativa/turista.png','Cena ilustrativa de um turista consultando o celular na orla de Belém')}<figcaption>Cena ilustrativa</figcaption></figure>
    ${topics.map((topic,i)=>topicCard(topic,i,i<3?0:i<6?1:2)).join('')}</div>
    <p class="story-verdict" data-step="2">Muitas informações. Pouca integração.</p>`,2,
    'Apresente as plataformas como exemplos de consulta. As marcas são citadas sem vínculo com o projeto.');

  const solution=scene('nossa-solucao','Produto','A nossa solução',
    title('A nossa solução','Centralizar tudo em um único aplicativo.')+
    `<div class="story-converge">
      <div class="held-phone">${pic('images/narrativa/telefone.png','Mão segurando um smartphone')}${device(mobile)}</div>
      ${capabilities.map(([name,asset],i)=>glass(glyph(asset)+'<b>'+name+'</b>',0,'solution-tile tile-'+i)).join('')}
    </div><p class="story-source">Interface móvel conceitual do BelémNaMão.</p>`,0,
    'Exponha a centralização como proposta. As demonstrações a seguir mostram o aplicativo desktop.');

  const city=scene('cidade','Belém','Belém na palma da mão.',
    title('Belém na palma da mão.','Descubra lugares, conheça experiências e planeje sua visita.')+
    `<div class="story-city"><div class="city-stage">${pic('orla-belem.png','Diorama conceitual da orla de Belém')}</div>
    <div class="city-labels" aria-label="Pontos turísticos">${['Estação das Docas','Ver-o-Peso','Forte do Presépio','Mangal das Garças'].map(stop=>`<span class="city-callout" hidden><i></i><b>${stop}</b></span>`).join('')}</div></div>`,0,
    'Aguarde a entrada automática dos quatro pontos turísticos da orla.');

  const architecture=scene('tecnologia','Tecnologia','Arquitetura do aplicativo',
    title('Arquitetura do aplicativo','Tecnologias descritas na documentação do BelémNaMão.')+
    `<div class="story-stack">${[
      ['python','Python 3, CustomTkinter e Pillow','Telas do aplicativo, temas e tratamento de imagens.'],
      ['mysql','MySQL, Pandas e Matplotlib','Catálogo, roteiros e geração de indicadores do DataInsight.'],
      ['maplibre','MapLibre GL e WebGL','Visualização 3D de Belém e controles de câmera.']
    ].map(([asset,tech,desc],i)=>glass('<div class="tech-marks">'+brand(asset)+'</div><div><strong>'+tech+'</strong><small>'+desc+'</small></div>',i)).join('')}</div>`,2,
    'Separe a stack do aplicativo da stack HTML da apresentação. A documentação e as capturas são a base desta descrição.');

  const team=scene('equipe-retratos','Equipe','Quem fez o BelémNaMão',
    `<div class="portrait-intro"><h1>Quem fez o BelémNaMão</h1>${shutters}</div><div class="story-people story-portraits">${portraits}</div>`,
    0,'Aguarde a entrada automática dos quatro retratos. Depois, avance para a equipe completa.');
  const teamComplete=scene('equipe-completa','Equipe','A Equipe',
    title('A Equipe')+`<div class="team-aurora" aria-hidden="true"><div class="opening-aurora"><canvas></canvas></div></div>
    <div class="story-people story-full">${people.map(([name,,file],i)=>
      `<figure class="story-person" style="--order:${i}"><div>${pic('images/equipe/'+file,'')}</div><figcaption>${name}</figcaption></figure>`).join('')}</div>`,
    0,'Encerre a apresentação agradecendo à equipe.');

  function animateNumber(item){
    const number=item.querySelector('[data-story-number]');
    if(!number||!window.gsap||matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const final=number.dataset.storyNumber;
    const match=final.match(/^(R\$ )?([\d.,]+)(.*)$/);
    if(!match) return;
    const [,prefix='',digits,suffix]=match;
    const decimals=digits.includes(',')?digits.split(',')[1].length:0;
    const value={count:0};
    const target=Number(digits.replaceAll('.','').replace(',','.'));
    const format=new Intl.NumberFormat('pt-BR',{minimumFractionDigits:decimals,maximumFractionDigits:decimals});
    gsap.to(value,{count:target,duration:.74,ease:'power2.out',
      onUpdate:()=>{number.textContent=prefix+format.format(value.count)+suffix;},
      onComplete:()=>{number.textContent=final;}});
  }

  const entrances=new WeakMap();
  function stop(scene){
    entrances.get(scene)?.kill();
    entrances.delete(scene);
  }
  function portraitsEntrance(scene,story){
    const intro=story.querySelector('.portrait-intro');
    const cards=story.querySelectorAll('.story-person');
    const bars=intro.querySelectorAll('.portrait-shutter');
    story.classList.add('is-portrait-animated');
    gsap.set(cards,{autoAlpha:0,y:30,scale:.94});
    const timeline=gsap.timeline({onComplete:()=>{
      story.classList.remove('is-portrait-animated');
      entrances.delete(scene);
    }});
    entrances.set(scene,timeline);
    timeline.to(bars[0],{yPercent:-82,duration:.58,ease:'power3.inOut'},.10)
      .to(bars[1],{yPercent:82,duration:.58,ease:'power3.inOut'},.10)
      .fromTo(intro.querySelector('h1'),{clipPath:'inset(0 100% 0 0)',opacity:0,y:12},
        {clipPath:'inset(0 -5% 0 0)',opacity:1,y:0,duration:.64,ease:'power2.out'},.43)
      .to(intro.querySelector('h1'),{autoAlpha:0,y:-8,duration:.34,ease:'sine.inOut'},1.46)
      .to(bars[0],{yPercent:-102,duration:.33},1.61)
      .to(bars[1],{yPercent:102,duration:.33},1.61)
      .to(intro,{autoAlpha:0,duration:.29,ease:'sine.inOut'},1.69);
    cards.forEach((card,i)=>{
      const at=1.96+i*.67;
      const bars=card.querySelectorAll('.portrait-shutter');
      timeline.set(card,{autoAlpha:1},at)
        .to(bars[0],{yPercent:-102,duration:.39,ease:'power3.inOut'},at+.085)
        .to(bars[1],{yPercent:102,duration:.39,ease:'power3.inOut'},at+.085)
        .to(card,{y:0,scale:1.026,duration:.22,ease:'power3.out'},at+.15)
        .to(card,{scale:1,duration:.23,ease:'power2.out',clearProps:'opacity,visibility,transform'},at+.37)
        .fromTo(card,{filter:'brightness(1.19) drop-shadow(0 0 15px #ffc38e49)'},
          {filter:'brightness(1) drop-shadow(0 0 0 #0000)',duration:.32,clearProps:'filter',immediateRender:false},at+.22)
        .to(card,{keyframes:[{x:2,duration:.04},{x:-1.5,duration:.05},{x:0,duration:.06}]},at+.26);
    });
  }

  function captureBridge(scene){
    const cards=scene.querySelectorAll('.story-fragments .fragment:not([aria-hidden="true"]),.solution-tile');
    return Array.from(cards,card=>({rect:card.getBoundingClientRect(),clone:card.cloneNode(true)}));
  }

  function playBridge(cards,scene,stage,backward){
    const layer=document.createElement('div');
    layer.className='story-bridge';
    layer.setAttribute('aria-hidden','true');
    stage.append(layer);
    const bounds=stage.getBoundingClientRect(), scale=bounds.width/stage.offsetWidth;
    const targets=scene.querySelectorAll(backward?'.story-fragments .fragment':'.held-phone .story-phone');
    const timeline=gsap.timeline();
    cards.forEach(({rect,clone},i)=>{
      const target=targets[i%targets.length].getBoundingClientRect();
      clone.removeAttribute('data-step');
      clone.removeAttribute('aria-hidden');
      clone.classList.add('is-bridging');
      Object.assign(clone.style,{left:(rect.left-bounds.left)/scale+'px',top:(rect.top-bounds.top)/scale+'px',
        width:rect.width/scale+'px',height:rect.height/scale+'px'});
      layer.append(clone);
      timeline.to(clone,{x:(target.left+target.width/2-rect.left-rect.width/2)/scale,
        y:(target.top+target.height/2-rect.top-rect.height/2)/scale,
        scale:backward?.92:.23,opacity:0,duration:.54,ease:'power2.inOut'},i*.021);
    });
    return ()=>{timeline.kill();layer.remove();};
  }

  function animate(scene,previous){
    if (!window.gsap||matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const story=scene.querySelector('.story');
    if (!story) return;
    if(story.matches('.story-equipe-retratos')) {portraitsEntrance(scene,story);return;}
    const timeline=gsap.timeline({defaults:{ease:'power3.out',clearProps:'opacity,transform,clipPath'}});
    const heading=story.querySelector('.story-heading');
    if(heading) timeline.from(heading,{y:18,opacity:0,duration:.52},.05);
    const firstMetric=story.querySelector('.story-metric:not([data-step])');
    if(firstMetric) animateNumber(firstMetric);
    const items=story.querySelectorAll('.story-person:not([data-step]),.story-evidence figure:not([data-step]),.story-metric:not([data-step]),.story-stack .story-glass:not([data-step])');
    if(items.length)timeline.from(items,{y:28,scale:.965,opacity:0,stagger:.09,duration:.57},.19);
    if(story.matches('.story-nossa-solucao')){
      const phone=story.querySelector('.held-phone');
      timeline.from(phone,{y:15,scale:.94,opacity:0,duration:.53},previous==='problema'?.18:.09);
      timeline.from(story.querySelectorAll('.solution-tile'),{y:12,opacity:0,stagger:.06,duration:.37},.40);
    }
    if(story.matches('.story-cidade')) timeline.from(story.querySelector('.city-stage'),{scale:.91,y:19,opacity:0,duration:1.15},.12);
    if(story.matches('.story-equipe-completa')) timeline.from(story.querySelector('.story-people'),{scale:.95,duration:.92},.07);
  }
  return {context,idea,problem,solution,city,architecture,team,teamComplete,animate,animateNumber,stop,captureBridge,playBridge};
})();

