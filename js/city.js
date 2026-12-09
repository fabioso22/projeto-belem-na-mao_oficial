'use strict';

const cityModel = (() => {
  function mount(host,labels){
    const model=mountModel(host,labels);
    let next=0,timer;
    function reveal(){
      labels[next].hidden=false;
      model.show(next);
      next+=1;
      if(next<labels.length)timer=setTimeout(reveal,570);
    }
    if(matchMedia('(prefers-reduced-motion: reduce)').matches){
      for(const label of labels)label.hidden=false;
      model.show(labels.length-1);
    }else if(labels.length)timer=setTimeout(reveal,540);
    return {
      pause(){clearTimeout(timer);model.pause();},
      dispose(){clearTimeout(timer);model.dispose();}
    };
  }
  function mountModel(host,labels){
    const inert={show(){},pause(){},dispose(){}};
    if(!window.THREE)return inert;
    const T=THREE;
    const canvas=document.createElement('canvas');
    const gl=canvas.getContext('webgl2',{alpha:true,antialias:true})||canvas.getContext('webgl',{alpha:true,antialias:true});
    if(!gl)return inert;
    let renderer;
    try{renderer=new T.WebGLRenderer({canvas,context:gl,alpha:true,antialias:true});}
    catch{return inert;}
    host.append(canvas);host.classList.add('has-city-model');
    const scene=new T.Scene();
    const camera=new T.OrthographicCamera(-8.1,8.1,3.38,-3.38,.1,90);
    const base=new T.Group();scene.add(base);
    scene.add(new T.HemisphereLight(0xd9ebff,0x5c4d40,1.55));
    const sun=new T.DirectionalLight(0xffd2a3,2.35);sun.position.set(-5,7,4);scene.add(sun);
    const cool=new T.DirectionalLight(0x80c8fd,.8);cool.position.set(3,3,-5);scene.add(cool);
    const material=(color,roughness=.8,metalness=.03)=>new T.MeshStandardMaterial({color,roughness,metalness});
    const paving=material(0x776650), curb=material(0xc0a98b), asphalt=material(0x383b3a);
    const stone=material(0x8b8069), lime=material(0xe3d6b9), brick=material(0xaa5942);
    const tile=material(0x9e5943), tileLight=material(0xaa6851), agedZinc=material(0x697b80,.52,.22);
    const iron=material(0x315043,.64,.17), portTrim=material(0x658370,.58,.13);
    const marketIron=material(0x39758d,.62,.18), marketTrim=material(0x8cb3bb,.53,.18);
    const marketGlazing=material(0x213e47,.38,.2), towerCap=material(0x496974,.56,.22);
    const cranePaint=material(0xb98935,.69,.18), fortWall=material(0x9f8465), fortBrick=material(0x985b43);
    const dark=material(0x202e32), bronze=material(0x7a5333,.74,.23);
    const grass=material(0x52643a), parkSoil=material(0x344d37);
    const foliage=[0x284938,0x416643,0x588052,0x6d8045].map(color=>material(color));
    const warmGlass=new T.MeshStandardMaterial({color:0xa77e54,emissive:0x9e4d20,emissiveIntensity:.3,roughness:.48});
    const portGlass=material(0x384c4d,.38,.27);
    const textures=new Set();
    let textureSeed=5361;
    function random(){
      textureSeed=(Math.imul(textureSeed,1664525)+1013904223)>>>0;
      return textureSeed/4294967296;
    }
    const gray=value=>'rgb('+value+' '+value+' '+value+')';
    function surface(kind){
      const canvas=document.createElement('canvas');
      const size=canvas.width=canvas.height=256;
      const ctx=canvas.getContext('2d');
      ctx.fillStyle='#dadada';ctx.fillRect(0,0,size,size);
      const masonry=kind==='stone'||kind==='brick'||kind==='pavers';
      if(masonry||kind==='tile'){
        const rows=kind==='pavers'?8:12;
        const columns=kind==='tile'?12:kind==='pavers'?7:5;
        const width=size/columns,height=size/rows;
        ctx.fillStyle=kind==='tile'?'#969696':'#a7a7a7';
        ctx.fillRect(0,0,size,size);
        for(let row=0;row<rows;row++)for(let column=-1;column<columns;column++){
          const x=(column+(row%2)*.5)*width,y=row*height;
          const tone=Math.round(196+random()*53);
          const inset=kind==='stone'?1+random()*2:1.2;
          ctx.fillStyle=gray(tone);
          ctx.beginPath();
          ctx.roundRect(x+inset,y+inset,width-inset-1,height-inset-1,kind==='brick'?1:3);
          ctx.fill();
          ctx.fillStyle=gray(Math.max(tone-32,0));
          ctx.fillRect(x+2,y+height-3,width-4,1.5);
          if(kind==='tile'){
            ctx.fillStyle='rgba(255,255,255,.27)';
            ctx.fillRect(x+width*.35,y+2,width*.2,height-5);
          }
        }
      }
      if(kind==='metal'){
        for(let i=0;i<32;i++){
          const x=i*8;
          ctx.fillStyle='#bdbdbd';ctx.fillRect(x,0,2,size);
          ctx.fillStyle='#eeeeee';ctx.fillRect(x+2,0,1,size);
        }
      }
      if(kind==='azulejo'){
        ctx.fillStyle='#ececec';ctx.fillRect(0,0,size,size);
        for(let row=0;row<8;row++)for(let column=0;column<8;column++){
          const x=column*32,y=row*32;
          ctx.strokeStyle='#b4b4b4';ctx.strokeRect(x,y,32,32);
          ctx.fillStyle='#7b7b7b';
          for(let petal=0;petal<4;petal++){
            const angle=petal*Math.PI/2+Math.PI/4;
            ctx.beginPath();
            ctx.ellipse(x+16+Math.cos(angle)*5,y+16+Math.sin(angle)*5,6,2.8,angle,0,Math.PI*2);
            ctx.fill();
          }
        }
      }
      // Low-frequency stains and fine pores break up the clean, uniform finish.
      for(let i=0;i<230;i++){
        const x=random()*size,y=random()*size,radius=2+random()*15;
        const stain=ctx.createRadialGradient(x,y,0,x,y,radius);
        stain.addColorStop(0,i%3?'rgba(0,0,0,.14)':'rgba(255,255,255,.18)');
        stain.addColorStop(1,'rgba(0,0,0,0)');
        ctx.fillStyle=stain;ctx.fillRect(x-radius,y-radius,radius*2,radius*2);
      }
      ctx.fillStyle='rgba(28,28,28,.23)';
      for(let i=0;i<4700;i++)ctx.fillRect(random()*size,random()*size,1+random()*1.5,1+random()*1.5);
      const texture=new T.CanvasTexture(canvas);
      texture.wrapS=texture.wrapT=T.RepeatWrapping;
      texture.anisotropy=Math.min(4,renderer.capabilities.getMaxAnisotropy());
      textures.add(texture);
      return texture;
    }
    function weather(material,map,scale,strength){
      // World-space projection keeps joints and grains the same size on instanced pieces.
      material.onBeforeCompile=shader=>{
        shader.uniforms.citySurface={value:map};
        shader.uniforms.cityScale={value:scale};
        shader.uniforms.cityStrength={value:strength};
        shader.vertexShader='varying vec3 vCityPosition;\n'+shader.vertexShader.replace('#include <project_vertex>',`
          vec4 cityPosition=vec4(transformed,1.0);
          #ifdef USE_INSTANCING
            cityPosition=instanceMatrix*cityPosition;
          #endif
          vCityPosition=(modelMatrix*cityPosition).xyz;
          #include <project_vertex>`);
        shader.fragmentShader=`
          varying vec3 vCityPosition;
          uniform sampler2D citySurface;
          uniform vec2 cityScale;
          uniform float cityStrength;
        `+shader.fragmentShader.replace('#include <color_fragment>',`
          #include <color_fragment>
          vec3 axis=abs(normalize(cross(dFdx(vCityPosition),dFdy(vCityPosition))));
          vec3 weight=pow(axis,vec3(12.0));
          weight/=max(dot(weight,vec3(1.0)),0.001);
          vec3 samples=vec3(
            texture2D(citySurface,vCityPosition.zy*cityScale).r,
            texture2D(citySurface,vCityPosition.xz*cityScale).r,
            texture2D(citySurface,vCityPosition.xy*cityScale).r);
          float finish=dot(samples,weight);
          diffuseColor.rgb*=mix(1.0,finish*1.25,cityStrength);`);
      };
      return material;
    }
    const plasterMap=surface('plaster');
    const stoneMap=surface('stone');
    const tileMap=surface('tile');
    const metalMap=surface('metal');
    const tileFacade=weather(material(0x83a1ab),surface('azulejo'),new T.Vector2(.95,.95),.9);
    weather(paving,surface('pavers'),new T.Vector2(1.55,1.55),.76);
    weather(fortBrick,surface('brick'),new T.Vector2(1.55,1.8),.91);
    for(const mat of [lime,brick,grass,parkSoil,asphalt,...foliage])weather(mat,plasterMap,new T.Vector2(1.1,1.1),.55);
    for(const mat of [stone,fortWall,curb])weather(mat,stoneMap,new T.Vector2(1.5,1.25),.76);
    for(const mat of [tile,tileLight])weather(mat,tileMap,new T.Vector2(1.48,1.48),.84);
    for(const mat of [agedZinc,marketIron,towerCap])weather(mat,metalMap,new T.Vector2(.84,.84),.65);
    const mesh=(geometry,mat,x,y,z,parent=base)=>{
      const item=new T.Mesh(geometry,mat);item.position.set(x,y,z);parent.add(item);return item;
    };
    // Batch facade details, quay furniture and canopy layers by geometry and material.
    const unitBox=new T.BoxGeometry(1,1,1);
    const unitLimb=new T.CylinderGeometry(1,1,1,5);
    const unitCrown=new T.IcosahedronGeometry(1,1);
    const shadowCanvas=document.createElement('canvas');
    shadowCanvas.width=shadowCanvas.height=32;
    const shadowContext=shadowCanvas.getContext('2d');
    const falloff=shadowContext.createRadialGradient(16,16,1,16,16,16);
    falloff.addColorStop(0,'rgba(14,22,23,.58)');
    falloff.addColorStop(.62,'rgba(14,22,23,.37)');
    falloff.addColorStop(1,'rgba(14,22,23,0)');
    shadowContext.fillStyle=falloff;
    shadowContext.fillRect(0,0,32,32);
    const shadowMap=new T.CanvasTexture(shadowCanvas);
    const shadowMaterial=new T.MeshBasicMaterial({map:shadowMap,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1});
    const unitShadow=new T.PlaneGeometry(1,1).rotateX(-Math.PI/2);
    const batches=new Map();
    function instance(geometry,mat,x,y,z,w,h,d){
      if(!batches.has(geometry))batches.set(geometry,new Map());
      const group=batches.get(geometry);
      if(!group.has(mat))group.set(mat,[]);
      const item=new T.Object3D();
      item.position.set(x,y,z);item.scale.set(w,h,d);
      group.get(mat).push(item);
      return item;
    }
    const box=(x,y,z,w,h,d,mat)=>instance(unitBox,mat,x,y,z,w,h,d);
    const up=new T.Vector3(0,1,0);
    const shadow=(x,y,z,w,d)=>instance(unitShadow,shadowMaterial,x,y,z,w,1,d);
    function beam(a,b,radius,mat){
      const from=new T.Vector3(...a),to=new T.Vector3(...b),axis=to.clone().sub(from);
      const center=from.addScaledVector(axis,.5);
      const item=instance(unitLimb,mat,...center.toArray(),radius,axis.length(),radius);
      item.quaternion.setFromUnitVectors(up,axis.normalize());
    }
    function contour(points){
      const shape=new T.Shape();
      points.forEach(([x,z],i)=>i?shape.lineTo(x,-z):shape.moveTo(x,-z));
      shape.closePath();
      return shape;
    }
    function ground(points,y,depth,mat){
      const shape=contour(points);
      const geometry=depth
        ?new T.ExtrudeGeometry(shape,{depth,bevelEnabled:false})
        :new T.ShapeGeometry(shape);
      const item=mesh(geometry,mat,0,y-depth,0);
      item.rotation.x=-Math.PI/2;
      return item;
    }
    const shore=[[-6.02,1.57],[-5.76,1.81],[-2.16,1.81],[-1.97,2.13],[-.98,2.13],
      [-.81,1.94],[.45,1.87],[.78,2.19],[1.62,2.42],[2.31,2.05],[2.53,1.68],
      [3.12,1.48],[3.71,1.52],[4.19,1.92],[4.91,1.97],[5.47,1.71],[5.83,1.21]];
    ground([...shore,[5.83,-3.35],[4.52,-3.67],[-5.5,-3.62],[-6.02,-3.12]],0,.33,stone);
    ground([...shore,[5.83,-2.29],[-6.02,-2.29]],.015,0,paving);
    for(let i=1;i<shore.length;i++){
      const [x,z]=shore[i-1], [nextX,nextZ]=shore[i];
      const dx=nextX-x,dz=nextZ-z;
      const length=Math.hypot(dx,dz);
      const item=box(x+dx/2,-.02,z+dz/2,length,.11,.065,curb);
      item.rotation.y=-Math.atan2(dz,dx);
      if(i>11)continue;
      const sx=x+dz/length*.054,sz=z-dx/length*.054;
      for(let j=.05;j<length;j+=.22){
        const px=sx+dx*j/length,pz=sz+dz*j/length;
        beam([px,.045,pz],[px,.16,pz],.009,dark);
      }
      for(const y of [.09,.16])beam([sx,y,sz],[sx+dx,y,sz+dz],.007,dark);
    }
    const sheen=new T.ShaderMaterial({
      transparent:true,depthWrite:false,
      uniforms:{time:{value:0}},
      vertexShader:'varying vec2 pos;void main(){pos=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
      fragmentShader:`varying vec2 pos;uniform float time;
      void main(){
        float swell=sin(pos.y*96.+sin(pos.x*37.+pos.y*29.-time*.13)*1.8+time*.45);
        float detail=sin(pos.y*313.+pos.x*39.+sin(pos.x*96.-pos.y*52.)*3.-time*.67);
        float ripple=pow(.5+.5*swell,2.5)*pow(.5+.5*detail,2.);
        float sunset=exp(-abs(pos.x-.33-sin(pos.y*48.)*.025)*13.);
        vec3 col=mix(vec3(.027,.061,.078),vec3(.119,.153,.123),pos.y);
        col+=ripple*(vec3(.046,.084,.096)+sunset*vec3(.17,.092,.039));
        float edge=smoothstep(0.,.16,min(pos.x,1.-pos.x))*smoothstep(0.,.22,min(pos.y,1.-pos.y));
        gl_FragColor=vec4(col,edge*.98);
      }`
    });
    mesh(new T.PlaneGeometry(18.2,9.9),sheen,0,-.23,.52).rotation.x=-Math.PI/2;
    box(-.1,.03,-2.17,11.62,.028,.44,asphalt);
    box(-2.55,.037,1.44,6.53,.02,.28,asphalt);
    for(let i=0;i<21;i++){
      const x=-5.73+i*.55;
      box(x,.049,-2.17,.17,.007,.018,curb);
    }
    for(let i=0;i<23;i++){
      const x=-5.55+i*.157;
      box(x,.037,1.68,.025,.013,.20,curb);
    }
    function gable(x,y,z,w,d,rise,mat){
      const profile=new T.Shape();
      profile.moveTo(-w/2,0);profile.lineTo(w/2,0);profile.lineTo(0,rise);profile.closePath();
      mesh(new T.ExtrudeGeometry(profile,{depth:d,bevelEnabled:false}),mat,x,y,z-d/2);
    }
    function pitchedRoof(x,y,z,w,d,rise,mat,seams=0){
      const half=w/2;
      const angle=Math.atan2(rise,half);
      const length=Math.hypot(half,rise);
      for(const side of [-1,1]){
        box(x+side*half/2,y+rise/2,z,length,.038,d,mat).rotation.z=-side*angle;
        for(let i=1;i<seams;i++){
          const seam=box(x+side*half/2,y+rise/2+.023,z-d/2+i*d/seams,length,.013,.018,mat);
          seam.rotation.z=-side*angle;
        }
      }
    }
    function hippedRoof(x,y,z,w,d,rise,ridgeW,ridgeD,mat){
      const corners=(width,depth,height)=>[
        [-width/2,height,depth/2],[width/2,height,depth/2],
        [width/2,height,-depth/2],[-width/2,height,-depth/2]
      ];
      const eaves=corners(w,d,0),ridge=corners(ridgeW,ridgeD,rise);
      const vertices=[];
      for(let i=0;i<4;i++){
        const next=(i+1)%4;
        vertices.push(...eaves[i],...eaves[next],...ridge[next],...eaves[i],...ridge[next],...ridge[i]);
      }
      vertices.push(...ridge[0],...ridge[1],...ridge[2],...ridge[0],...ridge[2],...ridge[3]);
      const geometry=new T.BufferGeometry();
      geometry.setAttribute('position',new T.Float32BufferAttribute(vertices,3));
      geometry.computeVertexNormals();
      mesh(geometry,mat,x,y,z);
    }
    function archedOpening(x,y,z,w,h,frame,glass){
      box(x,y-.04,z,w,h-.11,.035,frame);
      box(x,y-.041,z+.024,w*.76,h-.14,.02,glass);
      const arch=mesh(new T.TorusGeometry(w*.408,w*.088,4,9,Math.PI),frame,x,y+h*.29-.07,z+.018);
      arch.scale.y=.86;
      box(x,y-.025,z+.043,.018,h-.08,.012,frame);
    }
    function portCrane(x,z){
      const pivot=[x,.57,z-.035];
      const tip=[x-.19,1.13,z+.28];
      box(x,.085,z,.22,.065,.20,stone);
      for(const side of [-1,1]){
        const a=[x+side*.094,.11,z+.075],b=[x+side*.094,.11,z-.086];
        beam(a,pivot,.022,cranePaint);
        beam(b,pivot,.022,cranePaint);
        beam(a,[x+side*.041,.36,z-.023],.011,cranePaint);
      }
      box(x,.505,z-.05,.15,.126,.148,cranePaint);
      box(x,.523,z+.026,.089,.054,.011,portGlass);
      beam(pivot,tip,.027,cranePaint);
      beam([x+.018,.56,z-.09],tip,.018,cranePaint);
      beam([x,.58,z-.04],[x+.075,.71,z-.20],.022,cranePaint);
      beam(tip,[tip[0],.70,tip[2]],.005,dark);
    }
    // Three iron sheds and the old port cranes at Estação das Docas.
    for(let i=0;i<3;i++){
      const x=-4.95+i*.96,z=-.20,w=.82,d=2.51,h=.53;
      shadow(x+.19,.038,z-.04,1.29,2.97);
      box(x,.12,z,w+.085,.17,d+.10,stone);
      box(x,h/2+.06,z,w,h,d,iron);
      gable(x,h+.06,z,w,d,.19,iron);
      pitchedRoof(x,h+.06,z,w+.10,d+.13,.24,agedZinc,15);
      box(x,.835,z,.052,.038,d+.13,agedZinc);
      for(let bay=0;bay<8;bay++){
        const bayZ=z-d/2+.21+bay*.30;
        box(x+w/2+.014,.38,bayZ,.022,.32,.19,bay%3?portGlass:warmGlass);
        box(x+w/2+.030,.38,bayZ-.11,.038,.41,.037,portTrim);
        box(x+w/2+.030,.39,bayZ,.029,.028,.20,iron);
        box(x+w/2+.035,.39,bayZ,.024,.30,.015,portTrim);
      }
      for(const dx of [-.26,0,.26])archedOpening(x+dx,.387,z+d/2,.194,.393,portTrim,portGlass);
      box(x,.566,z+d/2+.028,w,.032,.05,portTrim);
      box(x,.219,z+d/2+.025,w,.035,.056,portTrim);
      for(const side of [-1,1]){
        beam([x,.785,z+d/2+.037],[x+side*.40,.58,z+d/2+.037],.014,portTrim);
      }
      portCrane(x,1.64);
    }
    for(let i=0;i<9;i++){
      const x=-5.52+i*.38;
      beam([x,.061,1.275],[x,.414,1.275],.014,portTrim);
      beam([x,.42,1.41],[x,.48,1.063],.011,portTrim);
      box(x,.443,1.228,.382,.018,.365,portGlass).rotation.x=.17;
    }
    // Ver-o-Peso's iron market, terracotta roof and four slender corner towers.
    const marketX=-1.16,marketZ=.70,marketW=1.58,marketD=1.42;
    shadow(marketX+.17,.034,marketZ-.08,2.31,2.15);
    box(marketX,.075,marketZ,1.86,.12,1.61,stone);
    box(marketX,.37,marketZ,marketW,.58,marketD,marketIron);
    hippedRoof(marketX,.65,marketZ,marketW+.12,marketD+.14,.18,.99,.71,tile);
    box(marketX,.854,marketZ,1.005,.083,.725,marketGlazing);
    hippedRoof(marketX,.886,marketZ,1.09,.80,.165,.33,.095,tileLight);
    for(let i=0;i<7;i++){
      const x=marketX+(i-3)*.139;
      box(x,.854,marketZ+.365,.019,.081,.025,marketTrim);
      box(x,.854,marketZ-.365,.019,.081,.025,marketTrim);
    }
    for(let i=0;i<5;i++){
      const offset=(i-2)*.224;
      archedOpening(marketX+offset,.417,marketZ+marketD/2,.175,.43,marketTrim,marketGlazing);
      box(marketX+marketW/2+.013,.38,marketZ+offset,.038,.27,.133,marketGlazing);
      box(marketX+marketW/2+.033,.395,marketZ+offset+.086,.035,.45,.028,marketTrim);
    }
    box(marketX,.59,marketZ+marketD/2+.028,1.37,.04,.06,marketTrim);
    const spire=new T.LatheGeometry([
      new T.Vector2(.183,0),new T.Vector2(.163,.085),new T.Vector2(.106,.216),
      new T.Vector2(.06,.34),new T.Vector2(.024,.47),new T.Vector2(0,.51)
    ],8);
    for(const x of [marketX-.73,marketX+.73])for(const z of [marketZ-.60,marketZ+.60]){
      box(x,.46,z,.27,.92,.27,marketIron);
      for(const y of [.17,.57,.88])box(x,y,z,.312,.039,.312,marketTrim);
      archedOpening(x,.778,z+.14,.108,.22,marketTrim,marketGlazing);
      box(x+.143,.735,z,.017,.19,.092,marketGlazing);
      mesh(spire,towerCap,x,.91,z);
      beam([x,1.38,z],[x,1.53,z],.012,marketTrim);
    }
    for(let i=0;i<8;i++){
      const x=-2.04+i*.23,z=1.92-(i>4?.16:0);
      box(x,.072,z,.16,.044,.15,brick);
      for(const dx of [-.063,.063])beam([x+dx,.09,z],[x+dx,.236,z],.008,iron);
      box(x,.248,z,.194,.022,.22,i%3===0?tileLight:lime).rotation.x=-.13;
    }
    const boatPaint=material(0x576c75);
    const moorings=[[-2.77,2.31,-.20,boatPaint],[-1.95,2.56,.19,lime],[.09,2.46,-.10,tileLight]];
    for(const [x,z,angle,paint] of moorings){
      const hull=[[-.34,-.068],[.11,-.115],[.28,-.072],[.38,0],[.28,.071],[.10,.113],[-.32,.089]];
      const outline=(size)=>hull.map(([u,v])=>[
        x+size*(u*Math.cos(angle)-v*Math.sin(angle)),z+size*(u*Math.sin(angle)+v*Math.cos(angle))
      ]);
      ground(outline(1),-.105,.09,paint);
      ground(outline(.91),-.099,0,dark);
      box(x-.066,-.06,z,.232,.112,.133,paint).rotation.y=-angle;
      box(x-.066,.003,z,.272,.021,.16,curb).rotation.y=-angle;
      box(x+.055,-.05,z,.013,.055,.091,portGlass).rotation.y=-angle;
      beam([x-.24,-.075,z-.041],[x-.37,.025,z-.54],.005,bronze);
    }
    // Low stone ramparts, angled bastions and an open parade ground at the Forte.
    const fort=[[.25,-1.59],[.05,-1.37],[.17,-.94],[.11,-.19],[.47,.03],[.61,.57],
      [1.27,.67],[1.51,.42],[2.06,.31],[2.12,-.20],[1.97,-.58],[2.07,-1.40],
      [1.78,-1.65],[1.41,-1.54],[.66,-1.54]];
    shadow(1.21,.035,-.48,2.78,2.84);
    ground(fort,.38,.36,fortWall);
    const inner=fort.map(([x,z])=>[1.08+(x-1.08)*.86,-.47+(z+.47)*.85]);
    ground(inner,.393,0,grass);
    ground([[.80,-1.34],[1.00,-1.34],[1.00,.29],[.80,.31]],.399,0,curb);
    for(let i=0;i<fort.length;i++){
      const [x,z]=fort[i],[nextX,nextZ]=fort[(i+1)%fort.length];
      const dx=nextX-x,dz=nextZ-z;
      const length=Math.hypot(dx,dz);
      const angle=-Math.atan2(dz,dx);
      box(x+dx/2,.436,z+dz/2,length+.031,.18,.108,fortBrick).rotation.y=angle;
      box(x+dx/2,.531,z+dz/2,length+.04,.032,.13,fortBrick).rotation.y=angle;
    }
    box(1.12,.56,-1.15,1.06,.33,.44,lime);
    gable(1.12,.73,-1.15,1.06,.44,.125,lime);
    pitchedRoof(1.12,.73,-1.15,1.15,.53,.16,tileLight,8);
    for(const x of [.75,.98,1.22,1.45])box(x,.57,-.924,.103,.142,.027,iron);
    for(const x of [.82,1.12,1.47]){
      box(x,.437,.26,.119,.084,.15,bronze);
      beam([x,.502,.22],[x,.563,.46],.023,dark);
    }
    // Tree cover, curved lagoon and the Mangal's open observation tower.
    ground([[2.23,-1.78],[4.99,-2.03],[5.63,-.97],[5.75,1.09],[5.41,1.55],
      [4.9,1.8],[4.23,1.75],[3.76,1.38],[2.62,1.51],[2.29,.75]],.041,0,parkSoil);
    const lagoon=[[2.64,.30],[2.49,-.04],[2.70,-.55],[3.08,-.77],[3.59,-.67],
      [3.72,-.38],[3.47,-.11],[3.13,-.01],[2.95,.25]];
    ground(lagoon,.052,0,material(0x224d4a,.36,.25));
    const path=[[2.32,.92],[2.85,.67],[3.30,.73],[3.62,.98],[4.22,1.02],[4.61,.71],[4.78,.17]];
    for(let i=1;i<path.length;i++){
      const [x,z]=path[i-1],[endX,endZ]=path[i];
      box((x+endX)/2,.054,(z+endZ)/2,Math.hypot(endX-x,endZ-z)+.10,.018,.106,paving)
        .rotation.y=-Math.atan2(endZ-z,endX-x);
    }
    const towerX=4.05,towerZ=.24;
    for(const dx of [-1,1])for(const dz of [-1,1]){
      const foot=[towerX+dx*.25,.05,towerZ+dz*.25];
      const top=[towerX+dx*.12,1.94,towerZ+dz*.12];
      beam(foot,top,.024,agedZinc);
      beam(foot,[towerX-dx*.167,1.00,towerZ+dz*.167],.012,iron);
      beam([towerX+dx*.167,1.00,towerZ+dz*.167],top,.012,iron);
      beam([towerX+dx*.167,1.00,towerZ+dz*.167],[towerX-dx*.124,1.81,towerZ+dz*.124],.010,iron);
    }
    for(const y of [1.02,1.88]){
      mesh(new T.CylinderGeometry(.29,.26,.068,8),stone,towerX,y,towerZ);
      const railing=mesh(new T.TorusGeometry(.269,.012,4,8),agedZinc,towerX,y+.095,towerZ);
      railing.rotation.x=Math.PI/2;
      for(let i=0;i<8;i++){
        const x=towerX+Math.cos(i*Math.PI/4)*.269,z=towerZ+Math.sin(i*Math.PI/4)*.269;
        beam([x,y+.02,z],[x,y+.098,z],.009,agedZinc);
      }
    }
    mesh(new T.CylinderGeometry(.075,.30,.15,8),agedZinc,towerX,2.03,towerZ);
    beam([towerX,2.09,towerZ],[towerX,2.19,towerZ],.012,agedZinc);
    function tree(x,z,size,index){
      shadow(x+.10,.048,z-.06,.67*size,.53*size);
      beam([x,.033,z],[x+.035*size,.52*size,z],.028*size,bronze);
      for(let i=0;i<6;i++){
        const angle=index*2.4+i*2.1,radius=(.11+.033*(i%3))*size;
        const crown=instance(unitCrown,foliage[(index+i)%foliage.length],
          x+Math.cos(angle)*radius,(.44+(i%4)*.057)*size,z+Math.sin(angle)*radius,
          (.157+(i%3)*.023)*size,.136*size,.168*size);
        crown.rotation.set(.18*i,angle,.17*i);
      }
    }
    const trees=[[2.51,-1.40,.64],[2.79,-.92,.88],[3.22,-1.54,1.1],[3.65,-1.15,1.02],[4.17,-1.39,.85],
      [4.55,-1.47,1.13],[5.11,-1.30,.96],[4.77,-.70,.69],[5.23,-.49,1.18],[5.52,.07,.95],
      [5.23,.65,1.06],[5.34,1.29,.79],[4.88,1.49,1.08],[4.59,.44,.69],[3.88,1.18,.66],
      [3.31,1.28,.93],[2.98,.49,.59],[2.57,.48,.72],[2.33,-.35,.75],[2.49,1.15,.68]];
    trees.forEach(([x,z,size],i)=>tree(x,z,size,i));

    function palm(x,z,size){
      shadow(x+.085,.046,z-.08,.61*size,.49*size);
      beam([x,.054,z],[x+.08*size,.77*size,z],.021*size,bronze);
      for(let i=0;i<7;i++){
        const angle=i*Math.PI*2/7;
        const frond=instance(unitCrown,foliage[1+i%3],
          x+(.08+Math.cos(angle)*.133)*size,.739*size,z+Math.sin(angle)*.133*size,
          .219*size,.032*size,.052*size);
        frond.rotation.y=-angle;
        frond.rotateZ(-.23);
      }
    }
    for(const [x,z,size] of [[4.83,.64,1.05],[3.56,.91,.88],[3.59,-.87,.91],[5.45,.79,.84]])palm(x,z,size);
    const promenade=material(0x918371);
    weather(promenade,stoneMap,new T.Vector2(1.3,1.3),.65);
    ground([[-.33,1.63],[.56,1.53],[.85,1.83],[1.55,2.13],[1.88,1.99],[1.64,1.61],
      [1.01,1.34],[.78,.67],[.49,.60],[.55,1.31],[-.35,1.42]],.032,0,promenade);
    for(let i=0;i<8;i++){
      const x=.50+i*.144,z=1.61+i*.058;
      box(x,.035,z,.028,.005,.145,curb).rotation.y=-.4;
    }

    // Historic street frontage, with varied widths and continuous houses.
    const walls=[lime,material(0xbea16f),tileFacade,material(0xbc9987),material(0x9e9c8c)];
    for(const mat of [walls[1],walls[3],walls[4]])weather(mat,plasterMap,new T.Vector2(1.15,1.15),.65);
    const houses=[
      [-5.55,-2.87,.71,.77,.50,0],[-4.83,-2.85,.66,.88,.68,2],[-4.21,-2.87,.53,.75,.55,3],
      [-3.52,-2.84,.81,.89,.76,1],[-2.79,-2.90,.61,.68,.61,4],[-2.07,-2.86,.74,.80,.85,0],
      [-1.35,-2.86,.64,.78,.70,3],[-.64,-2.87,.72,.75,.66,2],[.03,-2.86,.53,.81,.54,1],
      [.71,-2.88,.74,.78,.69,4],[1.55,-2.86,.86,.75,.79,0],[2.40,-2.89,.78,.73,.57,3]
    ];
    for(const [x,z,w,d,h,wall] of houses){
      const front=z+d/2;
      box(x,h/2,z,w,h,d,walls[wall]);
      if(wall===2||wall===0){
        box(x,h+.013,front+.022,w,.104,.052,walls[wall]);
        box(x,h+.068,front+.031,w+.045,.025,.075,lime);
      }
      hippedRoof(x,h,z,w+.045,d+.087,h*.26,w*.23,.41,wall===3?tileLight:tile);
      box(x,h-.027,front+.015,w+.03,.061,.042,lime);
      box(x,h*.42,front+.018,w,.019,.031,lime);
      box(x,.041,front+.023,w,.078,.039,stone);
      const offsets=w>.62?[-w*.28,0,w*.28]:[-w*.22,w*.22];
      for(const dx of offsets){
        archedOpening(x+dx,h*.74,front,.099,.225,lime,portGlass);
        box(x+dx,.145,front+.021,.108,.23,.025,lime);
        box(x+dx,.138,front+.036,.075,.204,.015,wall===1?bronze:portGlass);
        if(wall!==0&&wall!==2)continue;
        box(x+dx,h*.54,front+.064,.143,.023,.104,stone);
        box(x+dx,h*.65,front+.112,.146,.012,.014,dark);
        for(const spindle of [-.057,-.022,.022,.057]){
          const px=x+dx+spindle;
          beam([px,h*.55,front+.112],[px,h*.65,front+.112],.004,dark);
        }
      }
    }
    for(const [x,z,size] of [[-5.51,-1.88,.71],[-3.72,-1.79,.67],[-2.24,-1.83,.82],
      [-.49,-1.82,.72],[.11,-.89,.60],[2.60,-2.45,.84],[3.14,-2.73,1.10],[4.18,-2.77,1.08],[5.27,-2.25,1.12]]){
      tree(x,z,size,Math.round((x+6)*10));
    }
    for(const x of [-5.59,-4.66,-3.73,-2.41,.05,.53]){
      const z=x<-.3?1.72:1.81;
      beam([x,.06,z],[x,.385,z],.014,dark);
      beam([x,.385,z],[x,.385,z-.057],.012,dark);
      box(x,.376,z-.062,.043,.035,.039,warmGlass);
    }
    for(const [geometry,groups] of batches)for(const [mat,items] of groups){
      const batch=new T.InstancedMesh(geometry,mat,items.length);
      items.forEach((item,i)=>{item.updateMatrix();batch.setMatrixAt(i,item.matrix);});
      base.add(batch);
    }
    const pinMaterial=new T.MeshPhysicalMaterial({color:0xff7137,emissive:0xb42b0b,emissiveIntensity:.58,
      transparent:true,opacity:.92,metalness:.16,roughness:.20,clearcoat:1});
    const markers=[[-4.2,1.03,-.18],[-1.16,1.32,.92],[1.08,.89,-.48],[4.05,2.26,.24]].map(([x,y,z])=>{
      const group=new T.Group();
      group.position.set(x,y,z);base.add(group);
      const pin=mesh(new T.TorusGeometry(.18,.056,10,28),pinMaterial,0,.25,0,group);
      pin.rotation.y=.51;
      mesh(new T.ConeGeometry(.093,.23,14),pinMaterial,0,.06,0,group).rotation.z=Math.PI;
      return group;
    });

    const motion=matchMedia('(prefers-reduced-motion: reduce)');
    const events=new AbortController();
    let step=-1,start=performance.now(),markerStart=start,active=true,frame;
    function show(index){step=index;markerStart=performance.now();if(motion.matches)draw(markerStart);}
    function resize(){
      const {width,height}=host.getBoundingClientRect();
      const w=Math.max(2,Math.min(1220,Math.round(width)));
      renderer.setSize(w,Math.max(2,Math.round(w*height/Math.max(width,1))),false);
    }
    function draw(now){
      if(!active||document.hidden)return;
      const seconds=(now-start)/1000;
      const animated=!motion.matches;
      const angle=.35+(animated?Math.sin(seconds*.32)*.028:0);
      camera.position.set(Math.sin(angle)*13,10,Math.cos(angle)*13);
      camera.lookAt(.14,.29,0);
      camera.zoom=animated?.96-.10*Math.exp(-Math.max(0,seconds)*1.42):.96;
      camera.updateProjectionMatrix();
      sheen.uniforms.time.value=animated?seconds:0;
      markers.forEach((marker,i)=>{
        marker.visible=i<=step;
        const pulse=animated&&i===step?Math.max(0,1-(now-markerStart)/630):0;
        marker.scale.setScalar(1+pulse*.34);
      });
      renderer.render(scene,camera);
      markers.forEach((marker,i)=>{
        const point=marker.getWorldPosition(new T.Vector3());
        point.y+=.24;
        point.project(camera);
        labels[i]?.style.setProperty('--pin-x',((point.x*.5+.5)*100).toFixed(2)+'%');
        labels[i]?.style.setProperty('--pin-y',((.5-point.y*.5)*100).toFixed(2)+'%');
      });
      if(animated)frame=requestAnimationFrame(draw);
    }
    function sync(){cancelAnimationFrame(frame);if(active&&!document.hidden){resize();draw(performance.now());}}
    const options={signal:events.signal};
    addEventListener('resize',sync,options);
    motion.addEventListener('change',sync,options);
    document.addEventListener('visibilitychange',sync,options);
    canvas.addEventListener('webglcontextlost',()=>{active=false;cancelAnimationFrame(frame);host.classList.remove('has-city-model');},options);
    sync();
    return {show,pause(){active=false;cancelAnimationFrame(frame);events.abort();},dispose(){
      const geometries=new Set(),materials=new Set();
      scene.traverse(item=>{
        if(item.geometry)geometries.add(item.geometry);
        if(item.material)materials.add(item.material);
        if(item.isInstancedMesh)item.dispose();
      });
      geometries.forEach(item=>item.dispose());
      materials.forEach(item=>item.dispose());textures.forEach(item=>item.dispose());shadowMap.dispose();renderer.dispose();
    }};
  }
  return {mount};
})();

