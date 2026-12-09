'use strict';

const mosqueiro = (() => {
  const path='assets/images/mosqueiro/';
  const layers=[
    ['01_CENA_COMPLETA.png',0,0],
    ['02_CEU.png',-.8,-.6],
    ['03_AGUA.png',.6,.25],
    ['04_AREIA.png',1.15,.75],
    ['05_VEGETACAO_ESQUERDA.png',-1.45,.55],
    ['06_VEGETACAO_DIREITA.png',1.65,.65],
    ['07_PRIMEIRO_PLANO.png',-2.35,1.2]
  ];
  const title='BelémNaMão';
  const html=`<div class="mosqueiro-opening">
    <div class="mosqueiro-camera" aria-hidden="true">${layers.map(([file],index)=>
      `<img src="${path}${file}" alt="" class="mosqueiro-layer ${index===1?'mosqueiro-sky':''}" width="1920" height="1080" decoding="async">`).join('')}</div>
    <div class="mosqueiro-grade" aria-hidden="true"></div>
    <div class="mosqueiro-dust" aria-hidden="true">${Array.from({length:22},(_,i)=>{
      const x=i%2===0?8+(i*17)%22:70+(i*13)%24;
      return `<i style="--x:${x}%;--y:${13+(i*43)%73}%;--size:${1+i%3}px;--duration:${12+i%8}s;--delay:${-i*.71}s"></i>`;
    }).join('')}</div>
    <div class="mosqueiro-copy">
      <h1 data-reflection="${title}">${title}</h1>
      <p>Mais tempo conhecendo Belém. Menos tempo procurando lugares.</p>
      ${opening.startButton}
    </div>
    <div class="mosqueiro-curtain mosqueiro-curtain-top" aria-hidden="true"></div>
    <div class="mosqueiro-curtain mosqueiro-curtain-bottom" aria-hidden="true"></div>
  </div>`;

  function mount(scene){
    const root=scene.querySelector('.mosqueiro-opening');
    const camera=root.querySelector('.mosqueiro-camera');
    const images=[...camera.querySelectorAll('img')];
    const title=root.querySelector('h1');
    const line=root.querySelector('p');
    const button=root.querySelector('[data-opening-start]');
    const curtains=root.querySelectorAll('.mosqueiro-curtain');
    const motion=matchMedia('(prefers-reduced-motion: reduce)');
    const events=new AbortController();
    const animated=Boolean(window.gsap)&&!motion.matches;
    let intro, environment;
    if(animated) {
      root.classList.add('has-opening-motion','is-closed');
      button.inert=true;
    }

    function syncVisibility(){
      root.classList.toggle('is-paused',document.hidden);
      intro?.paused(document.hidden);
      environment?.paused(document.hidden);
    }

    function ambient(){
      if(!window.gsap||motion.matches||events.signal.aborted||environment) return;
      environment=gsap.timeline({repeat:-1,yoyo:true,paused:document.hidden,defaults:{duration:15,ease:'sine.inOut'}});
      environment.to(camera,{scale:1.092},0);
      images.forEach((image,index)=>{
        const [,x,y]=layers[index];
        if(x||y) environment.to(image,{x,y},0);
      });
    }

    function syncMotion(){
      if(!motion.matches) {ambient();return;}
      root.classList.remove('has-opening-motion','is-closed');
      intro?.kill();
      environment?.kill();
      environment=undefined;
      button.inert=false;
      if(window.gsap) gsap.set([camera,...images,title,line,button,...curtains],{clearProps:'all'});
    }

    document.addEventListener('visibilitychange',syncVisibility,{signal:events.signal});
    motion.addEventListener('change',syncMotion,{signal:events.signal});
    if(animated) {
      Promise.allSettled(images.map(image=>image.decode())).then(()=>{
        if(events.signal.aborted) return;
        if(motion.matches) {syncMotion();return;}
        intro=gsap.timeline({paused:document.hidden,onComplete:()=>{
          root.classList.remove('has-opening-motion','is-closed');
          gsap.set([title,line,button],{clearProps:'all'});
          button.inert=false;
        }});
        intro.to(curtains[0],{yPercent:-102,duration:1.72,ease:'power3.inOut'},.12)
          .to(curtains[1],{yPercent:102,duration:1.72,ease:'power3.inOut'},.12)
          .call(()=>root.classList.remove('is-closed'),[],.83)
          .fromTo(title,{clipPath:'inset(-10% 100% -12% 0)',opacity:0,y:12},
            {clipPath:'inset(-10% -10% -12% 0)',opacity:1,y:0,duration:.92,ease:'power3.out'},1.16)
          .fromTo(title,{'--glint':'125%','--glint-opacity':.42},{'--glint':'-35%',duration:.91,ease:'sine.inOut'},1.69)
          .to(title,{'--glint-opacity':0,duration:.18},2.48)
          .fromTo(line,{opacity:0,y:12},{opacity:1,y:0,duration:.69,ease:'power2.out'},1.94)
          .fromTo(button,{autoAlpha:0,y:10},{autoAlpha:1,y:0,duration:.5,ease:'power2.out'},2.54);
        ambient();
      });
    }
    syncVisibility();

    return {pause(){
      events.abort();
      intro?.kill();
      environment?.kill();
      root.classList.add('is-paused');
    }};
  }
  return {html,mount};
})();

