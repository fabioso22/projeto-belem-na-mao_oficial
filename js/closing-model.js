'use strict';

const closingModel=(()=>{
  function createLighting(T,renderer){
    const studio=new T.Scene();
    studio.background=new T.Color(0x292621);
    const panels=[
      {position:[-3,2,4],size:[2.6,6],color:0xffdcb1,power:3.6},
      {position:[3,.4,2],size:[1.2,5],color:0xffa04d,power:3.1},
      {position:[.2,4,-4],size:[5,3],color:0xffebc4,power:4.2},
      {position:[4,-1,-3],size:[1.1,5],color:0xb1d4ed,power:1.6}
    ];
    for(const {position,size,color,power} of panels){
      const material=new T.MeshBasicMaterial({color});
      material.color.multiplyScalar(power);
      const panel=new T.Mesh(new T.PlaneGeometry(...size),material);
      panel.position.set(...position);
      panel.lookAt(0,0,0);
      studio.add(panel);
    }
    const generator=new T.PMREMGenerator(renderer);
    const environment=generator.fromScene(studio,.06,.1,20);
    studio.traverse(item=>{item.geometry?.dispose();item.material?.dispose();});
    generator.dispose();
    return environment;
  }

  function createModels(T,scene){
    const coin=new T.Group(),glass=new T.Group(),photoCamera=new T.Group();
    scene.add(coin,glass,photoCamera);
    const metal=(color,roughness)=>new T.MeshStandardMaterial({color,metalness:.91,roughness});
    const face=metal(0xb77a30,.35),gold=metal(0xe0a54f,.23),bronze=metal(0x916239,.31);
    const edge=metal(0xf6bd64,.21);
    const sandMaterial=new T.MeshStandardMaterial({color:0xd59446,roughness:.89,metalness:.08,
      emissive:0xb6641b,emissiveIntensity:.22});
    const place=(parent,geometry,material,x=0,y=0,z=0)=>{
      const item=new T.Mesh(geometry,material);
      item.position.set(x,y,z);
      parent.add(item);
      return item;
    };
    const lathe=(parent,points,material)=>place(parent,new T.LatheGeometry(points.map(([r,y])=>new T.Vector2(r,y)),96),material);
    const ring=(parent,r,tube,material,x,y,z)=>place(parent,new T.TorusGeometry(r,tube,12,112),material,x,y,z);

    // Mill a raised rim and fine concentric engraving into both sides of the coin.
    const coinBlank=lathe(coin,[[0,-.12],[1.11,-.12],[1.19,-.095],[1.22,-.05],[1.22,.05],
      [1.19,.095],[1.11,.12],[0,.12]],gold);
    coinBlank.rotation.x=Math.PI/2;
    for(const sign of [-1,1]){
      const surface=place(coin,new T.CircleGeometry(1.095,112),face,0,0,sign*.121);
      if(sign<0)surface.rotation.y=Math.PI;
      ring(coin,1.13,.028,edge,0,0,sign*.112);
      ring(coin,1.022,.008,edge,0,0,sign*.13);
      ring(coin,.892,.008,gold,0,0,sign*.13);
      ring(coin,.69,.009,edge,0,0,sign*.13);
      const curve=[];
      for(let i=0;i<=420;i++){
        const a=2*Math.PI*i/420,r=.95+.034*Math.sin(a*42);
        curve.push(new T.Vector3(r*Math.cos(a),r*Math.sin(a),sign*.128));
      }
      place(coin,new T.TubeGeometry(new T.CatmullRomCurve3(curve.slice(0,-1),true),392,.007,5,true),gold);
      for(const radius of [.25,.34,.44,.54,.61]){
        ring(coin,radius,.0045,gold,0,0,sign*.125);
      }
    }
    const reeds=new T.InstancedMesh(new T.BoxGeometry(.024,.015,.159),bronze,108);
    const transform=new T.Object3D();
    for(let i=0;i<reeds.count;i++){
      const a=2*Math.PI*i/reeds.count;
      transform.position.set(1.221*Math.cos(a),1.221*Math.sin(a),0);
      transform.rotation.z=a;
      transform.updateMatrix();
      reeds.setMatrixAt(i,transform.matrix);
    }
    coin.add(reeds);

    // The cavity, sand beds and stream are separate geometry inside the glass envelope.
    const glassMaterial=new T.MeshPhysicalMaterial({color:0xe4a868,metalness:.16,roughness:.12,
      transparent:true,opacity:.21,depthWrite:false,clearcoat:1,side:T.DoubleSide,envMapIntensity:1.55});
    const profile=new T.SplineCurve([[.72,-1.24],[.83,-1.05],[.79,-.82],[.57,-.55],[.29,-.29],
      [.115,-.10],[.086,0],[.115,.10],[.29,.29],[.57,.55],[.79,.82],[.83,1.05],[.72,1.24]]
      .map(([r,y])=>new T.Vector2(r,y)));
    const envelope=place(glass,new T.LatheGeometry(profile.getPoints(96),84),glassMaterial);
    envelope.renderOrder=2;
    for(const sign of [-1,1]){
      const cap=lathe(glass,[[0,1.23],[.78,1.23],[.91,1.26],[.96,1.31],[.96,1.43],
        [.90,1.47],[.84,1.49],[0,1.49]],bronze);
      cap.scale.y=sign;
      for(const y of [1.28,1.45]){
        ring(glass,.922,.035,gold,0,sign*y,0).rotation.x=Math.PI/2;
      }
    }
    for(const side of [-1,1]){
      const posts=lathe(glass,[[.072,-1.29],[.072,-1.17],[.035,-1.11],[.035,1.11],[.072,1.17],[.072,1.29]],gold);
      posts.position.set(side*.86,0,-.08);
    }
    const upper=lathe(glass,[[.03,.042],[.106,.14],[.25,.30],[.48,.51],[.55,.64],
      [.44,.61],[.28,.57],[.13,.50],[0,.39]],sandMaterial);
    const lower=lathe(glass,[[0,-1.22],[.70,-1.22],[.76,-1.09],[.62,-1.02],[.43,-.93],
      [.25,-.80],[.11,-.69],[0,-.62]],sandMaterial);

    const grains=new Float32Array(138*3);
    const grainGeometry=new T.BufferGeometry();
    const grainPositions=new T.BufferAttribute(grains,3).setUsage(T.DynamicDrawUsage);
    grainGeometry.setAttribute('position',grainPositions);
    const stream=new T.Points(grainGeometry,new T.PointsMaterial({color:0xffcf82,size:.025,
      opacity:.88,transparent:true,depthWrite:false,blending:T.AdditiveBlending}));
    stream.renderOrder=3;
    stream.frustumCulled=false;
    glass.add(stream);

    // Graphite body with warm metal trim and stacked optical elements.
    const graphite=new T.MeshStandardMaterial({color:0x28313b,roughness:.54,metalness:.37});
    const rubber=new T.MeshStandardMaterial({color:0x151b23,roughness:.88});
    const magnesium=metal(0x67636a,.32);
    const optics=new T.MeshPhysicalMaterial({color:0x203c52,roughness:.12,metalness:.54,
      clearcoat:1,clearcoatRoughness:.06,emissive:0x25465b,emissiveIntensity:.19});
    function bodyPanel(x,y,z,width,height,depth,radius,material){
      const panel=new T.Shape();
      const w=width/2,h=height/2;
      panel.moveTo(-w+radius,-h);
      panel.lineTo(w-radius,-h);panel.quadraticCurveTo(w,-h,w,-h+radius);
      panel.lineTo(w,h-radius);panel.quadraticCurveTo(w,h,w-radius,h);
      panel.lineTo(-w+radius,h);panel.quadraticCurveTo(-w,h,-w,h-radius);
      panel.lineTo(-w,-h+radius);panel.quadraticCurveTo(-w,-h,-w+radius,-h);
      const geometry=new T.ExtrudeGeometry(panel,{depth,bevelEnabled:true,bevelSegments:3,
        bevelSize:.045,bevelThickness:.04,curveSegments:12});
      place(photoCamera,geometry,material,x,y,z);
    }
    bodyPanel(0,-.08,-.43,2.85,1.65,.78,.20,graphite);
    bodyPanel(0,.66,-.39,2.76,.22,.72,.055,magnesium);
    bodyPanel(0,-.86,-.38,2.72,.078,.70,.035,magnesium);
    bodyPanel(.96,-.08,.38,.75,1.41,.14,.15,rubber);
    bodyPanel(-.83,-.15,.35,.91,1.27,.035,.13,rubber);
    bodyPanel(-.23,.85,-.29,.78,.36,.47,.09,graphite);
    bodyPanel(-.23,.87,.182,.43,.15,.035,.045,magnesium);
    bodyPanel(-.23,.87,.257,.34,.085,.012,.027,optics);
    place(photoCamera,new T.CylinderGeometry(.19,.22,.095,48),gold,.89,.845,.10);
    place(photoCamera,new T.CylinderGeometry(.13,.13,.030,48),edge,.89,.907,.10);
    place(photoCamera,new T.CylinderGeometry(.23,.24,.096,48),magnesium,-.91,.845,-.10);
    const lens=new T.Group();
    lens.position.set(-.23,-.15,.38);
    photoCamera.add(lens);
    function barrel(radiusFront,radiusBack,z,depth,material){
      place(lens,new T.CylinderGeometry(radiusFront,radiusBack,depth,96),material,0,0,z).rotation.x=Math.PI/2;
    }
    barrel(.752,.785,.09,.19,magnesium);
    barrel(.682,.737,.29,.25,graphite);
    barrel(.613,.673,.50,.19,rubber);
    barrel(.624,.616,.604,.052,gold);
    barrel(.562,.61,.65,.046,magnesium);
    ring(lens,.561,.018,edge,0,0,.677);
    ring(lens,.507,.027,rubber,0,0,.676);
    ring(lens,.453,.015,magnesium,0,0,.669);
    const front=place(lens,new T.SphereGeometry(.497,64,32,0,Math.PI*2,0,1.10),optics,0,0,.655);
    front.scale.y=.23;
    front.rotation.x=Math.PI/2;
    const ridges=new T.InstancedMesh(new T.BoxGeometry(.019,.020,.14),graphite,88);
    for(let i=0;i<ridges.count;i++){
      const a=2*Math.PI*i/ridges.count;
      transform.position.set(.649*Math.cos(a),.649*Math.sin(a),.46);
      transform.rotation.z=a;
      transform.updateMatrix();
      ridges.setMatrixAt(i,transform.matrix);
    }
    lens.add(ridges);
    return {coin,glass,photoCamera,upper,lower,grainPositions};
  }

  function mount(canvas){
    const reserve={show(){},slowCoin(){},pause(){},dispose(){}};
    if(!window.THREE)return reserve;
    const T=window.THREE;
    let renderer;
    try{
      const context=canvas.getContext('webgl2',{alpha:true,antialias:true})
        ||canvas.getContext('webgl',{alpha:true,antialias:true});
      if(!context)return reserve;
      renderer=new T.WebGLRenderer({canvas,context,alpha:true,antialias:true});
    }catch{return reserve;}
    renderer.setClearColor(0,0);
    renderer.setSize(680,498,false);
    renderer.toneMapping=T.ACESFilmicToneMapping;
    renderer.toneMappingExposure=1.03;
    const scene=new T.Scene();
    const environment=createLighting(T,renderer);
    scene.environment=environment.texture;
    const camera=new T.OrthographicCamera(-2.56,2.56,1.875,-1.875,.1,30);
    camera.position.set(0,.24,8);
    camera.lookAt(0,0,0);
    scene.add(new T.HemisphereLight(0xffdbc1,0x242c3f,1.55));
    const key=new T.DirectionalLight(0xffc387,2.4);
    key.position.set(-3,4,4);scene.add(key);
    const rim=new T.DirectionalLight(0xffd7a0,1.6);
    rim.position.set(3,1,-3);scene.add(rim);
    const {coin,glass,photoCamera,upper,lower,grainPositions}=createModels(T,scene);
    const motion=matchMedia('(prefers-reduced-motion: reduce)');
    const events=new AbortController();
    let kind=-1,frame,last=0,elapsed=0,angle=.47,active=true,slowing=false,speed=.32,exposure=1.03;
    function draw(now){
      if(!active||kind<0||document.hidden)return;
      const dt=last?Math.min(.05,(now-last)*.001):0;
      last=now;
      if(!motion.matches)elapsed+=dt;
      if(kind===0){
        speed+=(slowing?.06-speed:.32-speed)*Math.min(1,dt*7);
        exposure+=((slowing?.77:1.03)-exposure)*Math.min(1,dt*7);
        angle+=dt*speed;
        coin.rotation.set(.09+.045*Math.sin(elapsed*.82),angle,-.13);
        coin.position.y=.067*Math.sin(elapsed*1.35);
      }else if(kind===1){
        glass.rotation.set(-.042,.17+.12*Math.sin(elapsed*.5),-.065+.025*Math.sin(elapsed*.64));
        glass.position.y=.048*Math.sin(elapsed*1.03);
        upper.scale.x=upper.scale.z=1+.017*Math.sin(elapsed*.33);
        lower.scale.y=1+.018*Math.sin(elapsed*.40);
        const grains=grainPositions.array;
        for(let i=0;i<grainPositions.count;i++){
          const t=(i*.618034+elapsed*.66)%1;
          const theta=i*2.39996+t*1.83;
          const spread=.020+t*.045;
          grains[i*3]=Math.cos(theta)*spread;
          grains[i*3+1]=.037-.745*t*t;
          grains[i*3+2]=Math.sin(theta)*spread;
        }
        grainPositions.needsUpdate=true;
      }else{
        photoCamera.rotation.set(.09,.37+.11*Math.sin(elapsed*.65),-.115);
        photoCamera.position.y=.065*Math.sin(elapsed*1.13);
      }
      renderer.toneMappingExposure=exposure;
      renderer.render(scene,camera);
      if(!motion.matches)frame=requestAnimationFrame(draw);
    }
    function sync(){cancelAnimationFrame(frame);last=0;draw(performance.now());}
    function show(index){
      kind=index;elapsed=0;angle=.47;speed=.32;slowing=false;exposure=1.03;
      coin.visible=index===0;glass.visible=index===1;photoCamera.visible=index===2;
      sync();
    }
    document.addEventListener('visibilitychange',sync,{signal:events.signal});
    motion.addEventListener('change',sync,{signal:events.signal});
    canvas.addEventListener('webglcontextlost',()=>{
      active=false;cancelAnimationFrame(frame);canvas.classList.remove('has-closing-model');
    },{signal:events.signal});
    canvas.classList.add('has-closing-model');
    return {
      show,slowCoin(){slowing=true;},
      pause(){active=false;cancelAnimationFrame(frame);events.abort();},
      dispose(){
        const materials=new Set();
        scene.traverse(item=>{
          item.geometry?.dispose();
          if(item.material)materials.add(item.material);
          if(item.isInstancedMesh)item.dispose();
        });
        materials.forEach(material=>material.dispose());
        environment.dispose();renderer.dispose();
      }
    };
  }
  return {mount};
})();
