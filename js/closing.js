'use strict';

const closing=(()=>{
  const comparison='Que a moeda mais importante de um turista, quando ele vem conhecer nossa cidade, não é o dinheiro.';
  const proposal='E é com essa proposta que surge o BelémNaMão: tornar a experiência de cada pessoa a melhor possível, ajudando ela a economizar uma moeda que não tem preço...';
  const stills=['moeda','ampulheta','camera'];
  const slide={
    id:'encerramento',chapter:'Encerramento',label:'O seu tempo.',steps:3,
    stepLabels:['A moeda','O tempo','A proposta do BelémNaMão','Perguntas?'],
    stepNotes:[
      'Durante toda a concepção do BelémNaMão, a gente chegou a uma conclusão:',
      comparison+' É o tempo.',
      proposal+' O seu tempo.',
      'Perguntas?'
    ],
    html:`<div class="closing">
      <div class="closing-photo" aria-hidden="true" hidden><div></div></div>
      <div class="closing-object" aria-hidden="true" hidden>
        <img class="closing-still" alt="" width="680" height="498">
        <canvas class="closing-canvas"></canvas>
      </div>
      <section class="closing-phase closing-opening" hidden>
        <h1>Durante toda a concepção do BelémNaMão,<br> chegamos a uma conclusão.</h1>
      </section>
      <section class="closing-phase closing-comparison" hidden>
        <p>${comparison}</p>
        <h1>É o <em>tempo.</em></h1>
      </section>
      <section class="closing-phase closing-proposal" hidden>
        <p>${proposal}</p>
        <h1>O seu <em>tempo.</em></h1>
      </section>
      <section class="closing-phase closing-questions" hidden>
        <h1>Projeto BelémNaMão</h1>
        <p>Perguntas?</p>
      </section>
    </div>`
  };

  function mount(root){
    const phases=[...root.querySelectorAll('.closing-phase')];
    const photo=root.querySelector('.closing-photo');
    const object=root.querySelector('.closing-object');
    const still=object.querySelector('img');
    const motion=matchMedia('(prefers-reduced-motion: reduce)');
    const events=new AbortController();
    let model,timeline,shown=-1,target=-1,active=true;
    const forwardProps={opacity:1,y:0,clipPath:'inset(-15% -10% -18% -10%)'};

    function commit(index){
      shown=index;
      root.dataset.closingPhase=index;
      phases.forEach((phase,i)=>{phase.hidden=i!==index;});
      photo.hidden=index<stills.length;
      object.hidden=!photo.hidden;
      if(object.hidden){model?.show(-1);return;}
      still.src='assets/images/encerramento/'+stills[index]+'.webp';
      model??=closingModel.mount(object.querySelector('canvas'));
      model.show(index);
    }

    function pieces(index){
      const phase=phases[index];
      return [phase,index<stills.length?object:photo];
    }

    function reset(){
      timeline?.kill();
      if(window.gsap)gsap.set([
        ...phases,photo,object,...root.querySelectorAll('.closing-phase :is(h1,p)')
      ],{clearProps:'opacity,visibility,transform,clipPath'});
    }

    function show(index){
      if(index===target||!active)return;
      target=index;
      reset();
      if(!window.gsap||motion.matches){commit(index);return;}
      const previous=shown;
      const at=previous<0?0:.36;
      timeline=gsap.timeline({defaults:{ease:'power2.inOut'}});
      if(previous>=0){
        if(previous===0)model?.slowCoin();
        timeline.to(pieces(previous),{opacity:0,y:previous===1?-12:0,duration:at},0);
      }
      timeline.call(()=>{
        if(previous>=0)gsap.set(pieces(previous),{clearProps:'opacity,transform'});
        commit(index);
        gsap.set(phases[index].querySelectorAll('h1,p'),{opacity:0});
        gsap.set(index<stills.length?object:photo,{opacity:0});
      },[],at);
      const visual=index<stills.length?object:photo;
      timeline.to(visual,{opacity:1,duration:visual===object?.55:.8,clearProps:'opacity'},at);
      const heading=phases[index].querySelector('h1');
      const lead=phases[index].querySelector('p');
      const reveal=(node,offset,duration=.65)=>timeline.fromTo(node,
        {opacity:0,y:14,clipPath:'inset(-15% 100% -18% 0)'},
        {...forwardProps,duration,clearProps:'opacity,transform,clipPath',immediateRender:false,ease:'power3.out'},
        at+offset);
      if(lead)reveal(lead,index===stills.length?.23:0,.55);
      reveal(heading,index===1||index===2?.28:0);
    }
    motion.addEventListener('change',()=>{
      if(active&&motion.matches&&target>=0){reset();commit(target);}
    },{signal:events.signal});
    return {
      show,
      pause(){active=false;events.abort();timeline?.kill();model?.pause();},
      dispose(){model?.dispose();}
    };
  }
  return {slide,mount};
})();
