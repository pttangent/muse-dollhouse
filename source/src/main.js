import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js'
import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {DRACOLoader} from 'three/addons/loaders/DRACOLoader.js'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js'
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js'
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js'
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js'
import {material,finish,plain,shared,setAniso,picture,BASE} from './matter.js'
import {cast,PLACES} from './cast.js'
import {read} from './toon.js'
import {things,NAMES} from './things.js'
import * as sound from './sound.js'
const $=s=>document.querySelector(s),small=matchMedia('(max-width:720px),(pointer:coarse)').matches,ask=new URLSearchParams(location.search)
const R=new T.WebGLRenderer({canvas:$('#view'),antialias:true,powerPreference:'high-performance'})
R.setPixelRatio(Math.min(devicePixelRatio,small?1.6:2));R.toneMapping=T.AgXToneMapping;R.toneMappingExposure=1;R.shadowMap.enabled=true;R.shadowMap.type=T.PCFShadowMap;R.shadowMap.autoUpdate=false;setAniso(R.capabilities.getMaxAnisotropy())
const scene=new T.Scene(),cam=new T.PerspectiveCamera(32,1,.05,160),ctl=new OrbitControls(cam,R.domElement);ctl.enableDamping=true;ctl.dampingFactor=.07;ctl.minDistance=.7;ctl.maxDistance=62;ctl.maxPolarAngle=1.52;ctl.zoomSpeed=.7
const W=10.6,D=6.8,H=5.4,TH=.22
// the sun comes in from the left, as in the bake; the missing wall and roof still stand in its way
const sun=new T.DirectionalLight(new T.Color(1,.667,.393),13.5),dir=new T.Vector3(-1,.6,.42).normalize();sun.position.set(5.5,2,3.4).addScaledVector(dir,16);sun.target.position.set(5.5,2,3.4);sun.castShadow=true
sun.shadow.mapSize.set(small?2048:4096,small?2048:4096);Object.assign(sun.shadow.camera,{left:-8.5,right:8.5,top:7,bottom:-6,near:1,far:34});sun.shadow.bias=-.0004;sun.shadow.normalBias=.012;sun.shadow.radius=2.2;scene.add(sun,sun.target)
const ghost=new T.MeshBasicMaterial({colorWrite:false,depthWrite:false,side:T.DoubleSide})
for(const [s,p] of [[[W+TH,H+.1,.02],[(W-TH)/2,H/2,D+.04]],[[W+2*TH,.02,D+TH],[W/2,H+.06,(D-TH)/2]]]){const g=new T.Mesh(new T.BoxGeometry(...s),ghost);g.position.set(...p);g.castShadow=true;scene.add(g)}
// a plain paper sky
const sky=new T.Mesh(new T.SphereGeometry(80,32,20),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,uniforms:{a:{value:new T.Color()},b:{value:new T.Color()}},vertexShader:'varying float h;void main(){h=normalize(position).y;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'uniform vec3 a,b;varying float h;void main(){gl_FragColor=vec4(mix(b,a,smoothstep(-.15,.55,h)),1.);}'}));scene.add(sky)
const rt=new T.WebGLRenderTarget(4,4,{type:T.HalfFloatType,samples:small?2:4}),fx=new EffectComposer(R,rt),bloom=new UnrealBloomPass(new T.Vector2(4,4),.16,.5,1.6);fx.addPass(new RenderPass(scene,cam));fx.addPass(bloom);fx.addPass(new OutputPass())
// a little of the print: deeper shadows, fuller colour, a soft edge
const grade=new ShaderPass({uniforms:{tDiffuse:{value:null},k:{value:new T.Vector3(.42,1.22,.16)}},vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:`uniform sampler2D tDiffuse;uniform vec3 k;varying vec2 v;
  void main(){vec3 c=texture2D(tDiffuse,v).rgb;c=mix(c,c*c*(3.-2.*c),k.x);float l=dot(c,vec3(.25,.6,.15));c=max(mix(vec3(l),c,k.y),0.);vec2 q=v-.5;c*=1.-k.z*smoothstep(.25,.95,dot(q,q)*2.2);
  float n=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5;gl_FragColor=vec4(c+n/255.,1.);}`});fx.addPass(grade)
const pm=new T.PMREMGenerator(R),eye=new T.CubeCamera(.05,60,new T.WebGLCubeRenderTarget(256,{type:T.HalfFloatType,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter}));scene.add(eye)
const peek=new T.CubeCamera(.05,60,new T.WebGLCubeRenderTarget(32,{type:T.HalfFloatType}));scene.add(peek);let asked=0
const lamps=[];let toys,two,place='home',hour=0,held=null,old={},envs={}
function photo(key,p,hide){hide.forEach(o=>o.visible=false);const e=shared.uSpec.value,env=scene.environment;scene.environment=null;eye.position.set(...p);eye.update(R,scene);scene.environment=env;hide.forEach(o=>o.visible=true);const n=pm.fromCubemap(eye.renderTarget.texture);old[key]?.dispose();old[key]=n;return n.texture}
const C=(a,b,c)=>new T.Color(a,b,c),mix=(a,b,t)=>a.clone().lerp(b,t),S=T.MathUtils.smoothstep,Lp=T.MathUtils.lerp
function light(h){   // 0 day, .5 dusk, 1 night
  hour=h;const go=S(h,.02,.48),night=S(h,.45,1),d=Lp(Lp(1,.19,go),.050,night)
  shared.uMix.value.set(d,Lp(.62,1.55,S(h,.05,.55)));shared.uDayTint.value.copy(mix(mix(C(1,1,1),C(1.12,.86,.92),go),C(.50,.72,1.5),night))
  sun.intensity=13.5*(1-S(h,.02,.30));sun.color.copy(mix(C(1,.667,.393),C(1,.45,.20),S(h,0,.3)));sun.visible=sun.intensity>.02
  sky.material.uniforms.a.value.copy(mix(mix(C(.60,.72,.88),C(.30,.27,.42),go),C(.012,.018,.045),night));sky.material.uniforms.b.value.copy(mix(mix(C(.80,.82,.82),C(.95,.52,.36),go),C(.030,.036,.075),night))
  glow();bloom.strength=Lp(.05,.30,S(h,.1,.6));R.toneMappingExposure=Lp(1.04,1.45,night)
  R.shadowMap.needsUpdate=true;stale=6
}
const glow=()=>{for(const m of lamps)m.emissiveIntensity=Lp(...m.userData.lamp,S(hour,.05,.45))*(m.userData.group<0||!toys?1:toys.lit[m.userData.group])}
let stale=0,before=0,turn=null
function relight(){if(!two)return;const hide=two.who.flatMap(w=>[w.o,w.shade]);R.shadowMap.needsUpdate=true
  scene.environment=photo('room',[5.2,1.7,4.4],hide);shared.uSpec.value=.95/Math.max(.12,shared.uMix.value.x*.55+shared.uMix.value.y*.42)
  const turn_=++asked;two.who.forEach(async w=>{   // each reads the light where it stands
    const p=w.o.position;hide.forEach(o=>o.visible=false);const env=scene.environment;scene.environment=null;peek.position.set(p.x,p.y+(w.i?.45:.75),p.z);peek.update(R,scene);scene.environment=env;hide.forEach(o=>o.visible=true)
    const q=await read(R,peek.renderTarget);if(turn_!==asked)return
    const l=v=>v.x*.3+v.y*.55+v.z*.15,even=(v,t)=>{const m=l(v);return new T.Color(Lp(v.x,m,t),Lp(v.y,m,t),Lp(v.z,m,t))},b=Math.max(l(q.lit),.0001),aim=Lp(.95,.42,S(hour,.25,1))*Math.min(1.25,Math.max(.55,(b/(Lp(.42,.10,S(hour,.2,.9))))**.35))
    const lit=even(q.lit,.55).multiplyScalar(aim/b),sh=even(q.dark,.35);sh.multiplyScalar(aim*.60/Math.max(.0001,sh.r*.3+sh.g*.55+sh.b*.15)).lerp(new T.Color(.62,.50,.78).multiplyScalar(aim*.95),.35)
    const key=q.key.clone().add(new T.Vector3(0,.45,0)).addScaledVector(cam.position.clone().sub(p).normalize(),.55).normalize()
    w.mats.forEach(m=>{const u=m.userData.u;u.uLit.value.copy(lit);u.uShade.value.copy(sh);u.uKey.value.copy(key);u.uRim.value.copy(lit);u.uSunny.value.copy(sun.color).multiplyScalar(.55*Math.min(1,sun.intensity/13.5))})
    w.inks.forEach(m=>m.color.copy(m.userData.ink).multiplyScalar(Lp(1,.45,S(hour,.3,1))))
  })
}
const ease=t=>t<.5?4*t*t*t:1-(2-2*t)**3/2
function fit(p){   // a narrow screen steps back; where there is a wall behind it, it opens the lens instead
  const a=cam.aspect,at=new T.Vector3(...p.at),e=new T.Vector3(...p.eye).sub(at),D2=Math.PI/180,near=place==='game'||place==='tv',home=place==='home'
  if(near){const wide=2*Math.atan(Math.tan(p.fov*D2/2)*Math.min(1,1.18/a))/D2;return {at,eye:at.clone().add(e),fov:Math.min(80,wide)}}
  const k=Math.max(1,Math.min((home?1.55:1.0)/a,home?3.6:2.1));return {at,eye:at.clone().add(e.multiplyScalar(k)),fov:p.fov}
}
export function go(name,now){
  if((name==='sleep')!==(place==='sleep')&&!now){if(name==='sleep'){before=hour;turn=.86}else turn=before}
  place=name;const p=fit(PLACES[name]);two.go(name);toys.ball.position.copy(toys.ballHome);$('#acts').hidden=!PLACES[name].pair;for(const b of $('#acts').children)b.hidden=!!PLACES[name].tight&&b.dataset.act==='chase';relight();document.querySelectorAll('#bar button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.to===name))
  if(now){cam.position.copy(p.eye);ctl.target.copy(p.at);cam.fov=p.fov;cam.updateProjectionMatrix();ctl.update();held=null}
  else held={t:0,a:cam.position.clone(),b:p.eye,c:ctl.target.clone(),d:p.at,f:cam.fov,g:p.fov,far:cam.position.distanceTo(p.eye)}
}
const I={home:['全景','M3 11 12 4l9 7M6 9.5V20h12V9.5'],work:['工作','M4 5h16v11H4zM9 20h6M12 16v4'],read:['讀書','M12 7c-2-2-5-2-8-1.500V18c3-.5 6-.5 8 1.500 2-2 5-2 8-1.500V5.500C17 5 14 5 12 7zM12 7v12'],tv:['電視','M4 8h16v11H4zM8 3l4 5 4-5'],game:['遊戲','M7 8h10a4 4 0 0 1 4 5l-1 4c-.6 2-3 2-4 .5L14.500 15h-5L8 17.500C7 19 4.600 19 4 17l-1-4a4 4 0 0 1 4-5zM8 10.500v3M6.500 12h3M16 11.500h.01M17.800 13h.01'],eat:['吃飯','M4 12h16a8 8 0 0 1-16 0zM9 8c-1-1 1-2 0-4M14 8c-1-1 1-2 0-4'],garden:['花園','M12 21v-9M12 12c0-4 3-6 7-6 0 4-3 6-7 6zM12 15c0-3-2.500-5-6-5 0 3 2.500 5 6 5z'],sleep:['睡覺','M19 14.500A8 8 0 1 1 10 4a6.500 6.500 0 0 0 9 10.500z']}
async function start(){
  const bar=v=>$('#load i').style.setProperty('--p',v+'%'),draco=new DRACOLoader().setDecoderPath(new URL('./public/draco/',document.baseURI).href),L=new GLTFLoader().setDRACOLoader(draco),big=small?'-2k':''
  const [g,day,lamp]=await Promise.all([L.loadAsync(BASE+'house.glb',e=>bar(70*e.loaded/(e.total||3e7))),picture(`day${big}.webp`,false,false),picture(`lamp${big}.webp`,false,false)]),share=await Promise.all([0,1,2,3].map(k=>picture(`share${k}${big}.webp`,false,false)));share.forEach((t,k)=>shared['uShare'+k].value=t)
  shared.uDayMap.value=day;shared.uLampMap.value=lamp;const ms=[];g.scene.traverse(o=>o.isMesh&&ms.push(o));let n=0
  await Promise.all(ms.map(async o=>{const f=o.material.name;o.material=await material(f);o.name=f;const k=finish(f),clear=o.material.transparent&&k.kind,f_=plain(f);o.castShadow=!clear&&!k.em&&f_!=='sheer';o.receiveShadow=true;o.renderOrder=clear?3:0;o.matrixAutoUpdate=false;if(o.material.userData.lamp)lamps.push(o.material);bar(70+25*++n/ms.length)}))
  scene.add(g.scene);[two,toys]=await Promise.all([cast(scene),things(scene,g.scene,W,D,H,()=>{glow();stale=3})]);toys.with(two);Object.assign(two.say,{bark:sound.bark,bounce:sound.bounce});controls();const nav=$('#bar');for(const [k,[t,d]] of Object.entries(I)){const b=document.createElement('button');b.dataset.to=k;b.setAttribute('aria-label',t);b.innerHTML=`<svg viewBox="0 0 24 24"><path d="${d}"/></svg><span>${t}</span>`;b.onclick=()=>go(k);nav.append(b)}
  resize();light(+(ask.get('h')??0));$('#hour').value=hour;$('#hour').oninput=e=>{turn=null;light(+e.target.value)};go(PLACES[ask.get('at')]?ask.get('at'):'home',true);stale=0;relight();await R.compileAsync(scene,cam);nav.hidden=$('#sun').hidden=false;$('#load').classList.add('done');ctl.addEventListener('start',()=>held=null);clock();window.doll={ready:true,R,scene,cam,ctl,two,go,light,sun,shared,PLACES,toys}
}
function resize(){const w=innerWidth,h=innerHeight;R.setSize(w,h,false);fx.setPixelRatio(R.getPixelRatio());fx.setSize(w,h);cam.aspect=w/h;cam.updateProjectionMatrix()}
const LAND={home:[5.86,.034,6.28],garden:[11.65,.034,1.55]},ACTS=[['headpat','摸摸頭',3],['greet','打招呼',2],['dance','跳舞',4],['chase','追追',2],['sit_together','坐一起',3],['ball','丟球']]
const CLOSE={eye:[6.7,1.75,9.6],at:[5.72,.72,4.5],fov:34}
function act(k){if(place==='home'&&cam.position.distanceTo(ctl.target)>8){const p=fit(CLOSE);held={t:0,a:cam.position.clone(),b:p.eye,c:ctl.target.clone(),d:p.at,f:cam.fov,g:p.fov,far:9}}
  if(k==='ball')two.fetch(toys.ball,LAND[place]);else two.together(k,ACTS.find(a=>a[0]===k)[2])}
function controls(){
  const P=$('#panel'),A=$('#acts'),btn=$('#lamps'),tip=$('#tip'),B={};for(const [k,t] of ACTS){const b=document.createElement('button');b.textContent=t;b.dataset.act=k;b.onclick=()=>act(k);A.append(b)}
  const every=document.createElement('button');every.className='all';const nine=toys.L.slice(0,9),label=()=>every.textContent=nine.some(n=>toys.on[n])?'關掉所有的燈':'打開所有的燈';every.onclick=()=>{toys.all(!nine.some(n=>toys.on[n]))};P.append(every)
  for(const [n,t] of Object.entries(NAMES)){const b=B[n]=document.createElement('button');b.textContent=t;b.setAttribute('aria-pressed',toys.on[n]);b.onclick=()=>toys.set(n);P.append(b)}
  toys.onset=(n,v)=>{B[n].setAttribute('aria-pressed',v);label()};label();const show=v=>{P.hidden=!v;btn.setAttribute('aria-expanded',v)};btn.onclick=()=>show(P.hidden);addEventListener('keydown',e=>e.key==='Escape'&&show(false))
  // a tap is a tap; a drag still turns the house
  const ray=new T.Raycaster(),m=new T.Vector2(),at=e=>{m.set(e.clientX/innerWidth*2-1,1-e.clientY/innerHeight*2);ray.setFromCamera(m,cam);return toys.pick(ray.ray)},el=R.domElement;let d=null
  el.addEventListener('pointerdown',e=>{d=[e.clientX,e.clientY,performance.now()];tip.hidden=true;show(false)})
  el.addEventListener('pointerup',e=>{if(!d||Math.hypot(e.clientX-d[0],e.clientY-d[1])>7||performance.now()-d[2]>500){d=null;return}d=null;const k=at(e);if(k==='famu')two.poke(0);else if(k==='duo')two.poke(1);else if(k==='ball'){if(PLACES[place].pair)act('ball')}else if(k)toys.set(k)})
  el.addEventListener('pointermove',e=>{if(e.pointerType!=='mouse'||e.buttons)return;const k=at(e),t=k==='famu'?'Famu':k==='duo'?'DuoDuo':k==='ball'?(PLACES[place].pair?'丟球':''):NAMES[k];el.style.cursor=t?'pointer':'';tip.hidden=!t;if(t){tip.textContent=t;tip.style.left=e.clientX+'px';tip.style.top=e.clientY+'px'}});el.addEventListener('pointerleave',()=>tip.hidden=true)
}
addEventListener('resize',()=>{resize();if(place&&two&&!held){const p=fit(PLACES[place]);cam.fov=p.fov;cam.updateProjectionMatrix()}})
let last=0,beat=0
function clock(t=0){requestAnimationFrame(clock);const dt=Math.min(.05,(t-last)/1000);last=t;two.tick(dt);toys.tick(dt)
  if(held){held.t+=dt/Math.min(2.6,1.2+held.far*.09);const k=ease(Math.min(1,held.t));cam.position.lerpVectors(held.a,held.b,k);cam.position.y+=Math.sin(k*Math.PI)*Math.min(1,held.far*.05);ctl.target.lerpVectors(held.c,held.d,k);cam.fov=Lp(held.f,held.g,k);cam.updateProjectionMatrix();if(held.t>=1)held=null}
  if(turn!==null){const h=hour+Math.sign(turn-hour)*Math.min(Math.abs(turn-hour),dt*.55);light(h);$('#hour').value=h;if(h===turn)turn=null}
  ctl.update();if(stale&&!--stale)relight();if(sun.visible&&beat++%3===0)R.shadowMap.needsUpdate=true;fx.render(dt)}
start().catch(e=>{console.error(e);window.doll={error:String(e?.stack??e)}})
