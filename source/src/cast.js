// The two who live here. They are lit by a picture of the room taken where they are, and by the same sun.
import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {BASE} from './matter.js'
import {toon,ink,thicken} from './toon.js'
const K=.5,X=new T.Vector3(1,0,0),q=new T.Quaternion()
// extra turns on top of a clip, in degrees: bone, axis x y z
const SIT={'thigh.L':[-84,0,4],'thigh.R':[-84,0,-4],'shin.L':[80,0,0],'shin.R':[80,0,0]}
const TYPE={...SIT,'upper_arm.L':[-38,0,0],'upper_arm.R':[-38,0,0],'forearm.L':[-48,0,0],'forearm.R':[-48,0,0],head:[8,0,0]}
// lying on the quilt with his legs under him
const LOAF={neck_01:[25,0,0],neck_02:[18,0,0],head:[-14,0,0],tail_01:[-30,0,0]}
const SOFA={...SIT,'tail.01':[62,0,0],'tail.02':[0,0,60]}
const READ={...SOFA,'upper_arm.L':[-34,0,0],'upper_arm.R':[-34,0,0],'forearm.L':[-62,0,0],'forearm.R':[-62,0,0],neck:[6,0,0],head:[13,0,0]}
const UP={'tail_01':[-62,0,0],'tail_02':[-8,0,0],'tail_03':[-6,0,0]}   // a dog on a seat keeps his tail on it
const LIE={'thigh.L':[-12,0,3],'thigh.R':[-15,0,-3],'shin.L':[4,0,0],'shin.R':[9,0,0],'tail.01':[60,0,0]}
// where everybody is: [x,y,z,turn] and what they do there
// 'at' is the point they rest on: the middle of the seat, the cushion, the floor
export const PLACES={
  home:{eye:[9.9,7.5,19.4],at:[5.3,1.95,2.7],fov:32,her:{at:[5.58,0,4.12,.2],clip:'greet'},pair:1},
  work:{eye:[.42,1.62,7.35],at:[1.12,.80,4.9],fov:44,her:{at:[1.265,.495,4.50,-Math.PI/2],clip:'idle',pose:TYPE},him:{at:[1.22,.335,5.80,-Math.PI/2],clip:'sit',pose:UP}},
  read:{eye:[4.3,1.65,4.7],at:[.60,.80,2.45],fov:36,her:{at:[.655,.500,2.92,Math.PI/2],clip:'idle',pose:READ},him:{at:[.60,.495,2.43,Math.PI/2-.38],clip:'sit',pose:UP},book:1},
  tv:{eye:[3.62,1.38,1.02],at:[3.16,.84,3.75],fov:50,her:{at:[3.02,.455,3.56,Math.PI],clip:'idle',pose:SOFA},him:{at:[3.60,.455,3.52,Math.PI],clip:'sit',pose:UP}},
  game:{eye:[9.42,1.78,2.96],at:[9.22,.84,.70],fov:62,her:{at:[8.71,.565,1.00,Math.PI],clip:'idle',pose:TYPE},him:{at:[9.88,.47,1.02,Math.PI],clip:'sit',pose:UP}},
  eat:{eye:[7.0,1.55,9.0],at:[7.3,.84,5.1],fov:32,her:{at:[6.525,.495,5.20,Math.PI/2],clip:'idle',pose:TYPE},him:{at:[8.165,.345,5.20,-Math.PI/2],clip:'sit',pose:UP}},
  garden:{eye:[14.9,3.1,4.75],at:[11.6,.62,3.72],fov:35,her:{at:[11.45,0,4.2,1.45],clip:'headpat'},pair:1,tight:1},
  sleep:{eye:[6.1,4.7,3.6],at:[7.6,3.42,1.15],fov:42,her:{at:[7.96,3.42,1.17,0],clip:'idle',pose:LIE,lie:1},him:{at:[8.06,3.085,1.93,-1.25],clip:'idle',pose:LOAF,loaf:1}}
}
export async function cast(scene){
  const L=new GLTFLoader(),[a,b]=await Promise.all(['famu','duoduo'].map(n=>L.loadAsync(BASE+`cast/${n}.glb`)))
  const who=[a,b].map((g,i)=>{
    const o=new T.Group(),bones={},mats=[],inks=[],done=new Set(),s=g.scene;o.add(s);o.scale.setScalar(K);scene.add(o)
    s.traverse(x=>{
      if(x.isBone)bones[x.name]=x
      if(x.isMesh){x.frustumCulled=false
        if(!i&&!done.has(x.geometry)){done.add(x.geometry);thicken(x.geometry)}
        if(x.name.includes('outline')||x.material.name.includes('Outline')){x.material=ink(i?0x5a3826:0x34141f,i?'.030':'.022');inks.push(x.material);x.castShadow=x.receiveShadow=false;return}
        const n=toon(x.material,{face:!i&&/^head/.test(x.name),dog:!!i});if(n.map)n.map.anisotropy=8;x.material=n;x.castShadow=x.receiveShadow=true;mats.push(n)}
    })
    const mixer=new T.AnimationMixer(s),clips=Object.fromEntries(g.animations.map(c=>[c.name,c])),shade=blob();scene.add(shade)
    return {o,s,bones,mats,inks,mixer,clips,shade,i,now:null,pose:null,base:new Map()}
  })
  const play=(w,name,fade=0,speed=1)=>{const c=w.mixer.clipAction(w.clips[name]);c.timeScale=speed;if(w.now===c)return;if(fade&&w.now){c.reset().play();w.now.crossFadeTo(c,fade)}else{w.mixer.stopAllAction();c.reset().play();c.setEffectiveWeight(1)}w.now=c}
  const e=new T.Euler(),book=volume(),l=new T.Vector3(),r_=new T.Vector3();scene.add(book);book.visible=false
  let here='home',until=0,clock=0,job=null
  function go(name){
    here=name;job=null;until=0;who.forEach(w=>{w.mixer.timeScale=1;w.now=null})
    const p=PLACES[name];book.visible=!!p.book
    who.forEach((w,i)=>{
      const d=p.pair?p.her:i?p.him:p.her,[x,y,z,r]=d.at;w.pose=d.pose;w.o.position.set(x,y,z);w.o.rotation.set(0,r,0);w.s.position.set(p.pair||i?0:.5,0,0);w.s.rotation.set(0,0,0)
      if(d.lie){w.o.rotation.set(-1.36,0,0)}
      play(w,d.clip);w.shade.visible=!d.lie&&!d.loaf;w.floor=y
    })
    tick(0);if(!p.pair)who.forEach((w,i)=>{rest(w,i?p.him:p.her)})
    who.forEach(w=>w.surface=w.floor)
  }
  // put the body, not the origin, where it belongs
  const u=new T.Vector3()
  function rest(w,d){
    if(d.loaf)return
    const [x,y,z]=d.at;w.o.updateMatrixWorld(true)
    if(d.pose===SIT||d.pose===SOFA||d.pose===TYPE||d.pose===READ){w.bones.pelvis.getWorldPosition(u);w.o.position.add(new T.Vector3(x-u.x,y+.085-u.y,z-u.z));return}
    const P=[];if(d.lie){w.bones.pelvis.getWorldPosition(u);w.o.position.add(new T.Vector3(x-u.x,y+.125-u.y,z-u.z));return}
    w.s.traverse(m=>{if(!m.isSkinnedMesh||!m.visible||/hair|tail|outline/.test(m.name)||m.material.isMeshBasicMaterial)return;const J=m.geometry.attributes.skinIndex,G=m.geometry.attributes.skinWeight;m.skeleton.update();const n=m.geometry.attributes.position.count;for(let i=0;i<n;i+=5){let k=0;for(let c=1;c<4;c++)if(G.getComponent(i,c)>G.getComponent(i,k))k=c;if(/tail|ear|hair/.test(m.skeleton.bones[J.getComponent(i,k)].name))continue;m.getVertexPosition(i,u);P.push(u.clone().applyMatrix4(m.matrixWorld))}})
    const ys=P.map(p=>p.y).sort((a,b)=>a-b),low=ys[ys.length*.004|0],near=P.filter(p=>p.y<low+.05),c=near.reduce((a,p)=>a.add(p),new T.Vector3()).divideScalar(near.length)
    w.o.position.add(new T.Vector3(x-c.x,y-low,z-c.z))
  }
  const v=new T.Vector3()
  // ---- what they do together ----
  const say={}   // sounds, given by the page
  const stand=()=>!!PLACES[here].pair
  function together(clip,loops=2){   // both on the same clip, started on the same tick
    if(!stand())return;job=null;place_();who[0].pose=clip==='sit_together'?{'tail.01':[60,0,0],'tail.02':[0,0,60]}:null;who[1].pose=clip==='sit_together'?{tail_01:[-40,0,0]}:null;who.forEach(w=>play(w,clip,.28));clock=0;until=who[0].clips[clip].duration*loops
  }
  function place_(){const p=PLACES[here];who.forEach(w=>{const [x,y,z,r]=p.her.at;w.o.position.set(x,y,z);w.o.rotation.set(0,r,0);w.s.position.set(0,0,0);w.floor=w.surface=y})}
  function poke(i){   // a tap on one of them
    const w=who[i],p=PLACES[here];if(job)return
    if(stand()){if(i){say.bark?.();job=null;alone(w);play(w,'happy_bounce',.2);clock=0;until=w.clips.happy_bounce.duration*2}else together('headpat',2);return}
    if(i){say.bark?.();w.mixer.timeScale=2.6;w.tilt=1;clock=0;until=2.2}
    else if(!p.her.lie){w.pose=SIT===p.her.pose||p.her.pose===TYPE?SIT:SOFA;book.visible=false;play(w,'wave',.25);clock=0;until=w.clips.wave.duration}
  }
  // the dog has his own spot only inside the shared clips: give him the same one outside them
  function alone(w){const p=PLACES[here],[x,y,z,r]=p.her.at,k=K*.95,dx=.98,dz=.30;w.o.position.set(x+(Math.cos(r)*dx+Math.sin(r)*dz)*k,y,z+(-Math.sin(r)*dx+Math.cos(r)*dz)*k);w.o.rotation.set(0,r-1.0,0)}
  function fetch_(ball,land){   // she throws, he runs, he brings it back
    if(!stand()||job)return;place_();const d=who[1],h=who[0];alone(d);play(d,'idle',.2);play(h,'wave',.2);until=0
    const home=d.o.position.clone(),turn=d.o.rotation.y,goal=new T.Vector3(...land),dirn=goal.clone().sub(home);dirn.y=0;const L=dirn.length();dirn.normalize();const stop=goal.clone().addScaledVector(dirn,-.40)
    job={t:0,step:0,ball,home,turn,goal,stop,L,yaw:Math.atan2(dirn.x,dirn.z),from:new T.Vector3(),to:goal.clone()}
  }
  const V=new T.Vector3(),near=(a,b,k)=>{let d=((b-a+Math.PI)%(2*Math.PI)+2*Math.PI)%(2*Math.PI)-Math.PI;return a+d*k}
  function mouth(ball){const b=who[1].bones.head;who[1].o.updateMatrixWorld(true);b.getWorldPosition(V);const r=who[1].o.rotation.y;ball.position.set(V.x+Math.sin(r)*.155,V.y-.035,V.z+Math.cos(r)*.155)}
  function run(dt){
    const j=job,d=who[1],h=who[0];j.t+=dt
    if(j.step===0){   // in her hand, then away
      h.o.updateMatrixWorld(true);h.bones.handR.getWorldPosition(V);if(j.t<.75)j.ball.position.copy(V),j.from.copy(V);else{const u=Math.min(1,(j.t-.75)/.85);j.ball.position.lerpVectors(j.from,j.to,u);j.ball.position.y+=Math.sin(u*Math.PI)*.75;j.ball.rotation.x+=dt*14;if(u===1){j.step=1;j.t=0;say.bounce?.()}}
      if(j.t>.95){d.o.rotation.y=near(d.o.rotation.y,j.yaw,1-Math.exp(-dt*9))}
    }else if(j.step===1){const T_=j.L/1.55,u=Math.min(1,j.t/T_);play(d,'walk',.15,2.5);d.o.rotation.y=near(d.o.rotation.y,j.yaw,1-Math.exp(-dt*9));d.o.position.lerpVectors(j.home,j.stop,u*u*(3-2*u));const b=Math.max(0,.6-j.t);j.ball.position.y=j.to.y+Math.abs(Math.sin(j.t*13))*.10*b;if(u===1){j.step=2;j.t=0;play(d,'idle',.15)}}
    else if(j.step===2){d.nod=Math.sin(Math.min(1,j.t/.7)*Math.PI);if(j.t>.35)mouth(j.ball);if(j.t>.75){d.nod=0;j.step=3;j.t=0}}
    else if(j.step===3){const u=Math.min(1,j.t/(j.L/1.25));play(d,'walk',.15,2.1);d.o.rotation.y=near(d.o.rotation.y,j.yaw+Math.PI,1-Math.exp(-dt*7));d.o.position.lerpVectors(j.stop,j.home,u*u*(3-2*u));mouth(j.ball);if(u===1){j.step=4;j.t=0;play(d,'idle',.15)}}
    else{d.o.rotation.y=near(d.o.rotation.y,j.turn,1-Math.exp(-dt*6));if(j.t<.7)mouth(j.ball);else{const g=j.drop??=j.ball.position.clone();const u=Math.min(1,(j.t-.7)/.3);j.ball.position.set(g.x,T.MathUtils.lerp(g.y,j.to.y,u*u),g.z);if(u===1){job=null;say.bark?.();together('headpat',2)}}}
    d.floor=d.surface=PLACES[here].her.at[1]
  }
  function settle(){until=0;const p=PLACES[here];who.forEach((w,i)=>{w.mixer.timeScale=1;w.tilt=0;const d=p.pair?p.her:i?p.him:p.her;w.pose=d.pose;if(!p.pair)play(w,d.clip,.3)});book.visible=!!p.book;if(p.pair){place_();who.forEach(w=>play(w,p.her.clip,.3))}}
  function tick(dt){if(until&&(clock+=dt)>until)settle();if(job)run(dt);for(const w of who){
    // the mixer only writes what has changed: hand it back its own bones before turning them again
    for(const [b,was] of w.base)b.quaternion.copy(was);w.base.clear();w.mixer.update(dt)
    const extra=w.i&&(w.tilt||w.nod)?{head:[(w.nod||0)*30,0,(w.tilt||0)*16*Math.sin(clock*3)],neck_01:[(w.nod||0)*48,0,0],neck_02:[(w.nod||0)*30,0,0]}:null
    if(w.pose||extra)for(const [n,r] of [...Object.entries(w.pose??{}),...Object.entries(extra??{})]){const b=w.bones[n]??w.bones[n.replace('.','')];if(b){if(!w.base.has(b))w.base.set(b,b.quaternion.clone());b.quaternion.multiply(q.setFromEuler(e.set(...r.map(T.MathUtils.degToRad))))}}
    const r=w.bones.pelvis??w.bones.root??w.bones.spine_01;if(r){w.o.updateMatrixWorld(true);r.getWorldPosition(v);w.shade.position.set(v.x,(w.surface??w.floor)+.012,v.z)}
  }
    if(book.visible){const w=who[0];w.o.updateMatrixWorld(true);w.bones.handL.getWorldPosition(l);w.bones.handR.getWorldPosition(r_);book.position.copy(l).add(r_).multiplyScalar(.5);book.rotation.set(0,w.o.rotation.y,0);book.translateY(.035);book.translateZ(.045);book.rotateX(.62)}
  }
  return {who,go,tick,book,together,poke,fetch:fetch_,say,stand,busy:()=>!!job}
}
function blob(){
  const c=document.createElement('canvas');c.width=c.height=128;const g=c.getContext('2d'),r=g.createRadialGradient(64,64,4,64,64,64);r.addColorStop(0,'rgba(20,10,4,.62)');r.addColorStop(.45,'rgba(20,10,4,.30)');r.addColorStop(1,'rgba(20,10,4,0)');g.fillStyle=r;g.fillRect(0,0,128,128)
  const m=new T.Mesh(new T.PlaneGeometry(.62,.62),new T.MeshBasicMaterial({map:new T.CanvasTexture(c),transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2}));m.rotation.x=-Math.PI/2;m.renderOrder=1;return m
}

// a picture book, open
function volume(){
  const g=new T.Group(),W=.125,H=.165,cover=new T.MeshStandardMaterial({color:0xa8402c,roughness:.7}),c=document.createElement('canvas');c.width=256;c.height=320;const x=c.getContext('2d');x.fillStyle='#f4ead2';x.fillRect(0,0,256,320);x.fillStyle='#8fb7c9';x.fillRect(24,26,208,130);x.fillStyle='#e9b44c';x.beginPath();x.arc(178,70,24,0,7);x.fill();x.fillStyle='#6f9a5c';x.beginPath();x.ellipse(110,170,140,44,0,Math.PI,0);x.fill();x.fillStyle='#8a7f70';for(let i=0;i<7;i++)x.fillRect(28,186+i*17,i===6?110:200-(i%3)*14,4)
  const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;const page=new T.MeshStandardMaterial({map:t,roughness:.85,side:T.DoubleSide})
  for(const s of [-1,1]){
    const q=new T.PlaneGeometry(W,H,14,1),P=q.attributes.position;for(let i=0;i<P.count;i++){const u=(P.getX(i)+W/2)/W,f=s>0?u:1-u;P.setXYZ(i,s*f*W,.004+.020*Math.sin(Math.min(1,f*1.25)*Math.PI)*(1-f*.45)+.006,-P.getY(i))}q.computeVertexNormals();const m=new T.Mesh(q,page);m.castShadow=m.receiveShadow=true
    const b=new T.Mesh(new T.BoxGeometry(W+.006,.004,H+.010),cover);b.position.set(s*(W/2+.002),.002,0);b.castShadow=true;g.add(m,b)
  }
  return g
}
