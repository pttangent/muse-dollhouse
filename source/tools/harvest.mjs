// Lifts the furniture out of the train: builds a carriage in a real browser and
// writes every mesh as raw arrays, with its material and its painted textures.
//   node dollhouse/tools/harvest.mjs 5        (needs `npm run dev` of the train; URL=...)
import {chromium} from 'playwright'
import fs from 'node:fs'
const {URL:host='http://localhost:5183',OUT='.work/doll/harvest'}=process.env
const id=+process.argv[2]
const browser=await chromium.launch({channel:'chrome',args:['--use-angle=metal','--ignore-gpu-blocklist']})
const page=await browser.newPage()
page.on('pageerror',e=>console.log('ERR',e.message.slice(0,300)));page.on('console',x=>x.type()==='error'&&console.log(x.text().slice(0,300)))
const dir=`${OUT}/${id}`;fs.mkdirSync(dir,{recursive:true})
await page.exposeFunction('put',(name,b64)=>fs.writeFileSync(`${dir}/${name}`,Buffer.from(b64,'base64')))
// same origin, but none of the train's own start-up
await page.route('**/harvest-blank',r=>r.fulfill({contentType:'text/html',body:'<!doctype html><body></body>'}))
await page.goto(host+'/harvest-blank')
const list=await page.evaluate(`(async()=>{
  const T=await import('/node_modules/.vite/deps/three.js').catch(()=>import('/node_modules/three/build/three.module.js'))
  const {buildWorld}=await import('/src/world.js');const {scene}=await buildWorld(${id},{value:1},false,${id===7}?new T.WebGLRenderer():null,0);scene.updateMatrixWorld(true)
  const b64=async a=>{const r=new FileReader();return new Promise(f=>{r.onload=()=>f(r.result.split(',')[1]||'');r.readAsDataURL(new Blob([a]))})}
  const chunks=[];let off=0;const out=[],maps=new Map()
  const add=a=>{const o=off;chunks.push(a);off+=a.byteLength;return [o,a.length]}
  const image=async t=>{if(!t?.image)return null;if(maps.has(t.uuid))return maps.get(t.uuid);const i=t.image,n='map'+maps.size+'.png';maps.set(t.uuid,n)
    const c=document.createElement('canvas');c.width=i.width;c.height=i.height
    try{c.getContext('2d').drawImage(i,0,0);await put(n,c.toDataURL('image/png').split(',')[1])}catch(e){maps.set(t.uuid,null);return null}return n}
  const flat=(a,n)=>{const f=new Float32Array(a.count*n);for(let i=0;i<a.count;i++)for(let k=0;k<n;k++)f[i*n+k]=a.getComponent(i,k);return f}
  const nodes=[];scene.traverse(o=>{if(o.isMesh&&o.geometry?.attributes.position)nodes.push(o)})
  for(const o of nodes){
    const g=o.geometry,a=g.attributes,ms=[].concat(o.material),path=[];for(let q=o;q&&q!==scene;q=q.parent)path.unshift(q.name||q.type)
    const mats=[];for(const m of ms)mats.push({name:m.name,type:m.type,color:m.color?.toArray(),emissive:m.emissive?.toArray(),ei:m.emissiveIntensity,rough:m.roughness,metal:m.metalness,trans:m.transmission,opacity:m.opacity,transparent:m.transparent,vc:m.vertexColors,side:m.side,coat:m.clearcoat,sheen:m.sheen,map:await image(m.map),nmap:await image(m.normalMap),emap:await image(m.emissiveMap),rep:m.map?[...m.map.repeat.toArray(),...m.map.offset.toArray(),m.map.flipY?1:0]:null})
    const inst=o.isInstancedMesh?o.count:1,M=[];for(let i=0;i<inst;i++){const q=new T.Matrix4();if(o.isInstancedMesh){o.getMatrixAt(i,q);q.premultiply(o.matrixWorld)}else q.copy(o.matrixWorld);M.push(...q.elements)}
    out.push({name:o.name,path:path.join('/'),vis:o.visible,mats,groups:g.groups,n:a.position.count,p:add(flat(a.position,3)),nn:a.normal?add(flat(a.normal,3)):null,uv:a.uv?add(flat(a.uv,2)):null,c:a.color?add(flat(a.color,3)):null,i:g.index?add(new Uint32Array(g.index.array)):null,m:add(new Float32Array(M)),inst})
  }
  const all=new Uint8Array(off);let k=0;for(const c of chunks){all.set(new Uint8Array(c.buffer,c.byteOffset,c.byteLength),k);k+=c.byteLength}
  for(let i=0,j=0;i<off;i+=3<<23,j++)await put('part'+j,await b64(all.subarray(i,Math.min(off,i+(3<<23)))))
  return out})()`)
const n=fs.readdirSync(dir).filter(f=>/^part\d+$/.test(f)).sort((a,b)=>a.slice(4)-b.slice(4))
fs.writeFileSync(dir+'/data.bin',Buffer.concat(n.map(f=>fs.readFileSync(dir+'/'+f))));n.forEach(f=>fs.unlinkSync(dir+'/'+f))
fs.writeFileSync(dir+'/list.json',JSON.stringify(list))
let t=0;for(const o of list){const k=(o.i?o.i[1]:o.n)/3*o.inst;t+=k;console.log(o.path.slice(-70),'|',o.mats.map(m=>m.name||m.type).join(','),'|',k|0,o.inst>1?'x'+o.inst:'',o.mats[0].map?'map':'')}
console.log(list.length,'meshes',t|0,'triangles')
await browser.close()
