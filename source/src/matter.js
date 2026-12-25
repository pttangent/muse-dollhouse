// Blender's finishes, for the browser. The light was path-traced on the 5090 and lies on the surfaces:
// a chart for the flats ('~'), a value at every corner for the rest. The sun itself is not in it; it is cast live.
import * as T from 'three'
import FN from './finish.json'
export const BASE=new URL('./public/',document.baseURI).href
export const shared={uDayMap:{value:null},uLampMap:{value:null},uMix:{value:new T.Vector2(1,.55)},uDayTint:{value:new T.Color(1,1,1)},uSpec:{value:1},uOn:{value:[0,1,2,3].map(()=>new T.Vector3(1,1,1))},uShare0:{value:null},uShare1:{value:null},uShare2:{value:null},uShare3:{value:null}}
// 'opal@5' is opal on switch 5; 'enamel#fan' is enamel that turns with the fan
export const plain=n=>n.replace('~','').split('@')[0].split('#')[0]
export const group=n=>n.includes('@')?+n.split('@')[1].split('#')[0]:-1
const loader=new T.TextureLoader(),cache={};let aniso=8;export const setAniso=v=>aniso=v
export function picture(url,srgb=true,wrap=true){
  return cache[url]??=loader.loadAsync(BASE+url).then(t=>{t.colorSpace=srgb?T.SRGBColorSpace:T.NoColorSpace;t.anisotropy=aniso;t.flipY=false;if(wrap)t.wrapS=t.wrapT=T.RepeatWrapping;return t})
}
export function finish(name){
  const n=plain(name),p=n.split(':')
  if(p[0]==='img')return FN.mats[p[2]]??(n.includes('ivy')?FN.mats.leaf:FN.mats.abs)
  return p[0]==='screen'?FN.mats.screen:FN.mats[n]??FN.mats.paint
}
function lit(m,{chart,rep=1,bump=0,rough=1,tiled=false,fuzz=0,thr=0}){
  const old=m.onBeforeCompile
  m.onBeforeCompile=s=>{
    Object.assign(s.uniforms,shared,{uFuzz:{value:fuzz}})
    s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>
      ${chart?'attribute vec2 uv1;varying vec2 vChart;':'attribute vec3 _day,_lamp,_w0,_w1,_w2,_w3;uniform vec3 uOn[4];varying vec3 vDay,vLamp;'}`)
      .replace('#include <begin_vertex>',`#include <begin_vertex>
      ${chart?'vChart=uv1;':'vDay=_day*_day;vDay*=vDay*16.;vLamp=_lamp*_lamp;vLamp*=vLamp*16.;vLamp*=dot(_w0*_w0,uOn[0])+dot(_w1*_w1,uOn[1])+dot(_w2*_w2,uOn[2])+dot(_w3*_w3,uOn[3]);'}`)
    s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
      uniform sampler2D uDayMap,uLampMap,uShare0,uShare1,uShare2,uShare3;uniform vec3 uOn[4];float sw(sampler2D s,vec2 p,vec3 o){vec3 w=texture2D(s,p).rgb;return dot(w*w,o);}uniform vec2 uMix;uniform vec3 uDayTint;uniform float uFuzz,uSpec;
      ${chart?'varying vec2 vChart;':'varying vec3 vDay,vLamp;'}
      vec3 un(vec3 e){e*=e;return e*e*16.;}`)
      .replace('#include <lights_fragment_maps>',`#include <lights_fragment_maps>
      ${chart?'vec3 day=un(texture2D(uDayMap,vChart).rgb),lamp=un(texture2D(uLampMap,vChart).rgb)*(sw(uShare0,vChart,uOn[0])+sw(uShare1,vChart,uOn[1])+sw(uShare2,vChart,uOn[2])+sw(uShare3,vChart,uOn[3]));':'vec3 day=vDay,lamp=vLamp;'}
      vec3 baked=day*uDayTint*uMix.x+lamp*uMix.y;
      irradiance=baked*PI;
      #ifdef USE_ENVMAP
        iblIrradiance=vec3(0.);   // the diffuse part is already in the paint
        float here=dot(baked,vec3(.3,.55,.15));radiance*=clamp(here*uSpec,0.,1.6);
      #endif`)
      .replace('#include <lights_fragment_end>',`#include <lights_fragment_end>
      reflectedLight.indirectDiffuse+=baked*diffuseColor.rgb*uFuzz*pow(1.-saturate(dot(geometryNormal,geometryViewDir)),2.2)*1.6;`)
    old?.(s)
  }
  m.customProgramCacheKey=()=>[chart,fuzz>0].join()+m.type
  return m
}
export async function material(full){
  const chart=full.endsWith('~'),n=plain(full),g=group(full),f=finish(full),p=n.split(':'),o={vertexColors:true,roughness:f.r,metalness:f.m,shadowSide:T.DoubleSide}
  if(f.kind==='screen'){const map=await picture(`tex/screen-${p[1]}.png`);map.magFilter=T.LinearFilter;const m=new T.MeshStandardMaterial({color:0x050505,roughness:.08,emissive:0xffffff,emissiveMap:map,emissiveIntensity:1.25});m.userData.lamp=[.75,1.05];m.userData.group=g;return m}
  if(f.em&&n!=='frost'){const q=Math.max(...f.em),k=Math.min(q,n==='lit'?14:n.startsWith('led')?5:3.2);const m=new T.MeshStandardMaterial({color:0x111111,roughness:.5,emissive:new T.Color(...f.em.map(v=>v/q)),emissiveIntensity:k});m.userData.lamp=[k*.7,k];m.userData.group=g;return m}
  if(f.kind==='glass'){
    const wet=n.includes('water'),m=new T.MeshPhysicalMaterial({color:wet?0xbfe0e4:0xffffff,roughness:.02,metalness:0,transparent:true,opacity:wet?.32:.055,depthWrite:false,side:T.DoubleSide,envMapIntensity:1})
    // glass is clear until one looks along it
    m.onBeforeCompile=s=>{s.uniforms.uSpec=shared.uSpec;s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>','float graze=pow(1.-saturate(abs(dot(normal,normalize(vViewPosition)))),4.);diffuseColor.a=mix(diffuseColor.a,.55,graze);\n#include <opaque_fragment>')}
    return m
  }
  if(f.kind==='gel')return new T.MeshPhysicalMaterial({vertexColors:true,roughness:.1,transparent:true,opacity:.62,depthWrite:false,side:T.DoubleSide})
  if(p[0]==='img'){const ivy=n.includes('ivy'),map=await picture(`maps/${p[1].replace(/\.\w+$/,'')}.webp`),t=f.t;const m=new T.MeshStandardMaterial({...o,map,alphaTest:ivy?.4:0,side:T.DoubleSide});return lit(m,{chart,fuzz:f.fuzz??0})}
  if(f.kind==='flora'){const map=await picture('maps/skin.webp');return lit(new T.MeshStandardMaterial({...o,map,side:T.DoubleSide}),{chart})}
  const m=new T.MeshStandardMaterial(o)
  if(f.cc){m.roughness=Math.min(f.r,.22)}
  if(f.t){
    const [map,nr]=await Promise.all([picture(`tex/${f.t}.jpg`),picture(`tex/${f.t}_nr.jpg`,false)]),k=`${f.t}@${f.rep}`
    const two=cache[k]??=[map,nr].map(t=>{const c=t.clone();c.repeat.set(f.rep,-f.rep);c.needsUpdate=true;return c})
    m.map=two[0];m.normalMap=two[1];m.normalScale.set(f.b*.9,f.b*.9);m.color.setScalar(FN.tiles[f.t][0])
    m.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader
      .replace('#include <roughnessmap_fragment>','float roughnessFactor=clamp(roughness*2.*texture2D(normalMap,vNormalMapUv).b,.03,1.);')
      .replace('#include <normal_fragment_maps>',ShaderXY)}
  }
  if(['leaf','lawn','sheer','page','paper','leafstem','bookcloth'].includes(n))m.side=T.DoubleSide
  if(n==='sheer'){m.transparent=true;m.opacity=.86}
  return lit(m,{chart,fuzz:f.fuzz??0})
}
// normal in xy only (blue carries the roughness)
const ShaderXY=T.ShaderChunk.normal_fragment_maps.replace(/vec3 mapN = texture2D\( normalMap, vNormalMapUv \)\.xyz \* 2\.0 - 1\.0;/g,'vec3 mapN=vec3(texture2D(normalMap,vNormalMapUv).xy*2.-1.,1.);mapN.z=sqrt(max(.05,1.-dot(mapN.xy,mapN.xy)));')
