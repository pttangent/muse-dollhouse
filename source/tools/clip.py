"""blender -b -P dollhouse/tools/clip.py    Does anything stand inside something else, or hang in the air?
Every call in house.py that makes a thing is one thing. Lists pairs that go more than 12 mm into each other, and things with little under them."""
import sys;from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'dollhouse/blender'),str(R/'blender')]
import numpy as np,trauma_kit as TK
from mathutils.bvhtree import BVHTree;from mathutils import Vector
OBJ={};real=TK.emit
def emit(*a,**k):
    f=sys._getframe(1);fr=[]
    while f:
        if f.f_code.co_filename.endswith('house.py') and f.f_code.co_name in NAMES:fr.append(f)
        f=f.f_back
    r=real(*a,**k);_,m,P,F=TK.LOG[-1];q=fr[0] if fr else None
    OBJ.setdefault((q.f_code.co_name,q.f_lineno,q.f_lasti) if q else ('?',0,0),[]).append((P,F,m));return r
TK.emit=emit;NAMES=set()
import house as Q
NAMES|={f.__name__ for f in Q.LIST}|{'_kitchen','_hooks'}
for f in Q.LIST:NAMES|={c.cell_contents.__name__ for c in (f.__closure__ or ()) if callable(c.cell_contents)}
src=(R/'dollhouse/blender/house.py').read_text().splitlines()
Q.build(4096);print('## things',len(OBJ))

SKIP={'pane','glass','sheer','water','bathwater','leaf','leafstem','lawn','flora','earth','ink','foam','fur'}
def split(o):   # the separate copies a loop makes, as far as they stand apart
    P=np.concatenate([p for p,_,_ in o]);n=0;F=[]
    for p,f,_ in o:F.append(f+n);n+=len(p)
    return P,np.concatenate(F)
T=[]
for k,o in OBJ.items():
    o=[x for x in o if x[2] not in SKIP and len(x[1])]
    if not o:continue
    P,F=split(o);T.append(dict(k=k,m=o[0][2],P=P,F=F,lo=P.min(0),hi=P.max(0),t=BVHTree.FromPolygons(P.tolist(),F.tolist())))
name=lambda t:f"{t['k'][0]}:{t['k'][1]} {t['m'].split(':')[-1]} @({', '.join(f'{v:.2f}' for v in (t['lo']+t['hi'])/2)})"
out=[]
RAY=[Vector(v).normalized() for v in ((1,.031,.017),(-.02,1,.013),(.011,-.023,1))]
def inside(t,p):   # odd number of walls crossed, three ways
    n=0
    for d in RAY:
        o=p.copy();c=0
        while c<60:
            h=t.ray_cast(o,d)
            if h[0] is None:break
            c+=1;o=h[0]+d*1e-5
        n+=c%2
    return n==3
for i,a in enumerate(T):
    for b in T[i+1:]:
        if (a['lo']>b['hi']-.012).any() or (b['lo']>a['hi']-.012).any() or not a['t'].overlap(b['t']):continue
        best=0;at=None
        for u,v in ((a,b),(b,a)):
            s=((u['P']>v['lo'])&(u['P']<v['hi'])).all(1);Q_=u['P'][s];Q_=Q_[::max(1,len(Q_)//250)]
            for p in Q_:
                p=Vector(p);h=v['t'].find_nearest(p)
                if h[0] is not None and h[3]>max(.012,best) and inside(v['t'],p):best=h[3];at=p
        if best>.012:out.append((best,name(a),name(b),[round(c,2) for c in at]))
for d,a,b,p in sorted(out,key=lambda x:-x[0]):print(f'## in {d*1000:4.0f} mm  {a}  |  {b}  at {p}')
# what is under it: rays down from every part of the underside, to anything but itself
for i,t in enumerate(T):
    s=t['hi']-t['lo']
    if s[1]>.12 or max(s[0],s[2])<.12 or max(s[0],s[2])>1.2:continue   # flat things: cushions, mats, trays
    near=[u for j,u in enumerate(T) if j!=i and not ((t['lo']-.05>u['hi']) | (t['hi']+.05<u['lo'])).any()]
    if not near:print('## held   0%  ',name(t),'alone');continue
    P=np.concatenate([u['P'] for u in near]);F=np.concatenate([u['F']+n for u,n in zip(near,np.cumsum([0]+[len(u['P']) for u in near[:-1]]))]);al=BVHTree.FromPolygons(P.tolist(),F.tolist())
    k=n=0;gx=np.linspace(.06,.94,9)
    for a in gx:
        for b in gx:
            p=Vector((t['lo'][0]+a*s[0],t['lo'][1]-.05,t['lo'][2]+b*s[2]));h=t['t'].ray_cast(p,Vector((0,1,0)))
            if h[0] is None:continue
            n+=1;q=al.ray_cast(h[0]+Vector((0,.025,0)),Vector((0,-1,0)));k+=q[0] is not None and h[0].y-q[0].y<.022
    if n and k/n<.6:print(f'## held {k/n:4.0%}  {name(t)}  y {t["lo"][1]:.2f}')
