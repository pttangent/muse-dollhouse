"""Contact sheet of the library: blender -b -P catalogue.py -- a,b,c out.png"""
import bpy,sys,numpy as np,math
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2];L=ROOT/'.work/doll/lib';A=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;M={}
def mat(k):
    if k in M:return M[k]
    n,_,im=k.partition('|');m=bpy.data.materials.new(k);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];c=t.nodes.new('ShaderNodeVertexColor');c.layer_name='tint';s=c.outputs[0]
    f=ROOT/'.work/doll/maps'/im if im else ROOT/f'.work/doll/maps/y2k_{n}_{n}_color.png'
    if f.is_file():i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(str(f));s=i.outputs[0]
    t.links.new(s,b.inputs['Base Color']);b.inputs['Roughness'].default_value={'polish':.2,'chrome':.1,'steel':.3,'brass':.3,'nickel':.2,'ceramic':.1,'glass':.03}.get(n,.55);b.inputs['Metallic'].default_value=float(n in('chrome','steel','brass','nickel','alu','foil'))
    if n=='shade':b.inputs['Emission Color'].default_value=(1,.8,.5,1);b.inputs['Emission Strength'].default_value=.6
    M[k]=m;return m
names=A[0].split(',');C=int(math.ceil(math.sqrt(len(names)*1.5)));
for j,n in enumerate(names):
    d=np.load(L/(n+'.npz'));k=.8/max(d['size']);x,z=j%C,j//C
    for key in sorted({q[:-2] for q in d.files if q!='size'}):
        P=d[key+'/P'].astype(float)*k;F=d[key+'/F'];m=bpy.data.meshes.new(n);m.vertices.add(len(P));m.vertices.foreach_set('co',np.stack([P[:,0]+x*1.12,-P[:,2],P[:,1]-z*1.15],1).ravel());m.loops.add(F.size);m.loops.foreach_set('vertex_index',F.ravel());m.polygons.add(len(F));m.polygons.foreach_set('loop_start',np.arange(len(F))*3);m.update()
        u=m.uv_layers.new(name='u');u.data.foreach_set('uv',d[key+'/U'][F.ravel()].ravel());c=m.color_attributes.new('tint','FLOAT_COLOR','POINT');c.data.foreach_set('color',np.concatenate([d[key+'/C'],np.ones((len(P),1))],1).astype(np.float32).ravel());m.normals_split_custom_set_from_vertices(np.stack([d[key+'/N'][:,0],-d[key+'/N'][:,2],d[key+'/N'][:,1]],1).tolist())
        m.materials.append(mat(key));o=bpy.data.objects.new(n,m);S.collection.objects.link(o)
    t=bpy.data.curves.new(n,'FONT');t.body=n;t.size=.09;o=bpy.data.objects.new(n,t);S.collection.objects.link(o);o.location=(x*1.12-.4,-.5,-z*1.15-.12);o.rotation_euler=(math.pi/2,0,0)
R=(len(names)+C-1)//C
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.9,.95,1,1)
l=bpy.data.lights.new('s','SUN');l.energy=2.5;o=bpy.data.objects.new('s',l);S.collection.objects.link(o);o.rotation_euler=(.8,.3,.4)
c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=max(C*1.12,R*1.15*1.5);o=bpy.data.objects.new('c',c);S.collection.objects.link(o);S.camera=o;ce=Vector(((C-1)*.56,0,-(R-1)*.575+.38));o.location=ce+Vector((1.5,-10,4));o.rotation_euler=(ce-o.location).to_track_quat('-Z','Y').to_euler()
S.render.engine='CYCLES';S.cycles.samples=20;S.cycles.use_denoising=True;p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.get_devices()
for d in p.devices:d.use=True
S.cycles.device='GPU';S.render.resolution_x=1500;S.render.resolution_y=1000;S.view_settings.view_transform='Standard';S.render.filepath=A[1];bpy.ops.render.render(write_still=True)
