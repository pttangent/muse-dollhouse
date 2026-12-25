// for checking only: how far do they go into the furniture, place by place?  await (await import('/dollhouse/src/touch.js')).touch(doll)
import * as T from 'three'
export function touch(doll,names=Object.keys(doll.PLACES),deep=.006){
  const house=[];doll.scene.traverse(m=>{if(m.isMesh&&!m.isSkinnedMesh&&m.geometry.attributes.uv&&m.geometry.index&&m.geometry.attributes.position.count>7&&!/pane|glass|sheer|leaf|flora|lawn|gel|water|rug|carpet|kilim/.test(m.name)&&/~|_/.test(m.name+'_')&&(m.geometry.attributes._day||m.name.endsWith('~')))house.push(m)})
  const out={},v=new T.Vector3(),box=new T.Box3(),a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3(),tri=new T.Triangle(),q=new T.Vector3(),n=new T.Vector3()
  for(const name of names){
    doll.go(name,true);const res=[]
    for(const w of doll.two.who){
      const V=[];w.s.traverse(m=>{if(!m.isSkinnedMesh||m.material.isMeshBasicMaterial)return;const N=m.geometry.attributes.position.count,k=Math.max(1,N/2500|0);for(let i=0;i<N;i+=k){m.getVertexPosition(i,v);v.applyMatrix4(m.matrixWorld);V.push([v.clone(),m.name.replace(/_mesh.*/,'')])}})
      box.setFromPoints(V.map(x=>x[0])).expandByScalar(.09)
      for(const m of house){
        // inside = an odd number of walls above it, and an odd number to its side; how deep = the nearest wall
        const P=m.geometry.attributes.position,I=m.geometry.index,Ly=[],Lx=[],L=[];for(let i=0;i<I.count;i+=3){a.fromBufferAttribute(P,I.getX(i));b.fromBufferAttribute(P,I.getX(i+1));c.fromBufferAttribute(P,I.getX(i+2))
          const x0=Math.min(a.x,b.x,c.x)<box.max.x,x1=Math.max(a.x,b.x,c.x)>box.min.x,y0=Math.min(a.y,b.y,c.y)<box.max.y,y1=Math.max(a.y,b.y,c.y)>box.min.y,z0=Math.min(a.z,b.z,c.z)<box.max.z,z1=Math.max(a.z,b.z,c.z)>box.min.z
          if(!z0||!z1)continue;const up=x0&&x1&&y1,side=y0&&y1&&x1;if(!up&&!side)continue;const t=[a.clone(),b.clone(),c.clone()];if(up)Ly.push(t);if(side)Lx.push(t);if(up&&y0)L.push(t)}
        if(!L.length)continue;let hit=0,worst=0,at=null,who=''
        const cross=(L,p,u,w,h)=>{let n=0;for(const [A,B,C] of L){const d=(B[w]-C[w])*(A[u]-C[u])+(C[u]-B[u])*(A[w]-C[w]);if(!d)continue;const l=((B[w]-C[w])*(p[u]-C[u])+(C[u]-B[u])*(p[w]-C[w]))/d,k=((C[w]-A[w])*(p[u]-C[u])+(A[u]-C[u])*(p[w]-C[w]))/d;if(l<0||k<0||l+k>1)continue;if(l*A[h]+k*B[h]+(1-l-k)*C[h]>p[h])n++}return n&1}
        for(const [p,part] of V){const o={x:p.x+1.3e-5,y:p.y+.7e-5,z:p.z+1.9e-5};if(!cross(Ly,o,'x','z','y')||!cross(Lx,o,'z','y','x'))continue
          let best=9;for(const t of L){tri.set(...t);tri.closestPointToPoint(p,q);best=Math.min(best,q.distanceTo(p))}
          if(best>deep&&best<9){hit++;if(best>worst){worst=best;at=p.toArray().map(x=>+x.toFixed(2));who=part}}}
        if(hit>2)res.push(`${w.i?'dog':'her'} ${who} in ${m.name}: ${Math.round(worst*1000)}mm x${hit} @${at}`)
      }
    }
    out[name]=res
  }
  return out
}
