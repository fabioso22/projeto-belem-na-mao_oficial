'use strict';

const mosqueiro = (() => {
  const title='BelémNaMão';
  const html=`<div class="mosqueiro-opening">
    <div class="mosqueiro-camera" aria-hidden="true">
      <img src="assets/images/Avenida Presidente Vargas ao entardecer.png" alt="" class="mosqueiro-layer" width="1672" height="941" decoding="async">
    </div>
    <div class="mosqueiro-grade" aria-hidden="true"></div>
    <div class="mosqueiro-dust" aria-hidden="true">${Array.from({length:22},(_,i)=>{
      const x=i%2===0?8+(i*17)%22:70+(i*13)%24;
      return `<i style="--x:${x}%;--y:${13+(i*43)%73}%;--size:${1+i%3}px;--duration:${12+i%8}s;--delay:${-i*.71}s"></i>`;
    }).join('')}</div>
    <div class="mosqueiro-copy">
      <h1 data-reflection="${title}">${title}</h1>
      ${opening.startButton}
    </div>
    <div class="mosqueiro-curtain mosqueiro-curtain-top" aria-hidden="true"></div>
    <div class="mosqueiro-curtain mosqueiro-curtain-bottom" aria-hidden="true"></div>
  </div>`;

  function mount(scene){
    const root=scene.querySelector('.mosqueiro-opening');
    const camera=root.querySelector('.mosqueiro-camera');
    const image=camera.querySelector('img');
    const title=root.querySelector('h1');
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
    }

    function syncMotion(){
      if(!motion.matches) {ambient();return;}
      root.classList.remove('has-opening-motion','is-closed');
      intro?.kill();
      environment?.kill();
      environment=undefined;
      button.inert=false;
      if(window.gsap) gsap.set([camera,title,button,...curtains],{clearProps:'all'});
    }

    document.addEventListener('visibilitychange',syncVisibility,{signal:events.signal});
    motion.addEventListener('change',syncMotion,{signal:events.signal});
    if(animated) {
      image.decode().catch(()=>{}).then(()=>{
        if(events.signal.aborted) return;
        if(motion.matches) {syncMotion();return;}
        intro=gsap.timeline({paused:document.hidden,onComplete:()=>{
          root.classList.remove('has-opening-motion','is-closed');
          gsap.set([title,button],{clearProps:'all'});
          button.inert=false;
        }});
        intro.to(curtains[0],{yPercent:-102,duration:1.72,ease:'power3.inOut'},.12)
          .to(curtains[1],{yPercent:102,duration:1.72,ease:'power3.inOut'},.12)
          .call(()=>root.classList.remove('is-closed'),[],.83)
          .fromTo(title,{clipPath:'inset(-10% 100% -12% 0)',opacity:0,y:12},
            {clipPath:'inset(-10% -10% -12% 0)',opacity:1,y:0,duration:.92,ease:'power3.out'},1.16)
          .fromTo(title,{'--glint':'125%','--glint-opacity':.42},{'--glint':'-35%',duration:.91,ease:'sine.inOut'},1.69)
          .to(title,{'--glint-opacity':0,duration:.18},2.48)
          .fromTo(button,{autoAlpha:0,y:10},{autoAlpha:1,y:0,duration:.5,ease:'power2.out'},2.22);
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

