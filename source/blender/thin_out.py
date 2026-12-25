"""blender -b -P dollhouse/blender/thin_out.py   Fewer triangles where nobody can see them. Keeps the full piece as .full.npz"""
import bpy,numpy as np;from pathlib import Path
L=Path(__file__).resolve().parents[2]/'.work/doll/lib'
for n,r in (('folded',.10),('duck',.22),('bluephone',.3)):
    f=L/(n+'.npz');g=L/(n+'.full')
    if not g.exists():g.write_bytes(f.read_bytes())
    z=np.load(g);D={'size':z['size']};t=0
    for k in sorted({q[:-2] for q in z.files if q!='size'}):
        P,N,U,C,F=(z[k+'/'+q] for q in 'PNUCF');_,i,j=np.unique(np.round(np.c_[P*1e5,C*200]),axis=0,return_index=True,return_inverse=True);j=j.ravel();G=j[F];G=G[(G[:,0]!=G[:,1])&(G[:,1]!=G[:,2])&(G[:,0]!=G[:,2])]
        m=bpy.data.meshes.new('m');m.from_pydata(P[i].tolist(),[],G.tolist());a=m.color_attributes.new('c','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[C[i],np.ones(len(i))].astype(np.float32).ravel());m.polygons.foreach_set('use_smooth',[True]*len(m.polygons));o=bpy.data.objects.new('o',m);bpy.context.scene.collection.objects.link(o)
        d=o.modifiers.new('d','DECIMATE');d.ratio=r;d.use_collapse_triangulate=True;e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();e.calc_loop_triangles();v=np.zeros(len(e.vertices)*3);e.vertices.foreach_get('co',v);nn=np.zeros(len(e.vertices)*3);e.vertices.foreach_get('normal',nn);c=np.ones(len(e.vertices)*4);e.color_attributes['c'].data.foreach_get('color',c);f3=np.zeros(len(e.loop_triangles)*3,int);e.loop_triangles.foreach_get('vertices',f3)
        for q,x in zip('PNUCF',(v.reshape(-1,3),nn.reshape(-1,3),v.reshape(-1,3)[:,:2],c.reshape(-1,4)[:,:3],f3.reshape(-1,3))):D[k+'/'+q]=x.astype(np.int32 if q=='F' else np.float32)
        t+=len(f3)//3
    np.savez_compressed(f,**D);print('##',n,t)
