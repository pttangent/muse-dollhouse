// Drawn, in a room that is not. The colours of light and shade are read from the room where they stand.
import * as T from 'three'
import {LightProbeGenerator} from 'three/addons/lights/LightProbeGenerator.js'
export function toon(src,{face=false,dog=false}={}){
  const u={uLit:{value:new T.Color(1,1,1)},uShade:{value:new T.Color(.6,.55,.62)},uKey:{value:new T.Vector3(-.5,.7,.5)},uRim:{value:new T.Color(1,1,1)},uSunny:{value:new T.Color(0,0,0)}}
  const m=new T.MeshLambertMaterial({map:src.map,side:src.side,alphaTest:src.alphaTest});m.userData.u=u
  m.onBeforeCompile=s=>{
    Object.assign(s.uniforms,u)
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 tW;').replace('#include <project_vertex>','#include <project_vertex>\ntW=(modelMatrix*vec4(transformed,1.)).xyz;')
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform vec3 uLit,uShade,uKey,uRim,uSunny;varying vec3 tW;')
      .replace('#include <opaque_fragment>',`
        vec3 base=diffuseColor.rgb,wn=normalize(inverseTransformDirection(normal,viewMatrix)),wv=normalize(cameraPosition-tW);
        // the sun, with the shadows that fall on them, taken back out of the lighting as one number
        float sun=dot(reflectedLight.directDiffuse,vec3(1.))/max(1e-4,dot(base,vec3(1.)));sun=smoothstep(.16,.24,sun);
        float k=dot(wn,uKey)*.5+.5,w=fwidth(k)*1.2+.006;
        float a=smoothstep(.46-w,.46+w,k),b=smoothstep(.27-w,.27+w,k);
        ${face?'a=mix(1.,a,.35);b=1.;':''}
        vec3 deep=uShade*vec3(.80,.74,.86),light=mix(mix(deep,uShade,b),uLit,a);
        light+=uSunny*sun*${face?'.7':'1.'};
        float rim=smoothstep(.70,.76,1.-saturate(dot(wn,wv)))*smoothstep(.45,.75,k);
        outgoingLight=base*light+uRim*rim*${dog?'.10':'.14'}*(base+.15);
        #include <opaque_fragment>`)
  }
  m.customProgramCacheKey=()=>'toon'+face+dog
  return m
}
export const ink=(c,m)=>{const o=new T.MeshBasicMaterial({color:c,side:T.FrontSide});o.userData.ink=o.color.clone()
  // held a little behind the skin, so only the edge of a shape is drawn and not every fold in it
  o.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\nvec4 back=mvPosition;back.xyz+=normalize(back.xyz)*'+m+';vec4 q=projectionMatrix*back;gl_Position.z=q.z/q.w*gl_Position.w;')};o.customProgramCacheKey=()=>'ink'+m;return o}
// what the room gives: a bright side, a dark side, and where the bright side is
const dirs=[];for(let i=0;i<48;i++){const y=1-(i+.5)/24,r=Math.sqrt(1-y*y),a=i*2.39996;dirs.push(new T.Vector3(Math.cos(a)*r,y,Math.sin(a)*r))}
export async function read(R,target){
  const p=await LightProbeGenerator.fromCubeRenderTarget(R,target),c=new T.Vector3(),L=dirs.map(d=>{p.sh.getIrradianceAt(d,c);return new T.Vector3(Math.max(0,c.x),Math.max(0,c.y),Math.max(0,c.z)).multiplyScalar(1/Math.PI)}),lum=v=>v.x*.3+v.y*.55+v.z*.15
  const key=new T.Vector3();dirs.forEach((d,i)=>key.addScaledVector(d,lum(L[i])));key.normalize();const lit=new T.Vector3(),dark=new T.Vector3();let a=0,b=0
  dirs.forEach((d,i)=>{const k=d.dot(key);if(k>.4){lit.add(L[i]);a++}else if(k<-.2){dark.add(L[i]);b++}});return {key,lit:lit.divideScalar(a),dark:dark.divideScalar(b)}
}
// She was cut from flat pieces. One field for every piece, so nothing in front of another thing ends up behind it.
const g=(x,s)=>Math.exp(-x*x/(s*s)),S=T.MathUtils.smoothstep
const depth=(x,y)=>{x=Math.abs(x);let k=1.12+.30*S(y,.50,.95)+.22*S(y,1.55,1.95);k*=1+.24*g(x,.46)*S(y,.7,1.8);return 1+(k-1)*(1-.62*S(x,.50,.95))}
export function thicken(geo){
  const P=geo.attributes.position,N=geo.attributes.normal,e=1e-3,v=new T.Vector3()
  for(let i=0;i<P.count;i++){
    const x=P.getX(i),y=P.getY(i),z=P.getZ(i),k=depth(x,y),kx=(depth(x+e,y)-depth(x-e,y))/(2*e),ky=(depth(x,y+e)-depth(x,y-e))/(2*e)
    P.setZ(i,z*k);const nz=N.getZ(i)/k;v.set(N.getX(i)-nz*z*kx,N.getY(i)-nz*z*ky,nz).normalize();N.setXYZ(i,v.x,v.y,v.z)
  }
  P.needsUpdate=N.needsUpdate=true;geo.computeBoundingBox();geo.computeBoundingSphere()
}
