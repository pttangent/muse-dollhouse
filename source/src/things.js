// what can be touched
import * as T from 'three'
import {BASE,shared} from './matter.js'
import * as S from './sound.js'
export const NAMES={read:'讀書燈',desk:'書桌燈',side:'矮櫃燈',dining:'餐桌吊燈',kitchen:'廚房燈',bath:'浴室燈',game:'遊戲房燈',bed:'床頭燈',string:'陽台串燈',tv:'電視',computers:'書桌電腦',games:'街機與螢幕',fan:'電風扇',radio:'收音機',plane:'雙翼機',planets:'行星吊飾'}
export async function things(scene,house,W,D,H,changed){
  const J=await (await fetch(BASE+'things.json')).json(),L=J.lamps,on=Object.fromEntries([...L.map(n=>[n,true]),...['fan','radio','plane','planets'].map(n=>[n,false])]),lit=L.map(()=>1),v3=a=>new T.Vector3(...a)
  // moving parts leave the house and hang from their own point
  const pivot=(k,p,parent=scene,at=[0,0,0])=>{const g=new T.Group();g.position.copy(v3(p)).sub(v3(at));parent.add(g);const ms=[];house.traverse(m=>m.isMesh&&m.name.includes('#'+k)&&ms.push(m));ms.forEach(m=>{g.add(m);m.matrixAutoUpdate=true;m.position.copy(v3(p)).negate();m.frustumCulled=false});return g}
  const fan=pivot('fan',J.fan.p),plane=pivot('plane',J.hook.plane),prop=pivot('prop',J.prop.p,plane,J.hook.plane),planets=pivot('planets',J.hook.planets),ball=pivot('ball',J.ball)
  const fn=v3(J.fan.n).normalize(),pn=v3(J.prop.n).normalize();let fv=0,fa=0,pv=0,pa=0,sw=0,st=0,rv=0
  // boxes to hit: things, then the walls that hide them
  const B=[],box=(k,a,b,g=.02)=>B.push([k,new T.Box3(v3(a).addScalar(-g),v3(b).addScalar(g))]),q=J.box
  for(const [n,l] of Object.entries(J.glow))for(const b of l)box(n,b.slice(0,3),b.slice(3),n==='string'?.05:.05)
  box('desk',...q.worklamp);box('desk',...q.banker);box('side',[3.66,.66,4.50],[3.92,1.02,4.75]);box('dining',[7.09,1.58,4.94],[7.61,1.92,5.46]);box('tv',...q.tv);box('computers',...q.pc);box('computers',...q.bluepc);box('games',...q.redtv);box('games',[9.98,.9,1.50],[10.6,1.7,2.06]);box('fan',[q.fan[0][0],.80,q.fan[0][2]],q.fan[1]);box('fan',[4.5,0,4.58],[4.74,.8,4.86]);box('radio',...q.boombox);box('plane',...q.biplane);box('planets',...q.planets)
  const wall=(a,b)=>box('',a,b,0);wall([-.22,-.1,-.22],[W+.22,H,0]);wall([W,-.1,0],[W+.22,H,3.1]);wall([-.22,0,0],[0,.6,D]);wall([4.365,2.5,0],[W,2.72,3.1]);wall([6.25,0,0],[6.3,2.5,2]);wall([8.0,0,0],[8.05,.92,3.05]);wall([8.95,0,3.03],[W,.92,3.09]);wall([4.42,0,0],[4.48,2.5,2.0]);wall([-1,-.3,-1],[14,0,8]);wall([2.35,0,3.55],[4.1,.62,4.45])
  const hit=new T.Vector3();let two=null
  function pick(ray){let best=1e9,k='';for(const [n,b] of B)if(ray.intersectBox(b,hit)){const d=b.containsPoint(ray.origin)?(n?1e8:1e9):hit.distanceTo(ray.origin);if(d<best){best=d;k=n}}
    if(two)two.who.forEach((w,i)=>{const p=w.o.position,h=w.i?.42:.78,c=new T.Vector3(),b=w.bones.head;b.getWorldPosition(c);for(const [m,r] of w.i?[[c,.17],[c.clone().lerp(new T.Vector3(p.x,p.y+.2,p.z),.55),.19]]:[[c.clone().add(new T.Vector3(0,.18,0)),.30],[new T.Vector3(c.x,c.y-.30,c.z),.22]])if(ray.intersectSphere(new T.Sphere(m,r),hit)){const d=hit.distanceTo(ray.origin)-.02;if(d<best){best=d;k=i?'duo':'famu'}}})
    const bb=new T.Sphere(ball.position,.07);if(ray.intersectSphere(bb,hit)&&hit.distanceTo(ray.origin)<best)k='ball'
    return k}
  function set(n,v=!on[n],quiet){if(!(n in on))return;on[n]=v;if(!quiet)S.click(v);if(n==='fan')S.fan(v);if(n==='radio')S.radio(v);if(n==='plane'&&v)sw=1;api.onset?.(n,v)}
  const all=v=>{S.click(v);for(const n of L.slice(0,9))set(n,v,true)}
  const bulbs=[];house.traverse(m=>{});let was=''
  function tick(dt){
    let moving=false;L.forEach((n,i)=>{const t=on[n]?1:0;if(lit[i]!==t){lit[i]=Math.abs(t-lit[i])<.01?t:lit[i]+(t-lit[i])*(1-Math.exp(-dt*(t?16:22)));moving=true}});if(moving){for(let k=0;k<4;k++)shared.uOn.value[k].set(lit[k*3],lit[k*3+1],lit[k*3+2]);changed(lit)}
    fv+=((on.fan?19:0)-fv)*(1-Math.exp(-dt*(on.fan?1.3:.55)));if(fv<.02&&!on.fan)fv=0;fa+=fv*dt;fan.quaternion.setFromAxisAngle(fn,fa)
    pv+=((on.plane?26:0)-pv)*(1-Math.exp(-dt*(on.plane?1.6:.7)));pa+=pv*dt;prop.quaternion.setFromAxisAngle(pn,pa);st+=dt;sw+=((on.plane?1:0)-sw)*(1-Math.exp(-dt*.35));plane.rotation.set(Math.sin(st*1.35)*.055*sw,Math.sin(st*.42)*.42*sw,Math.sin(st*1.1+1)*.04*sw)
    rv+=((on.planets?.35:0)-rv)*(1-Math.exp(-dt*.8));planets.rotation.y+=rv*dt
    return fv>.1||sw>.02||rv>.01
  }
  const api={on,L,set,all,pick,tick,ball,ballHome:v3(J.ball),with:t=>two=t,lit};return api
}
