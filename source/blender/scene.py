"""blender -b -P dollhouse/blender/scene.py -- view a,b spp width outdir [day|dusk|night]
                                        ... -- bake size spp vspp outdir
Puts house.py into Blender, with the finishes of src/finish.json, and path-traces it."""
import bpy,sys,json,math,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import numpy as np,house as Q
from parts import K,DATA,lin
from trauma_kit import *
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:];MODE=A[0];T0=time.time();say=lambda *a:print('##',round(time.time()-T0,1),*a,flush=True)
TEX=next(p for p in (HERE/'data/tex',HERE.parent/'public/tex') if p.exists());FN=json.load(open(next(p for p in (HERE/'data/finish.json',HERE.parent/'src/finish.json') if p.exists())));FM,TI=FN['mats'],FN['tiles']
SKY=np.array([1.30,1.46,1.72])*.95;SUN=np.array([13.5,9.0,5.3]);SUND=(-1,.60,.42);GHOST=(np.array([1.0,.96,.90])*1.55,np.array([1.0,.97,.92])*.70)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;B2=lambda P:np.stack([P[:,0],-P[:,2],P[:,1]],1)
size=int(A[1]) if MODE=='bake' else 4096;dens=Q.build(size);say('built, texel/m',round(dens))
base=lambda n:n.split('@')[0].split('#')[0]
fin=lambda n:_fin(base(n))
_fin=lambda n:FM[n.split(':')[2] if n.startswith('img:') and n.split(':')[2] in FM else 'screen' if n.startswith('screen') else 'leaf' if 'ivy' in n else n] if not (n.startswith('img:') and n.split(':')[2] not in FM and 'ivy' not in n) else FM['abs']
def pic(p,srgb=True):
    i=bpy.data.images.load(str(p),check_existing=True)
    if not srgb:i.colorspace_settings.name='Non-Color'
    return i
EM=[]   # (socket, strength, group)
img=None
def material(n,atlas=False,diffuse=False):
    key=n+('~' if atlas else '')
    if key in bpy.data.materials:return bpy.data.materials[key]
    full=n;n=base(n);f=fin(n);m=bpy.data.materials.new(key);m.use_nodes=True;t=m.node_tree;N=t.nodes;L=t.links;b=N['Principled BSDF'];out=N['Material Output'];uv=N.new('ShaderNodeUVMap');uv.uv_map='metric';vc=N.new('ShaderNodeVertexColor');vc.layer_name='tint';col=vc.outputs[0]
    def tex(i,scale):
        x=N.new('ShaderNodeTexImage');x.image=i;s=N.new('ShaderNodeVectorMath');s.operation='SCALE';s.inputs[3].default_value=scale;L.new(uv.outputs[0],s.inputs[0]);L.new(s.outputs[0],x.inputs[0]);return x
    def mul(a,c):
        x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;L.new(a,x.inputs[6])
        if isinstance(c,(tuple,list)):x.inputs[7].default_value=(*c,1)
        else:L.new(c,x.inputs[7])
        return x.outputs[2]
    if n.startswith('img:'):col=mul(tex(pic(DATA/'maps'/n.split(':')[1]),1).outputs[0],col)
    elif f.get('kind')=='screen':col=tex(pic(TEX/f'screen-{n.split(":")[1]}.png'),1).outputs[0]
    elif f.get('kind')=='flora':col=mul(tex(pic(DATA/'flora/skin.png'),1).outputs[0],col)
    elif f['t']:
        g=TI[f['t']];x=tex(pic(TEX/f"{f['t']}.jpg"),f['rep']);col=mul(mul(x.outputs[0],[g[0]]*3),col)
        if not diffuse:
            y=tex(pic(TEX/f"{f['t']}_nr.jpg",False),f['rep']);sp=N.new('ShaderNodeSeparateColor');L.new(y.outputs[0],sp.inputs[0]);cb=N.new('ShaderNodeCombineColor');L.new(sp.outputs[0],cb.inputs[0]);L.new(sp.outputs[1],cb.inputs[1]);cb.inputs[2].default_value=1;nm=N.new('ShaderNodeNormalMap');nm.uv_map='metric';nm.inputs[0].default_value=f['b'];L.new(cb.outputs[0],nm.inputs[1]);L.new(nm.outputs[0],b.inputs['Normal'])
            r=N.new('ShaderNodeMath');r.operation='MULTIPLY';r.inputs[1].default_value=2*f['r'];r.use_clamp=True;L.new(sp.outputs[2],r.inputs[0]);L.new(r.outputs[0],b.inputs['Roughness'])
    if f['t'] is None or diffuse:b.inputs['Roughness'].default_value=f['r']
    e=f.get('em')
    if e:
        q=max(e);b.inputs['Emission Strength'].default_value=q;EM.append((b.inputs['Emission Strength'],q,int(full.split('@')[1].split('#')[0]) if '@' in full else -1));b.inputs['Emission Color'].default_value=(*[v/q for v in e],1)
        if f.get('kind')=='screen':L.new(col,b.inputs['Emission Color'])
        if f['t'] is None:b.inputs['Base Color'].default_value=(.8,.76,.68,1) if f.get('kind')!='screen' else (.01,.01,.01,1)
    if not e or f['t']:L.new(col,b.inputs['Base Color'])
    if f['r']<.2 or 1:b.inputs['Metallic'].default_value=0 if diffuse else f['m']
    if not diffuse:
        if f.get('cc'):b.inputs['Coat Weight'].default_value=f['cc'];b.inputs['Coat Roughness'].default_value=.06
        if f.get('fuzz'):b.inputs['Sheen Weight'].default_value=f['fuzz'];b.inputs['Sheen Roughness'].default_value=.4
        if f.get('thr'):b.inputs['Subsurface Weight'].default_value=0;tr=N.new('ShaderNodeBsdfTranslucent');L.new(col,tr.inputs[0]);x=N.new('ShaderNodeMixShader');x.inputs[0].default_value=f['thr'];L.new(b.outputs[0],x.inputs[1]);L.new(tr.outputs[0],x.inputs[2]);L.new(x.outputs[0],out.inputs[0])
    k=f.get('kind')
    if k in('glass','gel') and not diffuse:
        tr=N.new('ShaderNodeBsdfTransparent');fr=N.new('ShaderNodeFresnel');fr.inputs[0].default_value=1.45;x=N.new('ShaderNodeMixShader');gl=N.new('ShaderNodeBsdfGlossy');gl.inputs[1].default_value=f['r']
        if k=='gel':L.new(col,tr.inputs[0]);b.inputs['Roughness'].default_value=.1;y=N.new('ShaderNodeMixShader');y.inputs[0].default_value=f['a'];L.new(tr.outputs[0],y.inputs[1]);L.new(b.outputs[0],y.inputs[2]);src=y.outputs[0]
        elif n in('water','bathwater'):tr.inputs[0].default_value=(.80,.92,.93,1);src=tr.outputs[0]
        else:tr.inputs[0].default_value=(.96,.98,.97,1);src=tr.outputs[0]
        L.new(fr.outputs[0],x.inputs[0]);L.new(src,x.inputs[1]);L.new(gl.outputs[0],x.inputs[2]);L.new(x.outputs[0],out.inputs[0])
    if n=='sheer' and not diffuse:
        tr=N.new('ShaderNodeBsdfTransparent');x=N.new('ShaderNodeMixShader');x.inputs[0].default_value=f['a'];p=out.inputs[0].links[0].from_socket;L.new(tr.outputs[0],x.inputs[1]);L.new(p,x.inputs[2]);L.new(x.outputs[0],out.inputs[0])
    if atlas:q=N.new('ShaderNodeTexImage');q.image=img;w=N.new('ShaderNodeUVMap');w.uv_map='light';L.new(w.outputs[0],q.inputs[0]);N.active=q;q.select=True
    return m
def mesh(name,keys,atlas=False,diffuse=False):
    P,N,U_,L,C,F,M,mats=[],[],[],[],[],[],[],[];n=0
    for j,k in enumerate(keys):
        b=K.parts[k];p=np.concatenate(b['P']);f=np.concatenate(b['F']);P.append(p);N.append(np.concatenate(b['N']));U_.append(np.concatenate(b['U']));L.append(np.concatenate(b['L']));C.append(np.concatenate(b['C']));F.append(f+n);M.append(np.full(len(f),j));n+=len(p);mats.append(material(k[1],atlas,diffuse))
    P,N,U_,L,C,F,M=map(np.concatenate,(P,N,U_,L,C,F,M));a=np.linalg.norm(np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]),axis=1);ok=a>1e-13;F=F[ok];M=M[ok]
    m=bpy.data.meshes.new(name);m.vertices.add(len(P));m.vertices.foreach_set('co',B2(P).ravel());m.loops.add(F.size);m.loops.foreach_set('vertex_index',F.ravel());m.polygons.add(len(F));m.polygons.foreach_set('loop_start',np.arange(len(F))*3);m.polygons.foreach_set('material_index',M);m.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    for x in mats:m.materials.append(x)
    m.update();i=F.ravel()
    for nm,D_ in (('metric',U_),('light',L)):m.uv_layers.new(name=nm).data.foreach_set('uv',D_[i].astype(np.float32).ravel())
    c=m.color_attributes.new('tint','FLOAT_COLOR','POINT');c.data.foreach_set('color',np.concatenate([C,np.ones((len(C),1))],1).astype(np.float32).ravel())
    N=np.nan_to_num(N);bad=np.linalg.norm(N,axis=1)<.5;N[bad]=[0,1,0];m.normals_split_custom_set_from_vertices(B2(N).tolist())
    o=bpy.data.objects.new(name,m);S.collection.objects.link(o);say(name,len(P),'verts',len(F),'tris','odd normals',int(bad.sum()));return o
CLEAR=lambda n:fin(n).get('kind') in('glass','gel') or n in('sheer','foilprint','ink')
def cycles(spp):
    S.render.engine='CYCLES';pr=bpy.context.preferences.addons['cycles'].preferences
    for d in ('OPTIX','METAL'):
        try:pr.compute_device_type=d;break
        except Exception:pass
    pr.get_devices()
    for d in pr.devices:d.use=d.type==pr.compute_device_type
    c=S.cycles;c.device='GPU';c.samples=spp;c.use_adaptive_sampling=False;c.max_bounces=10;c.diffuse_bounces=8;c.transparent_max_bounces=24;c.caustics_reflective=c.caustics_refractive=False;say(pr.compute_device_type,[d.name for d in pr.devices if d.use]);return c
# ---- light -------------------------------------------------------------------------------
w=bpy.data.worlds.new('sky');S.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];qs=max(SKY);bg.inputs[0].default_value=(*(SKY/qs),1);bg.inputs[1].default_value=qs
sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN'));S.collection.objects.link(sun);x,y,z=SUND;sun.rotation_euler=Vector((x,-z,y)).to_track_quat('Z','Y').to_euler();q2=max(SUN);sun.data.color=SUN/q2;sun.data.energy=q2;sun.data.angle=.010
# the wall and the roof that were taken away so that one can look in: still there for the light
GE=[]
def ghost(name,co,face_,e):
    m=bpy.data.meshes.new(name);m.from_pydata(co,[],[(0,1,2,3)]);m.update();o=bpy.data.objects.new(name,m);S.collection.objects.link(o);o.visible_camera=False;o.visible_glossy=False
    t=bpy.data.materials.new(name);t.use_nodes=True;N=t.node_tree.nodes;L=t.node_tree.links;N.clear();o_=N.new('ShaderNodeOutputMaterial');d=N.new('ShaderNodeBsdfDiffuse');d.inputs[0].default_value=(.72,.68,.60,1);em=N.new('ShaderNodeEmission');q=max(e);em.inputs[0].default_value=(*(e/q),1);em.inputs[1].default_value=q;g=N.new('ShaderNodeNewGeometry');ad=N.new('ShaderNodeAddShader');mx=N.new('ShaderNodeMixShader')
    L.new(d.outputs[0],ad.inputs[0]);L.new(em.outputs[0],ad.inputs[1]);L.new(g.outputs['Backfacing'],mx.inputs[0]);L.new(ad.outputs[0],mx.inputs[1]);L.new(d.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],o_.inputs[0]);m.materials.append(t);GE.append((em.inputs[1],q));return o
T,W,D,H=Q.T,Q.W,Q.D,Q.H
gf=ghost('front',[(-T,-D-.03,-.05),(W+.03,-D-.03,-.05),(W+.03,-D-.03,H+.05),(-T,-D-.03,H+.05)][::-1],None,GHOST[0]);gr=ghost('roof',[(-T,T,H+.05),(W+T,T,H+.05),(W+T,-D-.03,H+.05),(-T,-D-.03,H+.05)][::-1],None,GHOST[1])
def light(mode):
    d,l={'day':(1,.55),'dusk':(.16,1.),'night':(.018,1.)}[mode] if isinstance(mode,str) else mode
    bg.inputs[1].default_value=qs*d;sun.data.energy=q2*(d if d>.5 else 0);[setattr(s,'default_value',v*d) for s,v in GE];[setattr(s,'default_value',v*l) for s,v,_ in EM]
VIEWS={'o1':((16,6,-9),(8.5,2.6,.6),40),'o2':((-7,6,-9),(1.5,2.6,.6),40),'o3':((5.3,4,-15),(5.3,2.4,0),38),'o4':((-13,4,3.4),(0,2.4,3.4),38),'o5':((-6,3.4,13),(.5,2.2,5.5),40),'o6':((19,6.5,3.5),(10.5,2.2,3.0),36),'hero':((17.6,10.2,18.6),(4.7,1.75,2.9),42),'hero2':((9.9,7.5,19.4),(5.45,1.9,2.6),38),'read':((4.3,2.0,4.9),(.4,.85,2.4),30),'work':((4.0,1.9,6.6),(.4,.85,5.0),30),'tv':((3.3,1.75,5.7),(3.1,.95,.6),26),'stair':((5.3,2.6,6.4),(2.5,1.4,.6),30),'kitchen':((8.6,1.75,4.6),(6.9,1.0,.7),26),'game':((8.9,1.8,6.0),(9.3,.95,1.2),26),'game2':((8.2,1.75,2.9),(9.6,.80,1.1),18),'dine':((5.0,1.9,7.6),(8.0,.8,4.6),30),'bath':((5.55,1.75,3.9),(5.4,.8,.6),22),'entry':((6.2,1.6,4.7),(8.2,.8,2.2),26),'bed':((5.0,4.6,4.8),(8.1,3.2,1.1),27),'balc':((14.4,2.2,8.6),(11.6,.6,3.4),30),'desk':((1.9,1.55,5.9),(.35,.85,4.9),30),'top':((4.8,24,3.6),(4.8,0,3.4),50),'under':((5.6,1.3,6.4),(1.2,1.2,1.4),24)}
def flat_pack(L,q=16):return np.clip(L/q,0,1)**.25
if MODE=='bake':   # two lights, kept apart: the day (sky and what the sun throws back) and the lamps
    spp,vspp=int(A[2]),int(A[3]);O=Path(A[4]).resolve();O.mkdir(parents=True,exist_ok=True);img=bpy.data.images.new('light',size,size,float_buffer=True,alpha=False);img.colorspace_settings.name='Non-Color'
    ks=sorted(K.parts);oa=mesh('a',[k for k in ks if k[0]=='a'],True,True);ov=mesh('v',[k for k in ks if k[0]=='v' and not CLEAR(k[1])],False,True);ot=mesh('thin',[k for k in ks if k[0]=='v' and CLEAR(k[1])],False,True)
    for a in ('visible_diffuse','visible_glossy','visible_transmission','visible_shadow'):setattr(ot,a,False)
    c=cycles(spp);c.use_denoising=False;S.view_settings.view_transform='Standard';B=S.render.bake;B.margin=5
    for o in (ov,ot):o.data.color_attributes.new('_light','FLOAT_COLOR','POINT');o.data.color_attributes.active_color_name='_light'
    oa.data.uv_layers.active=oa.data.uv_layers['light'];oa.data.uv_layers['light'].active_render=True
    def go(o,target,passes):
        bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.bake(type='DIFFUSE',pass_filter=passes,target=target,use_clear=True,margin=5)
    def only(sky,sun_,lamp):
        bg.inputs[1].default_value=qs*sky;sun.hide_render=not sun_;sun.data.energy=q2
        for s,v in GE:s.default_value=v*sky
        for s,v,g in EM:s.default_value=v*(g==lamp)
    def shot(nm,ps,sa,sv):
        c.samples=sa;go(oa,'IMAGE_TEXTURES',ps);n=img.size[0];p=np.zeros(n*n*4,np.float32);img.pixels.foreach_get(p);r=[p.reshape(n,n,4)[...,:3]];c.samples=sv
        for o in (ov,ot):go(o,'VERTEX_COLORS',ps);a=o.data.color_attributes['_light'];p=np.zeros(len(a.data)*4,np.float32);a.data.foreach_get('color',p);r.append(p.reshape(-1,4)[:,:3])
        say(nm,[round(float(x.mean()),4) for x in r]);return r
    def keep(nm,r):
        for k,v in zip(('a',ov.name,ot.name),r):np.save(O/f'{nm}_{k}.npy',v.astype(np.float16))
    only(1,0,-2);r=shot('sky',{'DIRECT','INDIRECT'},spp,vspp);only(0,1,-2);keep('day',[a+b for a,b in zip(r,shot('sun, thrown back',{'INDIRECT'},spp,vspp))])
    # every switch on its own; lamps are soft, half the chart is plenty
    img.scale(size//2,size//2)
    for g in range(len(Q.LAMPS)):only(0,0,g);keep(f'lamp{g}',shot(Q.LAMPS[g],{'DIRECT','INDIRECT'},spp*3//4,vspp*3//4))
def settle(o,L,memo):
    """vertices buried in another part take their neighbours' light; then an edge-stopping blur over the mesh (as in carriage 06)"""
    m=o.data;n=len(m.vertices);m.calc_loop_triangles();t=np.zeros(len(m.loop_triangles)*3,np.int64);m.loop_triangles.foreach_get('vertices',t);t=t.reshape(-1,3);co=np.zeros(n*3);m.vertices.foreach_get('co',co);co=co.reshape(-1,3)
    N=np.zeros((n,3));q=np.zeros(len(m.loops)*3);m.corner_normals.foreach_get('vector',q);lv=np.zeros(len(m.loops),np.int64);m.loops.foreach_get('vertex_index',lv);N[lv]=q.reshape(-1,3)
    e=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]);e.sort(1);e=np.unique(e[:,0]*n+e[:,1]);e=np.stack([e//n,e%n],1);i=np.concatenate([e[:,0],e[:,1]]);j=np.concatenate([e[:,1],e[:,0]])
    turn=((N[i]-N[j])**2).sum(1);far=np.linalg.norm(co[i]-co[j],axis=1);near=np.exp(-turn/.12)*np.exp(-far/.08);sm=lambda w,v:np.stack([np.bincount(i,w*v[j,k],n) for k in range(3)],1)
    L=L.astype(float);floor_=.12*np.median(L.mean(1));ok=memo.setdefault('ok',(L.mean(1)>floor_).astype(float)).copy()   # what the sky cannot reach is buried; what one lamp cannot reach is only dark
    for _ in range(10):
        w=np.exp(-turn/.6)*ok[j];s=np.bincount(i,w,n);f=(ok==0)&(s>1e-4)
        if not f.any():break
        L[f]=(sm(w,L)/np.maximum(s,1e-9)[:,None])[f];ok[f]=1
    dead=np.nonzero(ok==0)[0]
    if len(dead):
        if 'x' not in memo:
            from mathutils.kdtree import KDTree
            live=np.nonzero(ok)[0];live=live[::max(1,len(live)//250000)];kd=KDTree(len(live));[kd.insert(co[v],int(v)) for v in live];kd.balance();q=[kd.find_n(co[v],8) for v in dead];memo['x']=np.array([[a[1] for a in r_] for r_ in q]);memo['d']=np.array([[a[2] for a in r_] for r_ in q]);say('shut in',o.name,len(dead))
        x,d=memo['x'],memo['d']
        w=(.15+np.clip((N[dead][:,None]*N[x]).sum(-1),0,1))/(d+.004);v=(L[x]*w[...,None]).sum(1)/w.sum(1)[:,None];L[dead]=np.maximum(L[dead],v*.6)
    for _ in range(3):
        dim=min(.004,.05*float(np.percentile(L.mean(1),99))+1e-6);g=np.log(L.mean(1)+dim);w=np.exp(-turn/.05);s=np.bincount(i,w,n);m_=np.bincount(i,w*g[j],n)/np.maximum(s,1e-9);v_=np.sqrt(np.maximum(0,np.bincount(i,w*(g[j]-m_[i])**2,n)/np.maximum(s,1e-9)));odd=(s>1.5)&(np.abs(g-m_)>np.maximum(.16,1.6*v_));L[odd]=(sm(w,L)/np.maximum(s,1e-9)[:,None])[odd]
    for _ in range(4):
        g=np.log(L.mean(1)+dim);w=near*np.exp(-(g[i]-g[j])**2/.30);s=np.bincount(i,w,n)[:,None];L=(L+sm(w,L))/(1+s)
    return L
DRY='dry' in A   # geometry only, under an even light
if MODE=='pack':
    IN=Path(A[1]).resolve();OUT=HERE.parent/'public';ks=sorted(K.parts)
    if ('v','flora') in K.parts:K.parts['v','flora']['C']=[c*.5 for c in K.parts['v','flora']['C']]
    oa=mesh('a',[k for k in ks if k[0]=='a'],True,True);ov=mesh('v',[k for k in ks if k[0]=='v' and not CLEAR(k[1])],False,True);ot=mesh('thin',[k for k in ks if k[0]=='v' and CLEAR(k[1])],False,True)
    lum=np.array([.3,.55,.15]);NL=len(Q.LAMPS)
    def attr(o,nm,L):a=o.data.attributes.new(nm,'FLOAT_VECTOR','POINT');a.data.foreach_set('vector',np.ascontiguousarray(L,np.float32).ravel())
    for o in (ov,ot):
        memo={}
        def load(nm):
            L=np.load(IN/f'{nm}_{o.name}.npy').astype(np.float32) if not DRY else np.full((len(o.data.vertices),3),.5 if nm=='day' else .06,np.float32)
            if len(L)!=len(o.data.vertices):raise SystemExit('the house has changed since it was baked: '+o.name)
            return L if DRY else settle(o,L,memo)
        attr(o,'_DAY',flat_pack(load('day')));G_=[load(f'lamp{g}') for g in range(NL)];T_=sum(G_);attr(o,'_LAMP',flat_pack(T_));w_=np.stack([g@lum for g in G_],1);w_=np.sqrt((w_+2e-5)/(w_.sum(1)[:,None]+2e-5*NL))
        for k in range(0,NL,3):attr(o,f'_W{k//3}',w_[:,k:k+3])
        say('lamps on',o.name)
        o.data.uv_layers.remove(o.data.uv_layers['light'])
    for o in (oa,ov,ot):o.data.color_attributes.active_color_name='tint';o.data.color_attributes.render_color_index=0
    bpy.ops.object.select_all(action='DESELECT')
    for o in (oa,ov,ot):o.select_set(True)
    import json as J_;(OUT/'things.json').write_text(J_.dumps(Q.THINGS))
    for m in bpy.data.materials:m.node_tree.nodes.clear()
    bpy.ops.export_scene.gltf(filepath=str(OUT/'house.glb'),export_format='GLB',use_selection=True,export_yup=True,export_normals=True,export_texcoords=True,export_attributes=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_active_vertex_color_when_no_material=True,export_materials='EXPORT',export_animations=False,export_draco_mesh_compression_enable=True,export_draco_mesh_compression_level=7,export_draco_position_quantization=16,export_draco_normal_quantization=9,export_draco_texcoord_quantization=15,export_draco_color_quantization=8,export_draco_generic_quantization=9)
    say('exported',(OUT/'house.glb').stat().st_size//1024,'KB')
if (MODE=='pack' and not DRY) or MODE=='denoise':
    IN=Path(A[1]).resolve()
    for o in list(bpy.data.objects):bpy.data.objects.remove(o)
    for nm in ('day',*[f'lamp{g}' for g in range(len(Q.LAMPS))]):
        a=np.load(IN/f'{nm}_a.npy').astype(np.float32);n=a.shape[0];S.render.engine='CYCLES';S.render.resolution_x=S.render.resolution_y=n;S.render.resolution_percentage=100
        im=bpy.data.images.new(nm,n,n,float_buffer=True,alpha=False);im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(np.concatenate([a,np.ones((n,n,1),np.float32)],2).ravel());im.filepath_raw=str(IN/f'{nm}_raw.exr');im.file_format='OPEN_EXR';im.save()
        t=bpy.data.node_groups.new('c','CompositorNodeTree');S.compositing_node_group=t;t.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor');i=t.nodes.new('CompositorNodeImage');i.image=im;d=t.nodes.new('CompositorNodeDenoise');o=t.nodes.new('NodeGroupOutput')
        for k in d.inputs:
            if k.name=='HDR':k.default_value=True
        t.links.new(i.outputs[0],d.inputs[0]);t.links.new(d.outputs[0],o.inputs[0]);S.camera=bpy.data.objects.new('c',bpy.data.cameras.new('c'));S.collection.objects.link(S.camera)
        S.render.use_compositing=True;S.render.image_settings.file_format='OPEN_EXR';S.render.image_settings.color_depth='32';S.view_settings.view_transform='Standard';S.view_settings.look='None';S.view_settings.exposure=0;S.render.filepath=str(IN/f'{nm}_clean.exr');bpy.ops.render.render(write_still=True)
        q=bpy.data.images.load(str(IN/f'{nm}_clean.exr'));q.colorspace_settings.name='Non-Color';p=np.zeros(n*n*4,np.float32);q.pixels.foreach_get(p);p=p.reshape(n,n,4)[...,:3];say(nm,'mean before, after',float(a.mean()),float(p.mean()),'max',float(p.max()));np.save(IN/f'{nm}_clean.npy',p.astype(np.float16))
if MODE=='glb':   # the house on its own, with its pictures, for anything that opens a glb (no baked light in it)
    for m in list(bpy.data.materials):bpy.data.materials.remove(m)
    ks=sorted(K.parts)
    if ('v','flora') in K.parts:K.parts['v','flora']['C']=[c*.5 for c in K.parts['v','flora']['C']]
    names=[k[1] for k in ks];obs=[mesh('house',[k for k in ks if not CLEAR(k[1])]),mesh('glass',[k for k in ks if CLEAR(k[1])])]
    for m in bpy.data.materials:
        n=base(m.name.replace('~',''));f=fin(n);t=m.node_tree;t.nodes.clear();N=t.nodes;L=t.links;o=N.new('ShaderNodeOutputMaterial');b=N.new('ShaderNodeBsdfPrincipled');L.new(b.outputs[0],o.inputs[0]);b.inputs['Roughness'].default_value=f['r'];b.inputs['Metallic'].default_value=f['m'];k=f.get('kind');p=n.split(':')
        def im(path,srgb=True,rep=1,to='Base Color'):
            i=pic(path,srgb);x=N.new('ShaderNodeTexImage');x.image=i;u=N.new('ShaderNodeUVMap');u.uv_map='metric';g=N.new('ShaderNodeMapping');g.inputs['Scale'].default_value=(rep,rep,rep);L.new(u.outputs[0],g.inputs[0]);L.new(g.outputs[0],x.inputs[0])
            if to:L.new(x.outputs[0],b.inputs[to])
            return x
        if k=='screen':L.new(im(TEX/f'screen-{p[1]}.png',to=None).outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1.2;b.inputs['Base Color'].default_value=(0,0,0,1)
        elif f.get('em') and n!='frost':q=max(f['em']);b.inputs['Emission Color'].default_value=(*[v/q for v in f['em']],1);b.inputs['Emission Strength'].default_value=min(q,5)
        elif p[0]=='img':
            x=im(HERE.parent/'public/maps'/(Path(p[1]).stem+'.webp'))
            if 'ivy' in n:L.new(x.outputs[1],b.inputs['Alpha'])
        elif k=='flora':im(HERE.parent/'public/maps/skin.webp')
        elif k in('glass','gel'):b.inputs['Alpha'].default_value=.12 if k=='glass' else .6
        elif f['t']:im(TEX/f"{f['t']}.jpg",True,f['rep'])
        m.use_backface_culling=False
    for o in obs:o.data.uv_layers.remove(o.data.uv_layers['light']);o.data.color_attributes.active_color_name='tint';o.data.color_attributes.render_color_index=0
    bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in obs];out=HERE.parent/'public/dollhouse.glb'
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_animations=False,export_image_format='JPEG',export_jpeg_quality=86,export_draco_mesh_compression_enable=True,export_draco_mesh_compression_level=7,export_draco_position_quantization=16,export_draco_texcoord_quantization=15);say('exported',out.stat().st_size>>20,'MB')
if MODE=='view':
    names=A[1].split(',');spp=int(A[2]);wd=int(A[3]);O=Path(A[4]).resolve();O.mkdir(parents=True,exist_ok=True);ks=sorted(K.parts);mesh('a',[k for k in ks if k[0]=='a']);mesh('v',[k for k in ks if k[0]=='v'])
    c=cycles(spp);c.use_denoising=True;light(A[5] if len(A)>5 else 'day');cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));S.collection.objects.link(cam);S.camera=cam;S.render.resolution_x=wd;S.render.resolution_y=wd*2//3;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure={'day':-.35,'dusk':.75,'night':1.0}[A[5] if len(A)>5 else 'day'];S.render.image_settings.file_format='PNG'
    for n in names:
        e,t,le=VIEWS[n];e=Vector((e[0],-e[2],e[1]));t=Vector((t[0],-t[2],t[1]));cam.location=e;cam.rotation_euler=(t-e).to_track_quat('-Z','Y').to_euler();cam.data.lens=le;S.render.filepath=str(O/(n+(A[6] if len(A)>6 else '')+'.png'));bpy.ops.render.render(write_still=True);say('view',n)
