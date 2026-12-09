'use strict';

const journey = (() => {
  const total=1574766, national=1224766, international=350000;
  const format=new Intl.NumberFormat('pt-BR');
  const percent=new Intl.NumberFormat('pt-BR',{style:'percent',minimumFractionDigits:1,maximumFractionDigits:1});
  const proportion=1/1.306;
  const {tourismStates}=journeyMap;
  const labels=['Terra','O turismo cresce pelo Brasil','Pará','Turismo em 2024','Crescimento em 2025','Origem dos turistas'];
  const notes=[
    'Abra o contexto turístico com o globo em rotação. Avance quando quiser aproximar o Brasil.',
    'Aguarde a entrada dos cinco indicadores. O faturamento turístico do Pará cresceu 5,6% de janeiro a outubro de 2025 frente ao mesmo período de 2024.',
    'Mostre o Pará separado do mapa brasileiro. O ponto luminoso indica Belém.',
    'Em 2024, foram pouco mais de 1,2 milhão de visitantes. O valor é arredondado.',
    'Em 2025, foram 1.574.766 turistas. O crescimento divulgado pela Setur e pelo Dieese foi de 30,6%.',
    'Explique a participação nacional e internacional. Ao avançar, relacione o crescimento ao contexto econômico apresentado no próximo slide.'
  ];
  const html=`<div class="journey" data-phase="0">
    <div class="journey-atmosphere" aria-hidden="true"><div class="opening-aurora"><canvas></canvas></div></div>
    <div class="journey-map" aria-hidden="true"></div>
    <h1 class="journey-earth-title">O mundo está descobrindo a Amazônia.</h1>
    <div class="tourism-states" hidden>
      <h1>O turismo cresce pelo Brasil</h1>
      <svg class="tourism-leaders" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
        ${tourismStates.map(({label:[x,y],color})=>`<line x2="${x}" y2="${y}" vector-effect="non-scaling-stroke" style="--uf-color:${color}" hidden />`).join('')}
      </svg>
      ${tourismStates.map(({name,percent,label:[x,y],color})=>`
        <div class="tourism-state" style="--label-x:${x}%;--label-y:${y}%;--uf-color:${color}" hidden>
          <i aria-hidden="true"></i><span><b>${name}</b><strong>${percent}</strong></span>
        </div>`).join('')}
      <p class="tourism-source">Faturamento turístico por UF · Jan–out/2025 vs. jan–out/2024 · <a href="https://www.gov.br/turismo/pt-br/assuntos/noticias/turismo-brasileiro-registra-novo-recorde-historico-e-fatura-r-185-2-bilhoes-de-janeiro-a-outubro-de-2025" target="_blank" rel="noopener">FecomercioSP/IBGE, via Ministério do Turismo</a></p>
    </div>
    <h1 class="journey-para-title" hidden>Crescimento turístico: 2024, 2025 e 2026</h1>
    <div class="journey-metrics" aria-hidden="true">
      <h1 class="journey-data-title">Visitantes no Pará</h1>
      <article class="journey-year year-previous">
        <h2>2024</h2><strong data-counter="short" aria-label="Mais de 1,2 milhão">1,2 milhão+</strong>
        <span>Visitantes no Pará · valor aproximado</span><i class="journey-bar" style="--bar:${proportion}"></i>
      </article>
      <article class="journey-year year-current" aria-hidden="true">
        <h2>2025</h2><strong data-counter="${total}">${format.format(total)}</strong>
        <span>Turistas no Pará</span><i class="journey-bar" style="--bar:1"></i>
      </article>
      <div class="journey-growth" aria-hidden="true"><strong>+30,6%</strong><span>em relação a 2024</span></div>
      <p class="journey-2024-comment">O turismo já movimentava um grande fluxo de pessoas pelo estado.</p>
    </div>
    <div class="journey-origin" hidden aria-hidden="true">
      <div class="journey-origin-grid">
        <div class="journey-donut" style="--national:${national/total*100}%">
          <canvas width="418" height="418" role="img" aria-label="Gráfico de turistas nacionais e internacionais"></canvas>
          <div class="journey-donut-center"><strong>1,57 mi</strong><span>Turistas</span></div>
        </div>
        <div class="journey-legend">
          <div><h2>Turistas nacionais</h2><strong data-counter="${national}">${format.format(national)}</strong><p>${percent.format(national/total)} do total</p></div>
          <div><h2>Turistas internacionais</h2><strong data-counter="${international}">${format.format(international)}</strong><p>${percent.format(international/total)} do total</p></div>
        </div>
      </div>
    </div>
    <p class="journey-source" aria-hidden="true">Fonte dos dados turísticos · Setur-PA, em parceria com o Dieese.</p>
  </div>`;

  function mount(scene) {
    const root=scene.querySelector('.journey');
    const geoHost=root.querySelector('.journey-map');
    const earthTitle=root.querySelector('.journey-earth-title');
    const stateLayer=root.querySelector('.tourism-states');
    const stateLabels=[...stateLayer.querySelectorAll('.tourism-state')];
    const stateLeaders=[...stateLayer.querySelectorAll('.tourism-leaders line')];
    let map;
    try {map=journeyMap.create(geoHost,(i,x,y)=>{
      stateLabels[i].style.setProperty('--point-x',x.toFixed(2)+'%');
      stateLabels[i].style.setProperty('--point-y',y.toFixed(2)+'%');
      stateLeaders[i].setAttribute('x1',x.toFixed(2));
      stateLeaders[i].setAttribute('y1',y.toFixed(2));
    });} catch {geoHost.classList.remove('journey-webgl');}
    const atmosphere=aurora.mount(root.querySelector('.opening-aurora'),{maxWidth:490});
    const motion=matchMedia('(prefers-reduced-motion: reduce)');
    const chartCanvas=root.querySelector('.journey-donut canvas');
    const origin=root.querySelector('.journey-origin');
    const oldCard=root.querySelector('.year-previous');
    let activePhase=-1, timeline, chart;
    function revealState(i){
      stateLabels[i-1]?.classList.remove('is-current');
      stateLabels[i].hidden=false;
      stateLabels[i].classList.add('is-current');
      stateLeaders[i].removeAttribute('hidden');
      map?.show(1,tourismStates[i].code);
      if(i===stateLabels.length-1)root.dataset.settled='true';
    }
    function revealMap(){
      if(activePhase!==1)return;
      if(motion.matches||!window.gsap){
        stateLayer.hidden=false;
        stateLabels.forEach((_,i)=>revealState(i));
        return;
      }
      const heading=stateLayer.querySelector('h1');
      const delay=geoHost.classList.contains('journey-webgl')?0:.85;
      timeline=gsap.timeline({delay});
      timeline.call(()=>{stateLayer.hidden=false;})
        .fromTo(heading,{autoAlpha:0,y:12},{autoAlpha:1,y:0,duration:.42,clearProps:'opacity,visibility,transform'},0);
      stateLabels.forEach((_,i)=>timeline.call(()=>revealState(i),[],.28+i*.48));
    }
    function count(element,at){
      const rounded=element.dataset.counter==='short';
      const value={n:0}, end=rounded?1.2:Number(element.dataset.counter);
      timeline.to(value,{n:end,duration:.8,ease:'power2.out',onUpdate(){
        element.textContent=rounded?value.n.toFixed(1).replace('.',',')+' milhão'+(value.n===end?'+':''):format.format(Math.round(value.n));
      }},at);
    }
    function show(step){
      if(step===activePhase) return;
      const previous=activePhase;
      const before=previous===3&&step===4?oldCard.getBoundingClientRect():null;
      timeline?.kill();
      if(window.gsap) gsap.set(root.querySelectorAll('.journey-data-title,.journey-year,.journey-source,.journey-growth,.journey-bar,.journey-origin h1,.journey-legend > div,.journey-donut-center'),{clearProps:'opacity,transform,transformOrigin'});
      for(const element of root.querySelectorAll('[data-counter]')){
        element.textContent=element.dataset.counter==='short'?'1,2 milhão+':format.format(Number(element.dataset.counter));
      }
      chart?.destroy();chart=undefined;
      activePhase=step;
      root.dataset.phase=step;
      origin.hidden=step!==5;
      root.dataset.settled='false';
      stateLayer.hidden=true;
      for(const label of stateLabels){
        label.hidden=true;
        label.classList.remove('is-current');
      }
      for(const line of stateLeaders)line.setAttribute('hidden','');
      const paraTitle=root.querySelector('.journey-para-title');
      earthTitle.hidden=step!==0;
      paraTitle.hidden=step!==2;
      if(window.gsap) gsap.set([earthTitle,paraTitle],{clearProps:'opacity,transform'});
      root.querySelector('.journey-data-title').textContent=step===4?'2025: um salto no turismo':'2024: o ponto de partida';
      for(const [selector,visible] of [['.journey-metrics',step===3||step===4],['.journey-origin',step===5],['.journey-source',step>=3],['.year-current',step===4],['.journey-growth',step===4]]){
        root.querySelector(selector).setAttribute('aria-hidden',String(!visible));
      }
      if(step===1){
        if(map) map.show(step,'',revealMap);
        else revealMap();
        return;
      }
      map?.show(step);
      const animate=window.gsap&&!motion.matches;
      const canChart=step===5&&window.Chart;
      root.classList.toggle('chart-native',Boolean(canChart));
      if(canChart){
        chart=new Chart(chartCanvas,{
          type:'doughnut',
          data:{labels:['Nacionais','Internacionais'],datasets:[{data:[national,international],backgroundColor:['#ff9638','#19c5e5'],borderWidth:0}]},
          options:{responsive:false,devicePixelRatio:Math.min(devicePixelRatio,1.5),events:[],cutout:'74%',
            animation:animate?{animateRotate:true,duration:950,easing:'easeOutCubic'}:false,
            plugins:{legend:{display:false},tooltip:{enabled:false}}}
        });
      }
      if(!animate) {root.dataset.settled='true';return;}
      timeline=gsap.timeline({
        defaults:{ease:'power3.out',clearProps:'opacity,transform'},
        onComplete:()=>{root.dataset.settled='true';}
      });
      if(step===2) timeline.fromTo(paraTitle,{opacity:0,y:12},{opacity:1,y:0,duration:.46},1.16);
      if(step===0) timeline.fromTo(earthTitle,{opacity:0,y:16},{opacity:1,y:0,duration:.75},.36);
      if(step===3){
        timeline.fromTo(['.journey-data-title',oldCard,'.journey-source'].map(node=>typeof node==='string'?root.querySelector(node):node),{opacity:0,y:34,scale:.97},{opacity:1,y:0,scale:1,duration:.62,stagger:.12},.12);
        count(oldCard.querySelector('strong'),.25);
      }
      if(step===4){
        if(before){
          const after=oldCard.getBoundingClientRect();
          const ratio=root.getBoundingClientRect().width/root.offsetWidth;
          timeline.fromTo(oldCard,{x:(before.left-after.left)/ratio,y:(before.top-after.top)/ratio,scale:before.width/after.width,transformOrigin:'top left'},{x:0,y:0,scale:1,duration:.53},0);
        }
        timeline.fromTo(root.querySelector('.year-current'),{opacity:0,y:40},{opacity:1,y:0,duration:.59},.15)
          .fromTo(root.querySelector('.journey-growth'),{opacity:0,y:16,scale:.95},{opacity:1,y:0,scale:1,duration:.66},.43);
        timeline.fromTo(root.querySelectorAll('.journey-bar'),{scaleX:0},{scaleX:1,duration:.66,stagger:.12,clearProps:'transform'},.28);
        count(root.querySelector('.year-current strong'),.20);
      }
      if(step===5){
        timeline.fromTo(root.querySelectorAll('.journey-origin h1,.journey-legend > div,.journey-donut-center'),{opacity:0,y:15},{opacity:1,y:0,stagger:.14,duration:.6},.09);
        root.querySelectorAll('.journey-legend strong').forEach((element,i)=>count(element,.24+i*.12));
      }
    }
    return {
      show,
      pause(){timeline?.kill();chart?.stop();map?.pause();atmosphere.pause();},
      dispose(){chart?.destroy();map?.dispose();atmosphere.dispose();}
    };
  }
  return {html, mount, labels, notes};
})();

