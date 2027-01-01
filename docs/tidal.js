// Tidal is a bundled, rigid two-part asset. Only decode its embedded buffers.
(() => {
  'use strict';

  function readCrate(bytes) {
    const header = new DataView(bytes);
    const size = header.getUint32(12,true);
    if (header.getUint32(0,true)!==0x46546c67 || header.getUint32(8,true)!==bytes.byteLength ||
        header.getUint32(16,true)!==0x4e4f534a || header.getUint32(size+24,true)!==0x004e4942)
      throw new Error('Invalid Tidal GLB');
    const g = JSON.parse(new TextDecoder().decode(new Uint8Array(bytes,20,size)));
    function read(index) {
      const a = g.accessors[index], v = g.bufferViews[a.bufferView];
      const Arr = a.componentType===5126 ? Float32Array : Uint16Array;
      return new Arr(bytes,28+size+(v.byteOffset||0)+(a.byteOffset||0),
        a.count*({VEC3:3,VEC4:4,SCALAR:1})[a.type]);
    }
    const parts = [];
    for (const node of g.nodes.filter(n=>n.mesh!==undefined)) {
      for (const p of g.meshes[node.mesh].primitives) {
        const vertices = read(p.attributes.POSITION);
        const m = g.materials[p.material].pbrMetallicRoughness;
        parts.push({
          moving: node.name==='Lid',
          pivot: node.translation || [0,0,0],
          vertices, indices: read(p.indices), screen: new Float32Array(vertices.length),
          color: m.baseColorFactor, metal: m.metallicFactor, rough: m.roughnessFactor
        });
      }
    }
    const clip = g.animations.find(a=>a.name==='Open');
    const track = clip.samplers[clip.channels[0].sampler];
    const times = read(track.input), q = read(track.output);
    // Every key rotates around local X. Interpolating this arc gives the same
    // rotation as spherical interpolation between the original quaternions.
    const angle = i => 2*Math.atan2(q[4*i],q[4*i+3]);
    function sample(fraction) {
      const t = times[0]+fraction*(times[times.length-1]-times[0]);
      let i=1;
      while (i<times.length-1 && t>times[i]) ++i;
      return angle(i-1)+(angle(i)-angle(i-1))*(t-times[i-1])/(times[i]-times[i-1]);
    }
    return {parts,sample};
  }

  function project(model, angle, yaw, elevation) {
    const cy=Math.cos(yaw), sy=Math.sin(yaw), ce=Math.cos(elevation), se=Math.sin(elevation);
    let lo=Infinity, hi=-Infinity;
    for (const {moving,pivot,vertices,screen} of model.parts) {
      const c=moving?Math.cos(angle):1, s=moving?Math.sin(angle):0;
      for(let i=0;i<vertices.length;i+=3) {
        const x=vertices[i]+pivot[0], h=vertices[i+1], z=vertices[i+2];
        const y=h*c-z*s+pivot[1], depth=x*sy+(h*s+z*c+pivot[2])*cy;
        screen[i]=x*cy-(h*s+z*c+pivot[2])*sy;
        screen[i+1]=depth*se-y*ce;
        screen[i+2]=depth*ce+y*se;
        lo=Math.min(lo,screen[i+1]); hi=Math.max(hi,screen[i+1]);
      }
    }
    return {lo,hi};
  }

  // Rasterize front-facing triangles with a depth buffer for the recessed
  // hardware and moving lid. No network dependencies or WebGL requirement.
  function raster(model, image, depth, scale, base) {
    const {width:w,height:h,data}=image;
    depth.fill(-Infinity);data.fill(0);
    const srgb = v => Math.round(255*Math.pow(Math.min(1,v),1/2.2));
    for(const {screen:p,indices,color,metal,rough} of model.parts) {
      for(let i=0;i<indices.length;i+=3) {
        const a=indices[i]*3, b=indices[i+1]*3, c=indices[i+2]*3;
        const ux=p[b]-p[a], uy=p[b+1]-p[a+1], uz=p[b+2]-p[a+2];
        const vx=p[c]-p[a], vy=p[c+1]-p[a+1], vz=p[c+2]-p[a+2];
        const area=uy*vx-ux*vy;
        if (area<=1e-10) continue;
        const nx=uz*vy-uy*vz, ny=ux*vz-uz*vx;
        const norm=Math.hypot(nx,ny,area);
        const key=Math.max(0,(-.48*nx-.65*ny+.59*area)/norm);
        const rim=Math.max(0,(.89*nx-.33*ny-.27*area)/norm);
        const glint=Math.pow(Math.max(0,(-.27*nx-.365*ny+.89*area)/norm),36-rough*18)*(.022+.23*metal);
        const light=.39+.88*key-.13*ny/norm;
        const r=srgb(color[0]*light+glint+.004*rim);
        const g=srgb(color[1]*(light+.31*rim)+glint+.013*rim);
        const blue=srgb(color[2]*(light+.44*rim)+glint+.028*rim);
        const ax=w*.5+p[a]*scale, ay=base+p[a+1]*scale;
        const x1=Math.max(0,Math.ceil(ax+scale*Math.min(0,ux,vx)));
        const x2=Math.min(w-1,Math.floor(ax+scale*Math.max(0,ux,vx)));
        const y1=Math.max(0,Math.ceil(ay+scale*Math.min(0,uy,vy)));
        const y2=Math.min(h-1,Math.floor(ay+scale*Math.max(0,uy,vy)));
        const inv=1/(area*scale);
        for(let y=y1;y<=y2;++y){
          const yd=y-ay;
          for(let x=x1;x<=x2;++x){
            const xd=x-ax, u=(vx*yd-vy*xd)*inv, v=(uy*xd-ux*yd)*inv;
            if (u<0 || v<0 || u+v>1) continue;
            const id=y*w+x,d=p[a+2]+u*uz+v*vz;
            if (d<=depth[id]) continue;
            depth[id]=d;
            const k=id*4;
            data[k]=r;data[k+1]=g;data[k+2]=blue;data[k+3]=255;
          }
        }
      }
    }
  }

  async function mount() {
    const $=id=>document.getElementById(id);
    const canvas=$('viewer'), range=$('lid'), spin=$('spin');
    const response=await fetch('./Tidal.glb');
    if(!response.ok) throw new Error('Missing asset');
    const model=readCrate(await response.arrayBuffer());
    const layer=document.createElement('canvas'), ink=layer.getContext('2d');
    const g=canvas.getContext('2d'), quiet=matchMedia('(prefers-reduced-motion: reduce)');
    let playing=!quiet.matches, time=+range.value/100, yaw=.51, pitch=.44;
    let drag=null, active=true, previous=0, raf=0, image, depth;
    canvas.style.touchAction='pan-y';
    canvas.style.cursor='grab';
    function draw() {
      const rect=canvas.getBoundingClientRect();
      if(!rect.width||!rect.height) return;
      const ratio=Math.min(2,Math.max(1.5,window.devicePixelRatio||1),1080/Math.max(rect.width,rect.height));
      const w=Math.round(rect.width*ratio),h=Math.round(rect.height*ratio);
      if(!image||w!==image.width||h!==image.height) {
        canvas.width=layer.width=w;canvas.height=layer.height=h;
        image=ink.createImageData(w,h);depth=new Float32Array(w*h);
      }
      const phase=1-Math.abs(1-time), angle=model.sample(phase);
      range.value=Math.round(phase*100);
      const degrees=Math.round(Math.abs(angle)*180/Math.PI)+'°';
      $('lidvalue').textContent=degrees;
      range.setAttribute('aria-valuetext',degrees);
      const {lo,hi}=project(model,angle,yaw,pitch);
      const scale=Math.min(w/1.83,h/1.50,h*.87/(hi-lo));
      const base=h*.48-(lo+hi)*scale*.5;
      raster(model,image,depth,scale,base);
      g.clearRect(0,0,w,h);
      g.save();g.translate(w*.5,base);g.scale(scale,scale*Math.sin(pitch));
      const shadow=g.createRadialGradient(0,0,.12,0,0,.87);
      shadow.addColorStop(0,'#000c');shadow.addColorStop(.63,'#0007');shadow.addColorStop(1,'#0000');
      g.fillStyle=shadow;g.fillRect(-1,-1,2,2);
      g.strokeStyle='#85efdf44';g.lineWidth=1.5/scale;
      for (const r of [.78,.82]) {g.beginPath();g.arc(0,0,r,0,Math.PI*2);g.stroke()}
      g.restore();ink.putImageData(image,0,0);g.drawImage(layer,0,0);
    }
    function schedule() {
      if(playing && active && !document.hidden && !raf) raf=requestAnimationFrame(frame);
    }
    function frame(now) {
      raf=0;
      if(!playing || !active || document.hidden) return;
      const delta=now-previous;
      if(delta>=1000/30 || !previous) {
        const dt=previous?Math.min(.08,delta/1000):0;
        previous=now;
        time=(time+dt*.37)%2;
        draw();
      }
      schedule();
    }
    function toggle(next) {
      playing=next;
      spin.setAttribute('aria-pressed',String(next));
      previous=0;schedule();
    }
    spin.addEventListener('click',()=>toggle(!playing));
    range.addEventListener('input',()=>{toggle(false);time=+range.value/100;draw()});
    quiet.addEventListener('change',()=>{if(quiet.matches)toggle(false)});
    canvas.addEventListener('pointerdown',e=>{
      if(!e.isPrimary||e.button!==0)return;
      canvas.setPointerCapture(e.pointerId);
      drag={id:e.pointerId,x:e.clientX,y:e.clientY,yaw,pitch};
      canvas.style.cursor='grabbing';
    });
    canvas.addEventListener('pointermove',e=>{
      if(!drag||drag.id!==e.pointerId)return;
      yaw=drag.yaw-(e.clientX-drag.x)*.012;
      pitch=Math.max(.18,Math.min(.91,drag.pitch+(e.clientY-drag.y)*.006));
      draw();
    });
    canvas.addEventListener('lostpointercapture',()=>{canvas.style.cursor='grab';drag=null});
    canvas.tabIndex=0;
    canvas.addEventListener('keydown',e=>{
      if(!['ArrowRight','ArrowLeft','ArrowUp','ArrowDown'].includes(e.key))return;
      e.preventDefault();
      if(e.key==='ArrowRight'||e.key==='ArrowLeft') yaw+=e.key==='ArrowRight'?-.16:.16;
      else pitch=Math.max(.18,Math.min(.91,pitch+(e.key==='ArrowUp'?.08:-.08)));
      draw();
    });
    document.addEventListener('visibilitychange',()=>{previous=0;schedule()});
    new ResizeObserver(draw).observe(canvas);
    new IntersectionObserver(entries=>{active=entries[0].isIntersecting;previous=0;schedule()}).observe(canvas);
    draw();toggle(playing);
  }

  function start() {
    mount().catch(()=>{
      document.getElementById('modelFail').hidden=false;
      document.getElementById('spin').disabled=true;
      document.getElementById('lid').disabled=true;
    });
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',start,{once:true});
  else start();
})();
