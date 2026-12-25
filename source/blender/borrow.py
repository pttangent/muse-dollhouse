"""blender -b -P dollhouse/blender/borrow.py   Pieces of carriages 06 and 07, into the same library as cut.py."""
import bpy,sys,numpy as np
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'.work/doll/lib';OUT.mkdir(parents=True,exist_ok=True)
def dump(name,objs,box=None,only=None):
    parts={}
    for o in objs:
        m=o.data;m.calc_loop_triangles();nl=len(m.loops);L=np.zeros(nl,int);m.loops.foreach_get('vertex_index',L);v=np.zeros(len(m.vertices)*3);m.vertices.foreach_get('co',v);M=np.array(o.matrix_world);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
        nn=np.zeros(nl*3);m.corner_normals.foreach_get('vector',nn);nn=nn.reshape(-1,3)@np.linalg.inv(M[:3,:3]);u=np.zeros(nl*2)
        if m.uv_layers:m.uv_layers[0].data.foreach_get('uv',u)
        c=np.ones((nl,4));a=m.color_attributes
        if len(a):
            q=np.zeros(len(a[0].data)*4);a[0].data.foreach_get('color',q);q=q.reshape(-1,4);c=q[L] if a[0].domain=='POINT' else q
        t=np.zeros(len(m.loop_triangles)*3,int);m.loop_triangles.foreach_get('loops',t);t=t.reshape(-1,3);mi=np.zeros(len(m.loop_triangles),int);m.loop_triangles.foreach_get('material_index',mi)
        g=lambda q:np.stack([q[:,0],q[:,2],-q[:,1]],1);P=g(v[L]);N=g(nn);cen=P[t].mean(1)
        ok=np.ones(len(t),bool) if box is None else ((cen>=np.array(box)[0::2])&(cen<=np.array(box)[1::2])).all(1)
        for k in np.unique(mi):
            f=t[ok&(mi==k)]
            if not len(f):continue
            n=m.materials[k].name.split('.')[0] if m.materials else 'abs'
            if only and not only(n):continue
            key=np.concatenate([np.round(P*2e5),np.round(N*40),np.round(u.reshape(-1,2)*8192)],1)
            w,inv=np.unique(f,return_inverse=True);_,i,j=np.unique(key[w],axis=0,return_index=True,return_inverse=True);w2=w[i];parts.setdefault(n,[]).append((P[w2],N[w2],u.reshape(-1,2)[w2],c[w2,:3],j.ravel()[inv.ravel()].reshape(-1,3)))
    if not parts:print('NOTHING',name);return
    A=np.concatenate([p[0] for v in parts.values() for p in v]);lo,hi=A.min(0),A.max(0);o0=[(lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2];D={};t=0
    for k,v in parts.items():
        n=0;q=[[],[],[],[],[]]
        for P,N,U,C,F in v:
            for a,b in zip(q,(P-o0,N,U,C,F+n)):a.append(b)
            n+=len(P)
        q=[np.concatenate(a) for a in q];t+=len(q[4])
        for a,b,ty in zip('PNUCF',q,(np.float32,)*4+(np.int32,)):D[k+'/'+a]=b.astype(ty)
    np.savez_compressed(OUT/(name+'.npz'),size=hi-lo,**D);print(f'## {name:14s}',np.round(hi-lo,3),t,list(parts))
def fresh(f):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(f));bpy.context.view_layer.update();return [o for o in bpy.data.objects if o.type=='MESH']
def under(o,n):
    while o:
        if o.name==n or o.name.startswith(n+'.'):return True
        o=o.parent
    return False
O=fresh(ROOT/'public/webcore/things.glb');print('## nodes',sorted({o.name for o in O}))
print('## tops',sorted({(o.name,tuple(round(v,2) for v in o.matrix_world.translation)) for o in bpy.data.objects if not o.parent}))
N=lambda n:[o for o in O if under(o,n)]
for n in ('rabbit','suitcase','uniform','stand','friend','violet1','ivy1','glass','bin','smile','done','box0','box1','box2','box3','box4','box5','box6','cd1','cone'):dump(n,N(n))
st=[o for o in O if o.name.startswith('static')]
print('## balcony',[(o.name,[round(v,2) for v in o.dimensions]) for o in N('balcony')])
dump('planter',N('balcony'),(-4.9,-3.3,.02,1.6,-9.4,-8.3));dump('planter2',N('balcony'),(-4.7,-3.3,.02,1.6,-12.0,-11.0));dump('cat_mat',N('balcony'),(-4.4,-3.6,.02,1.6,-10.95,-10.4))
dump('dresser7',st,(2.0,2.62,-.01,.839,5.88,7.56));dump('dresser_top',st,(2.0,2.68,.839,2.0,5.88,7.75));dump('dining7',st,(-2.6,-1.2,-.01,1.6,-7.4,-5.7))
for n in ('dog','phone','violet','ivy-hang','ivy-wall','shirt','jeans'):
    O=fresh(ROOT/f'public/webcore/y2k/{n}.glb');dump('y2k_'+n,O)
    for i in bpy.data.images:
        if i.size[0]:print('## img',n,i.name,tuple(i.size));i.filepath_raw=str(ROOT/f'.work/doll/maps/y2k_{n}_{i.name.replace("/","_")}.png');i.file_format='PNG';i.save()
