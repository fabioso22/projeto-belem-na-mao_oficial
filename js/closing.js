'use strict';

const closing=(()=>{
  const comparison='Que a moeda mais importante de um turista, quando ele vem conhecer nossa cidade, não é o dinheiro.';
  const proposal='E é com essa proposta que surge o BelémNaMão: tornar a experiência de cada pessoa a melhor possível, ajudando ela a economizar uma moeda que não tem preço...';
  const tagline='Mais tempo conhecendo Belém. Menos tempo procurando lugares.';
  const props=[
    {file:'camera',model:2},
    {file:'moeda',model:0},
    {file:'ampulheta',model:1}
  ];
  const slide={
    id:'encerramento',chapter:'Encerramento',label:'O seu tempo.',steps:3,
    stepLabels:['A concepção','A moeda','A proposta do BelémNaMão','Perguntas?'],
    stepNotes:[
      'Durante toda a concepção do BelémNaMão, a gente chegou a uma conclusão:',
      comparison,
      proposal,
      tagline+' Perguntas?'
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
      </section>
      <section class="closing-phase closing-proposal" hidden>
        <p>${proposal}</p>
        <h1>É o <em>tempo.</em></h1>
      </section>
      <section class="closing-phase closing-questions" hidden>
        <h1>Projeto BelémNaMão</h1>
        <p class="closing-tagline">${tagline}</p>
        <p class="closing-prompt glass-start">Perguntas?</p>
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
      const prop=props[index];
      photo.hidden=Boolean(prop);
      object.hidden=!prop;
      if(!prop){model?.show(-1);return;}
      still.src='assets/images/encerramento/'+prop.file+'.webp';
      model??=closingModel.mount(object.querySelector('canvas'));
      model.show(prop.model);
    }

    function pieces(index){
      const phase=phases[index];
      return [phase,props[index]?object:photo];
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
        if(props[previous]?.file==='moeda')model?.slowCoin();
        timeline.to(pieces(previous),{opacity:0,y:previous===1?-12:0,duration:at},0);
      }
      const visual=props[index]?object:photo;
      const copy=[...phases[index].querySelectorAll('h1,p')];
      timeline.call(()=>{
        if(previous>=0)gsap.set(pieces(previous),{clearProps:'opacity,transform'});
        commit(index);
        gsap.set(copy,{opacity:0});
        gsap.set(visual,{opacity:0});
      },[],at);
      timeline.to(visual,{opacity:1,duration:props[index] ? .55 : .8,clearProps:'opacity'},at);
      copy.forEach((node,i)=>{
        if(node.classList.contains('closing-prompt')){
          timeline.fromTo(node,{autoAlpha:0,y:10},
            {autoAlpha:1,y:0,duration:.5,clearProps:'opacity,visibility,transform',immediateRender:false,ease:'power2.out'},
            at+i*.15);
          return;
        }
        timeline.fromTo(node,{opacity:0,y:14,clipPath:'inset(-15% 100% -18% 0)'},
          {...forwardProps,duration:.6,clearProps:'opacity,transform,clipPath',immediateRender:false,ease:'power3.out'},
          at+i*.15);
      });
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
