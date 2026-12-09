'use strict';

const opening = (() => {
  const effects = new WeakMap();
  const startButton = `<button type="button" class="glass-start" data-opening-start>Começar apresentação
        <svg aria-hidden="true" viewBox="0 0 48 48" width="42" height="42">
          <defs><linearGradient id="glass-play" x2="0.2" y2="1"><stop stop-color="#fff4d8"/><stop offset=".46" stop-color="#ffd881"/><stop offset="1" stop-color="#ff7f3c"/></linearGradient></defs>
          <circle cx="24" cy="25" r="18" fill="#8c251a" fill-opacity=".67"/>
          <circle cx="24" cy="23" r="18" fill="none" stroke="#ffe2b0" stroke-opacity=".58"/>
          <path d="M19 15Q18 14 18 16V31Q18 33 20 32L32 25Q34 24 32 22Z" fill="#8f2918" transform="translate(0 2)"/>
          <path d="M19 15Q18 14 18 16V31Q18 33 20 32L32 25Q34 24 32 22Z" fill="url(#glass-play)"/>
          <path d="M10 19A15 15 0 0 1 21 9" fill="none" stroke="#fff1ce" stroke-opacity=".8" stroke-width="2" stroke-linecap="round"/>
        </svg>
      </button>`;
  const glass = `<div class="opening-glass">
    <div class="glass-light" aria-hidden="true">
      <div class="opening-aurora"><canvas></canvas></div>
    </div>
    <div class="glass-art">
      <img src="assets/orla-belem.png" alt="Diorama da orla de Belém com um marcador de localização de vidro laranja">
    </div>
    <div class="glass-copy">
      <span class="glass-kicker">TURISMO EM BELÉM E NO PARÁ</span>
      <h1>Belém<span>NaMão</span></h1>
      <p>Descubra Belém.<br>Planeje sua viagem.</p>
      ${startButton}
    </div>
  </div>`;

  function animate(scene) {
    effects.set(scene,aurora.mount(scene.querySelector('.opening-aurora')));
    const art = scene.querySelector('.glass-art');
    if (!art || !window.gsap || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const ease = 'power3.out';
    gsap.timeline({defaults:{ease,clearProps:'opacity,transform,clipPath'}})
      .from(scene.querySelector('.glass-light'),{opacity:0,duration:.8},0)
      .from(art,{opacity:0,x:43,y:25,scale:.94,duration:1.15},.08)
      .from(scene.querySelector('.glass-kicker'),{opacity:0,y:8,duration:.55},.2)
      .from(scene.querySelector('h1'),{clipPath:'inset(0 100% -10% 0)',y:14,duration:.86},.25)
      .from(scene.querySelector('p'),{opacity:0,y:12,duration:.6},.57)
      .from(scene.querySelector('.glass-start'),{opacity:0,y:12,duration:.55},.72);

    const point = gsap.quickTo(art,'x',{duration:.7,ease});
    const depth = gsap.quickTo(art,'y',{duration:.7,ease});
    const canvas = scene.querySelector('.opening-glass');
    canvas.addEventListener('pointermove', event => {
      if (event.pointerType !== 'mouse') return;
      const rect = canvas.getBoundingClientRect();
      point(((event.clientX - rect.left) / rect.width - .5) * 15);
      depth(((event.clientY - rect.top) / rect.height - .5) * 11);
    });
    canvas.addEventListener('pointerleave', () => {point(0);depth(0);});
  }

  return {
    startButton,
    html:glass, animate,
    pause:scene => effects.get(scene)?.pause(),
    dispose:scene => {effects.get(scene)?.dispose(); effects.delete(scene);}
  };
})();

