// Flowers of carriage 01, one plant per file: raw arrays for house.py. Atlas = the train's own skins.
import fs from 'node:fs'
import * as P from '../../src/floraPlants.js'
const OUT='.work/doll/flora';fs.mkdirSync(OUT,{recursive:true})
const list=[];const T={daisy:3,cosmos:3,poppy:2,cornflower:2,buttercup:2,lace:2,delphinium:3,clover:3,rosette:2}
const save=(n,p,l)=>{const g=p.cut(l),a=g.attributes,q=[a.position.array,Float32Array.from(a.normal.array,v=>v/127),a.uv.array,Float32Array.from(a.aPart.array),Float32Array.from(a.aTint.array),Float32Array.from(g.index.array)]
  fs.writeFileSync(`${OUT}/${n}.bin`,Buffer.concat(q.map(x=>Buffer.from(x.buffer,x.byteOffset,x.byteLength))));list.push([n,a.position.count,g.index.count]);console.log(n,a.position.count,g.index.count/3)}
for(const [k,n] of Object.entries(T))for(let i=0;i<n;i++)save(k+i,P[k](11+i*7,.35+.2*i),1)
for(let i=0;i<4;i++)save('grass'+i,P.grass(5+i,i%2),1)
for(let i=0;i<5;i++)save('shoot'+i,P.shoot(3+i*5,i%5?2:0),1)
fs.writeFileSync(OUT+'/list.json',JSON.stringify(list))
