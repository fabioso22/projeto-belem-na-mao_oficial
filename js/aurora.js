'use strict';

const aurora = (() => {
  // Coordinates range from 0 to 1, measured from the lower-left corner.
  const settings = {
    speed: 1,
    intensity: 1.22,
    opacity: .94,
    amplitude: .12,
    diffusion: .026,
    pixelScale: .54,
    maxWidth: 880,
    ribbons: [
      {color:'#ff5425', tip:'#ffb52e', x:.73, y:.70, span:.48, tilt:.36, phase:0, weight:.91},
      {color:'#087dab', tip:'#19c5e5', x:.77, y:.18, span:.47, tilt:.19, phase:2.4, weight:.91},
      {color:'#c52c24', tip:'#ffb52e', x:.61, y:.48, span:.39, tilt:.24, phase:5.1, weight:.34}
    ]
  };
  const vertex = `attribute vec2 position;
    varying vec2 uv;
    void main(){uv=position*.5+.5;gl_Position=vec4(position,0.,1.);}`;
  const fragment = `
    precision highp float;
    varying vec2 uv;
    uniform float time, intensity, amplitude, diffusion;
    uniform vec4 shape[${settings.ribbons.length}];
    uniform vec2 character[${settings.ribbons.length}];
    uniform vec3 color[${settings.ribbons.length}], tip[${settings.ribbons.length}];
    float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
    float noise(vec2 p){
      vec2 i=floor(p),f=fract(p);
      f=f*f*(3.-2.*f);
      return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),
                 mix(hash(i+vec2(0.,1.)),hash(i+vec2(1.,1.)),f.x),f.y);
    }
    float fbm(vec2 p){return .66*noise(p)+.24*noise(p*2.13+4.)+.1*noise(p*4.29-3.);}
    void main(){
      vec2 p=uv;
      float drift=time*.25;
      vec3 light=vec3(0.);
      for(int i=0;i<${settings.ribbons.length};i++){
        vec4 s=shape[i];
        float phase=character[i].x;
        float x=p.x-s.x;
        float flow=fbm(vec2(p.x*4.2+phase,drift+phase));
        float warp=sin(x*9.6-1.05*drift+phase)*.56+(flow-.5)*1.24;
        float arc=s.y+x*s.w-.4*x*x+amplitude*warp;
        float d=p.y-arc;
        float veil=fbm(vec2(p.x*18.+(p.y+s.x)*2.3+phase,drift*.53+phase));
        float pleat=.63+.37*sin(p.x*81.+flow*13.+phase);
        float reach=.056+veil*.068;
        float body=exp(-abs(d)/(diffusion+reach*.23));
        float skirt=exp(-abs(d+.029)/(diffusion+reach*.72));
        float filament=exp(-abs(d+(.019+veil*.01))/(diffusion*.43));
        float edge=exp(-3.2*pow(abs(x)/s.z,2.));
        vec3 pigment=mix(color[i],tip[i],clamp(.15+.82*body,0.,1.));
        light+=(pigment*(body*.19+skirt*.16*pleat+filament*.054)*edge
          *character[i].y*(.76+.24*veil));
      }
      float left=smoothstep(.15,.66,p.x);
      light=clamp(light*left*intensity,0.,1.);
      gl_FragColor=vec4(light,max(light.r,max(light.g,light.b)));
    }`;

  function renderer(canvas, maxWidth) {
    let gl;
    try {
      gl = canvas.getContext('webgl',{alpha:true, antialias:false, depth:false, powerPreference:'low-power'});
    } catch {}
    if (!gl) return;
    const shaders = [[gl.VERTEX_SHADER,vertex],[gl.FRAGMENT_SHADER,fragment]].map(([type,code]) => {
      const shader = gl.createShader(type);
      gl.shaderSource(shader,code);
      gl.compileShader(shader);
      return shader;
    });
    const program = gl.createProgram();
    shaders.forEach(shader => gl.attachShader(program,shader));
    gl.linkProgram(program);
    shaders.forEach(shader => gl.deleteShader(shader));
    if (!gl.getProgramParameter(program,gl.LINK_STATUS)) {
      gl.deleteProgram(program);
      return;
    }

    gl.useProgram(program);
    const buffer = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
    gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
    const position = gl.getAttribLocation(program,'position');
    gl.enableVertexAttribArray(position);
    gl.vertexAttribPointer(position,2,gl.FLOAT,false,0,0);
    const uniform = name => gl.getUniformLocation(program,name);
    const time = uniform('time');
    const intensity = uniform('intensity');
    const rgb = hex => [1,3,5].map(offset => parseInt(hex.slice(offset,offset+2),16)/255);
    const data = settings.ribbons;
    gl.uniform4fv(uniform('shape[0]'),data.flatMap(r => [r.x,r.y,r.span,r.tilt]));
    gl.uniform2fv(uniform('character[0]'),data.flatMap(r => [r.phase,r.weight]));
    gl.uniform3fv(uniform('color[0]'),data.flatMap(r => rgb(r.color)));
    gl.uniform3fv(uniform('tip[0]'),data.flatMap(r => rgb(r.tip)));
    gl.uniform1f(uniform('amplitude'),settings.amplitude);
    gl.uniform1f(uniform('diffusion'),settings.diffusion);
    return {
      resize(quality) {
        const bounds = canvas.getBoundingClientRect();
        const ratio = Math.min(devicePixelRatio,1.5)*settings.pixelScale*quality;
        const width = Math.max(2,Math.min(maxWidth,Math.round(bounds.width*ratio)));
        const height = Math.max(2,Math.round(width*9/16));
        if (canvas.width === width && canvas.height === height) return;
        canvas.width = width;
        canvas.height = height;
        gl.viewport(0,0,width,height);
      },
      draw(elapsed,amount) {
        gl.uniform1f(time,elapsed*settings.speed);
        gl.uniform1f(intensity,settings.intensity*amount);
        gl.drawArrays(gl.TRIANGLES,0,3);
      },
      dispose() {gl.deleteBuffer(buffer);gl.deleteProgram(program);}
    };
  }

  function mount(host, {maxWidth=settings.maxWidth}={}) {
    const motion = matchMedia('(prefers-reduced-motion: reduce)');
    const canvas = host.querySelector('canvas');
    const output = renderer(canvas,maxWidth);
    const fade = {value:window.gsap && !motion.matches ? .24 : 1};
    host.style.setProperty('--aurora-opacity',settings.opacity);
    if (output) host.classList.add('has-shader');
    const tween = fade.value < 1
      ? gsap.to(fade,{value:1,duration:2.35,ease:'sine.out'})
      : null;
    let frame;
    let last;
    let elapsed = 0;
    let slow = 0;
    let quality = 1;

    function draw(now) {
      const delta = last === undefined ? 0 : now-last;
      if (delta > 24) slow += 1;
      else slow = Math.max(0,slow-1);
      if (slow > 12 && quality > .6) {
        quality *= .77;
        output.resize(quality);
        slow = 0;
      }
      elapsed += Math.min(delta,55)/1000;
      last = now;
      output.draw(elapsed,fade.value);
      frame = requestAnimationFrame(draw);
    }

    function sync() {
      cancelAnimationFrame(frame);
      frame = undefined;
      last = undefined;
      host.classList.toggle('is-paused',document.hidden || motion.matches);
      if (!output || !host.classList.contains('has-shader') || document.hidden) return;
      output.resize(quality);
      if (motion.matches) output.draw(elapsed,1);
      else frame = requestAnimationFrame(draw);
    }

    function resize() {
      if (output && host.classList.contains('has-shader') && !document.hidden) {
        output.resize(quality);
        if (motion.matches) output.draw(elapsed,1);
      }
    }

    const listeners = new AbortController();
    const options = {signal:listeners.signal};
    canvas.addEventListener('webglcontextlost',() => {
      host.classList.remove('has-shader');
      sync();
    },options);
    motion.addEventListener('change',sync,options);
    document.addEventListener('visibilitychange',sync,options);
    window.addEventListener('resize',resize,options);
    document.addEventListener('fullscreenchange',resize,options);
    sync();

    return {
      pause() {
        cancelAnimationFrame(frame);
        tween?.kill();
        listeners.abort();
        host.classList.add('is-paused');
      },
      dispose() {output?.dispose();}
    };
  }
  return {mount};
})();

