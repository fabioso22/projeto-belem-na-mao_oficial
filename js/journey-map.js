'use strict';

const journeyMap = (() => {
  const radians = Math.PI/180;
  const center = [-54,-13];
  const belem = [-48.4902,-1.4558];
  const regions = [
    {color:'#f89b50',codes:['11','12','13','14','15','16','17']},
    {color:'#f8bf72',codes:['21','22','23','24','25','26','27','28','29']},
    {color:'#e87954',codes:['50','51','52','53']},
    {color:'#41c6d8',codes:['31','32','33','35']},
    {color:'#78e5f4',codes:['41','42','43']}
  ];
  const regionIndex=code=>regions.findIndex(region=>region.codes.includes(code));
  const tourismStates=[
    {code:'15',name:'Pará',percent:'+5,6%',point:[-52,-4.7],label:[37,27]},
    {code:'29',name:'Bahia',percent:'+9,6%',point:[-41.6,-12.25],label:[72,36]},
    {code:'53',name:'Distrito Federal',percent:'+5,8%',point:[-47.85,-15.78],label:[32,58]},
    {code:'32',name:'Espírito Santo',percent:'+9,3%',point:[-40.62,-19.45],label:[74,64]},
    {code:'43',name:'Rio Grande do Sul',percent:'+13,5%',point:[-53.45,-29.9],label:[38,83]}
  ].map(state=>({...state,color:regions[regionIndex(state.code)].color}));
  const tourismCodes=new Set(tourismStates.map(state=>state.code));
  const xy = ([lon,lat]) => [(lon-center[0])*.096,(lat-center[1])*.098];
  const loops = (features,action) => features.forEach(item => item.polygons.forEach(polygon => action(polygon,item)));

  function fallback(host) {
    const path = polygon => polygon.map(ring => ring.map((point,i) => {
      const [x,y]=xy(point);
      return (i?'L':'M')+x.toFixed(3)+' '+(-y).toFixed(3);
    }).join(' ')+'Z').join('');
    const [x,y]=xy(belem);
    const earth = [];
    loops(journeyGeography.world, polygon => {
      for(const ring of polygon) {
        let line='', visible=false;
        for(const [lon,lat] of ring) {
          const a=(lon+55)*radians,b=lat*radians;
          const front=Math.cos(a)*Math.cos(b)>0;
          if(front) line+=(visible?'L':'M')+(Math.cos(b)*Math.sin(a)*92).toFixed(1)+' '+(-Math.sin(b)*92).toFixed(1);
          visible=front;
        }
        earth.push(line);
      }
    });
    const states=[];
    loops(journeyGeography.states,(polygon,item) => {
      const index=regionIndex(item.code);
      states.push('<path class="'+(item.code==='15'?'para-outline':'state-outline')+
        '" data-uf="'+item.code+'" style="--region:'+regions[index].color+';--order:'+index+'" d="'+path(polygon)+'"/>');
    });
    host.innerHTML='<svg class="journey-earth-flat" viewBox="-103 -103 206 206"><circle r="93"/><path d="'+earth.join(' ')+'"/></svg>'+
      '<svg class="journey-map-flat" viewBox="-2.5 -2.4 5 5">'+states.join('')+'<circle class="para-marker" cx="'+x+'" cy="'+(-y)+'" r=".052"/></svg>';
  }

  function create(host,positionPin) {
    fallback(host);
    const atlas=host.querySelector('.journey-map-flat');
    function showFallback(phase,focus) {
      for(const outline of atlas.querySelectorAll('.is-current'))outline.classList.remove('is-current');
      if(phase!==1)return;
      for(const outline of atlas.querySelectorAll('[data-uf="'+focus+'"]'))outline.classList.add('is-current');
      const {x,y,width,height}=atlas.viewBox.baseVal;
      const w=host.clientWidth,h=host.clientHeight;
      const scale=Math.min(w/width,h/height);
      tourismStates.forEach(({point},i)=>{
        const [px,py]=xy(point);
        positionPin(i,50+(px-x-width/2)*scale/w*100,50+(-py-y-height/2)*scale/h*100);
      });
    }
    const flat={
      show(step,focus,onReady){showFallback(step,focus);onReady?.();},
      pause(){},dispose(){}
    };
    if (!window.THREE) return flat;
    const T=window.THREE;
    const canvas=document.createElement('canvas');
    const context=canvas.getContext('webgl2',{alpha:true,antialias:true}) ||
      canvas.getContext('webgl',{alpha:true,antialias:true});
    if (!context) return flat;
    let renderer;
    try{renderer=new T.WebGLRenderer({canvas,context,alpha:true,antialias:true});}
    catch{return flat;}
    renderer.setClearColor(0,0);
    renderer.setPixelRatio(1);
    host.append(canvas);
    host.classList.add('journey-webgl');
    const scene=new T.Scene();
    const camera=new T.PerspectiveCamera(34,1424/682,.1,80);
    camera.position.set(0,0,9);
    const lighting=new T.HemisphereLight(0xbceafa,0x26162a,1.7);
    scene.add(lighting);
    for(const [color,power,x,y,z] of [[0xffa653,15,-3,4,5],[0x42ddff,11,4,-3,3]]) {
      const light=new T.PointLight(color,power,25,1.4);
      light.position.set(x,y,z);
      scene.add(light);
    }

    const textures=[];
    function earthTexture(bright) {
      const image=document.createElement('canvas');
      image.width=2048; image.height=1024;
      const ctx=image.getContext('2d');
      ctx.fillStyle=bright?'#071522':'#082535';
      ctx.fillRect(0,0,image.width,image.height);
      ctx.strokeStyle='#6cb9ce26';ctx.lineWidth=1;
      for(let i=1;i<12;i++){ctx.beginPath();ctx.moveTo(i*image.width/12,0);ctx.lineTo(i*image.width/12,image.height);ctx.stroke();}
      for(let i=1;i<6;i++){ctx.beginPath();ctx.moveTo(0,i*image.height/6);ctx.lineTo(image.width,i*image.height/6);ctx.stroke();}
      loops(journeyGeography.world,(polygon,item) => {
        ctx.beginPath();
        for(const ring of polygon) {
          ring.forEach(([lon,lat],i)=>ctx[i?'lineTo':'moveTo']((lon+180)*image.width/360,(90-lat)*image.height/180));
          ctx.closePath();
        }
        const brazil=bright&&item.code==='BRA';
        ctx.fillStyle=brazil?'#c06a28':bright?'#142d3f':'#224c62';
        ctx.strokeStyle=brazil?'#ffd58c':bright?'#365668':'#68a9bb';
        ctx.lineWidth=brazil?4:1.3;
        ctx.fill('evenodd');ctx.stroke();
      });
      const texture=new T.CanvasTexture(image);
      texture.colorSpace=T.SRGBColorSpace;
      textures.push(texture);
      return texture;
    }

    const earth=new T.Group();
    const planetMaterial=new T.MeshPhysicalMaterial({map:earthTexture(false),roughness:.39,clearcoat:.6,metalness:.17,transparent:true});
    const normalTexture=planetMaterial.map;
    const highlightTexture=earthTexture(true);
    earth.add(new T.Mesh(new T.SphereGeometry(1.92,64,40),planetMaterial));
    const haze=new T.ShaderMaterial({
      transparent:true,depthWrite:false,side:T.BackSide,blending:T.AdditiveBlending,
      uniforms:{amount:{value:1}},
      vertexShader:'varying vec3 n; varying vec3 v; void main(){vec4 p=modelViewMatrix*vec4(position,1.); v=normalize(-p.xyz); n=normalize(normalMatrix*normal); gl_Position=projectionMatrix*p;}',
      fragmentShader:'varying vec3 n; varying vec3 v; uniform float amount; void main(){float rim=pow(1.-abs(dot(normalize(n),normalize(v))),3.);gl_FragColor=vec4(.06,.62,.84,rim*.6*amount);}'
    });
    earth.add(new T.Mesh(new T.SphereGeometry(2.04,48,32),haze));
    scene.add(earth);

    const board=new T.Group(), para=new T.Group(), brazil=new T.Group(), divisions=new T.Group();
    board.rotation.set(-.37,-.12,-.055);
    board.add(brazil,divisions,para);scene.add(board);
    function material(warm) {
      return new T.MeshPhysicalMaterial({
        color:warm?0xe47d36:0x24839f,emissive:warm?0x9b300e:0x09323f,emissiveIntensity:.5,
        roughness:.27,metalness:.2,clearcoat:.9,transparent:true,opacity:0,depthWrite:true
      });
    }
    const body=material(false), bodyEdge=new T.LineBasicMaterial({color:0xffb86a,transparent:true,opacity:0});
    const states=material(false), stateEdge=new T.LineBasicMaterial({color:0x7ed6e5,transparent:true,opacity:0});
    const amber=material(true), paraEdge=new T.LineBasicMaterial({color:0xffc576,transparent:true,opacity:0});
    const regional=new T.Group();board.add(regional);
    const regionalStyles=regions.map(region=>{
      const surface=material(false);
      surface.color.set(region.color);
      surface.emissive.set(region.color);
      return {surface,edge:new T.LineBasicMaterial({color:region.color,transparent:true,opacity:0})};
    });
    const stateStyles=new Map(tourismStates.map(({code})=>{
      const region=regionIndex(code);
      const {surface,edge}=regionalStyles[region];
      return [code,{region,surface:surface.clone(),edge:edge.clone()}];
    }));
    function mesh(polygon,group,surface,edge,depth) {
      const shape=new T.Shape();
      polygon.forEach((ring,index)=>{
        const path=index===0?shape:new T.Path();
        ring.forEach((point,i)=>path[i?'lineTo':'moveTo'](...xy(point)));
        path.closePath();
        if(index) shape.holes.push(path);
      });
      const geometry=new T.ExtrudeGeometry(shape,{depth,bevelEnabled:true,bevelSize:.018,bevelThickness:.023,bevelSegments:2,steps:1});
      group.add(new T.Mesh(geometry,surface));
      const line=polygon[0].map(point=>new T.Vector3(...xy(point),depth+.024));
      group.add(new T.LineLoop(new T.BufferGeometry().setFromPoints(line),edge));
    }
    loops(journeyGeography.world.filter(item=>item.code==='BRA'),p=>mesh(p,brazil,body,bodyEdge,.19));
    loops(journeyGeography.states,(p,item)=>{
      if(item.code==='15') mesh(p,para,amber,paraEdge,.20);
      else mesh(p,divisions,states,stateEdge,.12);
      const {surface,edge}=stateStyles.get(item.code)||regionalStyles[regionIndex(item.code)];
      mesh(p,regional,surface,edge,.24);
    });
    const glowCanvas=document.createElement('canvas');
    glowCanvas.width=glowCanvas.height=64;
    const gc=glowCanvas.getContext('2d');
    const gradient=gc.createRadialGradient(32,32,0,32,32,32);
    gradient.addColorStop(0,'#ffffff'); gradient.addColorStop(.14,'#ffebbb');
    gradient.addColorStop(.32,'#ff983a80');gradient.addColorStop(1,'#ff983a00');
    gc.fillStyle=gradient;gc.fillRect(0,0,64,64);
    const glow=new T.CanvasTexture(glowCanvas);textures.push(glow);
    const marker=new T.Sprite(new T.SpriteMaterial({map:glow,transparent:true,depthWrite:false}));
    marker.position.set(...xy(belem),.31);marker.scale.setScalar(.32);para.add(marker);

    const state={spin:.11,globe:1,whole:0,others:0,featured:0,lift:0,paraScale:1,mapX:0,mapY:0,mapScale:.85,zoom:8.6,tilt:-.12,region:0};
    const pinPoints=tourismStates.map(({point})=>new T.Vector3(...xy(point),.27));
    const projected=new T.Vector3();
    let timeline,frame,last=0,elapsed=0,active=true,current=-1,resolution=1,slow=0,focus='',mapReady;
    function finishMap(){
      const ready=mapReady;
      mapReady=undefined;
      ready?.();
    }
    function draw(now=0) {
      if (!active||document.hidden) return;
      const delta=last?Math.min(.07,(now-last)/1000):0;last=now;elapsed+=delta;
      const animated=!matchMedia('(prefers-reduced-motion:reduce)').matches;
      if(delta>.026) slow++; else slow=Math.max(0,slow-1);
      if(slow>10&&resolution>.54){resolution*=.77;slow=0;resize();}
      if (animated) earth.rotation.y+=state.spin*delta;
      earth.rotation.x=state.tilt;
      earth.position.x=0;
      earth.visible=state.globe>.006;
      planetMaterial.opacity=state.globe; planetMaterial.depthWrite=state.globe>.95;
      haze.uniforms.amount.value=state.globe;
      camera.position.z=state.zoom;
      board.position.set(state.mapX,state.mapY,0);
      board.scale.setScalar(state.mapScale);
      brazil.visible=state.whole>.006; body.opacity=state.whole*.91;bodyEdge.opacity=state.whole*.94;
      regional.visible=state.region>.001;
      regionalStyles.forEach(({surface,edge},i)=>{
        const visible=T.MathUtils.clamp(state.region-i,0,1);
        surface.opacity=.80*visible;
        surface.emissiveIntensity=.15+.42*Math.max(0,1-Math.abs(state.region-i-.65));
        edge.opacity=.79*visible;
      });
      for(const [code,{region,surface,edge}] of stateStyles){
        const regional=regionalStyles[region];
        surface.opacity=regional.surface.opacity;
        surface.emissiveIntensity=code===focus?.9:regional.surface.emissiveIntensity;
        edge.opacity=regional.edge.opacity;
      }
      regional.children.forEach(part=>{part.visible=part.material.opacity>.004;});
      divisions.visible=state.others>.006;states.opacity=state.others*.85;stateEdge.opacity=state.others*.74;
      para.visible=state.featured>.006;amber.opacity=state.featured*.95;paraEdge.opacity=state.featured;
      para.scale.setScalar(state.paraScale);
      para.position.z=state.lift+(animated&&current>=2?.055*Math.sin(elapsed*1.3):0);
      marker.material.opacity=state.featured;marker.scale.setScalar(.32);
      renderer.render(scene,camera);
      if(current===1){
        pinPoints.forEach((point,i)=>{
          projected.copy(point).applyMatrix4(board.matrixWorld).project(camera);
          positionPin(i,(projected.x*.5+.5)*100,(.5-projected.y*.5)*100);
        });
      }
      if (animated) frame=requestAnimationFrame(draw);
    }
    function resize(){
      const rect=host.getBoundingClientRect();
      const width=Math.max(2,Math.min(1120,Math.round(rect.width*resolution)));
      const height=Math.max(2,Math.round(width*682/1424));
      renderer.setSize(width,height,false);
    }
    const motion=matchMedia('(prefers-reduced-motion: reduce)');
    function sync(){cancelAnimationFrame(frame);last=0;if(active&&!document.hidden){resize();draw(performance.now());}}
    const events=new AbortController();
    const options={signal:events.signal};
    addEventListener('resize',sync,options);
    document.addEventListener('visibilitychange',sync,options);
    motion.addEventListener('change',sync,options);
    canvas.addEventListener('webglcontextlost',()=>{
      active=false;cancelAnimationFrame(frame);timeline?.kill();host.classList.remove('journey-webgl');
      showFallback(current,focus);
      finishMap();
    },options);
    resize();
    const angle=-36*radians;
    earth.rotation.y=angle-.50;
    sync();

    function show(step,code='',onReady) {
      focus=tourismCodes.has(code)?code:'';
      if(!active){flat.show(step,focus,onReady);return;}
      for(const [stateCode,{region,edge}] of stateStyles){
        edge.color.set(stateCode===focus?'#fff2cf':regions[region].color);
      }
      if(step===current){
        if(motion.matches||!window.gsap)draw(performance.now());
        return;
      }
      timeline?.kill();
      mapReady=onReady;
      const previous=current;
      current=step;
      const quick=motion.matches||!window.gsap;
      planetMaterial.map=step<=1?normalTexture:highlightTexture;
      const target=step===0?{spin:.11,globe:1,whole:0,others:0,featured:0,lift:0,paraScale:1,mapX:0,mapY:0,mapScale:.85,zoom:8.6,tilt:-.12}:
        step===1?{spin:0,globe:0,whole:.18,others:0,featured:0,lift:0,paraScale:1,mapX:.15,mapY:-.03,mapScale:1.04,zoom:8.1,tilt:-.21}:
        {spin:0,globe:0,whole:0,others:step===2?.50:.13,featured:1,lift:step===2?1.2:1.35,paraScale:1.13,mapX:step===5?2.48:1.72,mapY:-.50,mapScale:step===5?.60:1.02,zoom:8.6,tilt:-.21};
      target.region=step===1?5:0;
      if (quick) {
        Object.assign(state,target);
        if(step){earth.rotation.y=angle;planetMaterial.map=highlightTexture;}
        draw(performance.now());
        finishMap();
        return;
      }
      timeline=gsap.timeline({defaults:{ease:'power3.inOut'},onComplete:finishMap});
      if(step===1&&previous===0){
        const facing=angle+Math.PI*2*Math.round((earth.rotation.y-angle)/(Math.PI*2));
        timeline.to(state,{spin:0,zoom:7.4,tilt:-.21,duration:.64},0)
          .to(earth.rotation,{y:facing,duration:.76},0)
          .call(()=>{planetMaterial.map=highlightTexture;},[],.56)
          .to(state,{...target,region:0,duration:.76},.72)
          .to(state,{region:5,whole:.18,duration:1.1,ease:'none'},1.04);
      } else if(step===2){
        if (state.featured<.2) timeline.to(state,{others:.9,featured:1,whole:.26,lift:.07,paraScale:1,duration:.4},0);
        timeline.to(state,{...target,duration:.84},.30);
      } else timeline.to(state,{...target,duration:.82},0);
    }
    return {
      show,
      pause(){active=false;mapReady=undefined;cancelAnimationFrame(frame);timeline?.kill();events.abort();},
      dispose(){
        scene.traverse(object=>{object.geometry?.dispose();object.material?.dispose();});
        textures.forEach(texture=>texture.dispose());renderer.dispose();
      }
    };
  }
  function marketMap(){
    const path=(polygon)=>polygon.map(ring=>ring.map(([lon,lat],i)=>
      (i?'L':'M')+((lon+75)*10).toFixed(1)+' '+((6-lat)*10).toFixed(1)).join(' ')+'Z').join('');
    const states=[];
    loops(journeyGeography.states,(polygon,state)=>{
      const d=path(polygon);
      states.push('<path class="'+(state.code==='15'?'market-para':'')+'" d="'+d+'"/>');
    });
    return '<svg class="market-brasil" viewBox="-9 -7 435 449" role="img" aria-label="Mapa do Brasil com o Pará em destaque">'+
      '<defs><linearGradient id="market-amber" x2=".7" y2="1"><stop stop-color="#ffcc86"/><stop offset="1" stop-color="#dc5b2f"/></linearGradient></defs>'+
      '<g class="market-map-shadow" transform="translate(0 7)">'+states.join('')+'</g>'+
      '<g class="market-map-face">'+states.join('')+'</g><circle cx="231" cy="91" r="4" class="market-anchor"/></svg>';
  }

  return {create,tourismStates,marketMap};
})();

