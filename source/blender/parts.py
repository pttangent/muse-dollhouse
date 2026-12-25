"""Things shared by every room of the house: the library of borrowed pieces, cloth, plants, books.
Axes as in the train: x right, y up, z towards whoever is looking in; metres."""
import sys,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
for p in (HERE,ROOT/'blender'):sys.path.insert(0,str(p))
import numpy as np,trauma_kit as K
from trauma_kit import *
DATA=next(p for p in (HERE/'data',ROOT/'.work/doll') if p.exists())
r=np.random.default_rng(1224);U=lambda a,b:float(r.uniform(a,b));pick=lambda a:a[int(r.integers(len(a)))]
# colours
LIME,CREAM,MILK=0xeee4d2,0xf3ead8,0xfbf5ea
SAGE,SAGE2,TERRA,OCHRE,RUST,INK=0x7d9180,0x94a68f,0xb8593a,0xd39a35,0x9c3f2a,0x26241f
WALNUT,OAKW,HONEY,BIRCH=0x7a4a2e,0xb9895a,0xc89560,0xdcbf96
IRON,BRASS,STEELC,CHROMEC=0x1f1f20,0xc79a55,0xb9b9b6,0xd6d8da
_box,_emit=K.box,K.emit
def quad(mat,o,X,Y,col,to,kind='a',n=(1,1),dens=1,uv=None):
    """a flat rectangle from corner o along X and Y; its pattern runs on from its neighbour's"""
    o,X,Y=(np.array(v,float) for v in (o,X,Y));w,h=np.linalg.norm(X),np.linalg.norm(Y);a,b=X/w,Y/h
    f=lambda u,v:tuple(o[i]+X[i]*u+Y[i]*v for i in range(3))
    surf(mat,f,*n,col,to=to,kind=kind,size=(w,h),dens=dens,uv=uv or (lambda u,v:((o@a)+u*w,(o@b)+v*h)))
def bar(mat,a,b,s,col,rr=.003,cell=.25):
    """a rectangular section from a to b"""
    a,b=np.array(a,float),np.array(b,float);d=b-a;l=np.linalg.norm(d);d/=l;u=np.cross(d,[0,0,1] if abs(d[2])<.9 else [0,1,0]);u/=np.linalg.norm(u);v=np.cross(d,u);q=rrect(s[0],s[1],rr,1);n=max(1,int(l/cell))
    ts=[(0,.86),(min(.02,rr/l),1)]+[(i/n,1) for i in range(1,n)]+[(1-min(.02,rr/l),1),(1,.86)]
    loft(mat,[[a+d*l*t+u*x*k+v*y*k for x,y in q] for t,k in ts],col)
def cushion(mat,c,s,col,e=.42,seam=None,ry=0,rx=0,rz=0,dent=0,n=(48,20)):
    """a stuffed thing: superellipsoid, tight at the seam"""
    w,h,d=s;f=lambda a,p:np.sign(a)*np.abs(a)**p;k0=r.random(3)*6
    def g(u,v):
        a=u*2*pi;b=(v-.5)*pi;x=f(np.cos(a),e)*np.cos(b)**.55;z=f(np.sin(a),e)*np.cos(b)**.55;y=np.sin(b);q=np.maximum(np.abs(x),np.abs(z));y=y*(1-.5*q**5)-np.where(y>0,dent*np.exp(-(x*x+z*z)*3),0)
        k=1+.012*np.sin(a*9+2)*q**4;y=y*(1+.05*np.sin(x*3+k0[0])*np.sin(z*4+k0[1]));return x*w/2*k,y*h/2,z*d/2*k
    with at(c,rot(0,ry,0)@rot(rx,0,0)@rot(0,0,rz)):
        # even steps round the edge, whatever the corner does; the poles are flat
        t=np.linspace(0,1,1441);p=np.stack(g(t,t*0+.5),1);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];ev=lambda u:np.interp(u*l[-1],l,t)
        a,b=n;UU,VV=np.meshgrid(np.linspace(0,1,a+1),np.linspace(0,1,b+1),indexing='ij');UU=UU.ravel();VV=VV.ravel();G_=lambda u,v:np.stack(g(ev(np.clip(u,0,1)),v),-1);P=G_(UU,VV);du=.004
        Vc=np.clip(VV,.02,.98);N=np.cross(G_(UU+du,Vc)-G_(UU-du,Vc),G_(UU,Vc+.01)-G_(UU,Vc-.01));N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12);N[(N*P).sum(1)<0]*=-1;N[VV<.001]=[0,-1,0];N[VV>.999]=[0,1,0]
        K.emit(mat,P,N,P[:,[0,2]],gridf(a,b),col)
        if seam is not None:q=G_(np.linspace(0,1,73),np.full(73,.5));tube(mat,q,.0036,seam,6,False,None,None,True)
def slab(mat,c,s,col,rr=.05,puff=.012,seam=None,cell=.07):
    """an upholstered block: rounded in every direction, a little proud in the middle"""
    w,h,d=s;q=rrect(1,1,0,1)
    m=[(0,-h/2,rr),(rr*.3,-h/2+rr*.05,rr*.7),(rr*.75,-h/2+rr*.4,rr*.25),(rr,-h/2+rr,0),(rr,0,-puff*.6),(rr,h/2-rr,0),(rr*.75,h/2-rr*.4,rr*.25),(rr*.3,h/2-rr*.05,rr*.7),(0,h/2,rr)]
    nx=max(3,int(w/cell));nz=max(3,int(d/cell));rings=[]
    for _,y,ins in m:
        W_,D_=w-2*ins,d-2*ins;R_=max(.004,rr*1.1-ins*.6);p=[]
        for k,(sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for i in range(5):a=(k+i/4)*pi/2;p.append(((W_/2-R_)*sx+R_*cos(a),(D_/2-R_)*sz+R_*sin(a)))
            L=(nx if k%2==0 else nz);b=((W_/2-R_)*(-sx if k%2==0 else sx)+R_*(cos((k+1)*pi/2)),(D_/2-R_)*(sz if k%2==0 else -sz)+R_*sin((k+1)*pi/2));a0=p[-1]
            for i in range(1,L):p.append((a0[0]+(b[0]-a0[0])*i/L,a0[1]+(b[1]-a0[1])*i/L))
        rings.append([(x,y,z) for x,z in p])
    with at(c):
        loft(mat,rings,col,(True,False))
        W_,D_=w-2*rr,d-2*rr
        surf(mat,lambda u,v:((u-.5)*W_,h/2+puff*(1-(2*u-1)**4)*(1-(2*v-1)**4),(v-.5)*D_),nx,nz,col,to=(0,1,0),uv=lambda u,v:(u*W_,v*D_))
        if seam is not None:tube(mat,rings[6]+[rings[6][0]],.004,seam,6,False,None,None,True)
# ---- pieces from the train -----------------------------------------------------------------
def lib(name):
    if name not in lib.d:
        z=np.load(DATA/'lib'/(name+'.npz'));lib.d[name]=(z['size'],{k[:-2]:tuple(z[k[:-2]+'/'+q] for q in 'PNUCF') for k in z.files if k.endswith('/F')})
    return lib.d[name]
lib.d={}
PLAIN={'abs','alu','bakelite','rubber','wood','brass','steel','chrome','nickel','enamel','cloth','paper','polish','vinyl','fur','foil','glass','shade','ceramic','metal','water','petal','earth','soil'}
def finer(P,N,UV,C,F,most):
    """every edge longer than `most` is halved until none is: light kept at the corners needs corners"""
    P,N,UV,C,F=[np.asarray(a) for a in (P,N,UV,C,F)];F=F.astype(int)
    for _ in range(6):
        E=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1);long_=np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1)>most
        if not long_.any():break
        key=E[:,0]*len(P)+E[:,1];uk,first=np.unique(key[long_],return_index=True);e=E[long_][first];m={int(q):len(P)+i for i,q in enumerate(uk)};n=len(F)
        P,N,UV,C=[np.concatenate([a,(a[e[:,0]]+a[e[:,1]])/2]) for a in (P,N,UV,C)];out=[]
        for i,(a,b,c) in enumerate(F):
            x,y,z=(m.get(int(key[i+j*n])) if long_[i+j*n] else None for j in range(3));t=(x is not None)+(y is not None)+(z is not None)
            if t==0:out.append((a,b,c))
            elif t==3:out+=[(a,x,z),(x,b,y),(z,y,c),(x,y,z)]
            else:
                while not (x is not None and (t==1 or y is not None)):a,b,c,x,y,z=b,c,a,y,z,x
                out+=[(a,x,c),(x,b,c)] if t==1 else [(x,b,y),(a,x,y),(a,y,c)]
        F=np.array(out,int)
    return P,N,UV,C,F
def put(name,p,yaw=0,k=1,swap={},tint=None,skip=(),r3=None,fine=0):
    """a borrowed piece, standing on p, its front turned from +z by yaw"""
    size,parts=lib(name);TAG.append('put:'+name)
    with at(p,rot(0,yaw,0) if r3 is None else r3,k):
        for key,(P,N,UV,C,F) in parts.items():
            if any(re.search(s,key) for s in skip):continue
            P,N,UV,C,F=finer(P,N,UV,C,F,fine) if fine else (P,N,UV,C,F)
            m,_,img=key.partition('|');P=P.astype(float);UV=UV.astype(float)
            mat=swap.get(key,m if img else swap.get(m,m))
            if img and mat==m:mat=f'img:{img}:{m}'
            elif m not in PLAIN and mat==m and (DATA/f'maps/y2k_{m}_{m}_color.png').exists():mat=f'img:y2k_{m}_{m}_color.png:{m}'
            elif mat.startswith('screen'):lo,hi=P.min(0),P.max(0);UV=np.stack([(P[:,0]-lo[0])/(hi[0]-lo[0]),(P[:,1]-lo[1])/(hi[1]-lo[1])],1)
            elif not mat.startswith(('img','screen')):   # the pattern goes on in metres, seen from the side it faces
                a=np.abs(N).argmax(1);UV=np.where((a==0)[:,None],P[:,[2,1]],np.where((a==1)[:,None],P[:,[0,2]],P[:,[0,1]]))
            c=C.astype(float) if tint is None or m not in tint else np.tile(lin(tint[m]),(len(P),1))
            K.emit(mat,P,N,UV,F,c)
    TAG.pop();return size*k
# ---- books -----------------------------------------------------------------------------------
CLOTHS=[0x8c3b2a,0x2f4a5c,0x4d6148,0xc08a3e,0xe2d6bb,0x5b3a45,0x31465f,0xa85a3a,0x7b8a6b,0xd8b978,0x3b3a38,0x9a7b5b,0xb7b39e,0x6d2f2a]
def book(c,h,d,w,col,rz=0,flat=False):
    """spine towards +z; boards, a page block set back, a rounded spine"""
    with at(c,(0,0,rz)):
        box('bookcloth',(-w/2+.0012,h/2,0),(.0024,h,d),col,.0006,cell=.3);box('bookcloth',(w/2-.0012,h/2,0),(.0024,h,d),col,.0006,cell=.3)
        box('page',(0,h/2,-.003),(w-.004,h-.006,d-.010),0xe9dfc6,0,cell=.3,skip='Z')
        a=np.linspace(-1,1,6);x=a*w/2;z=d/2-.004+.0045*np.sqrt(np.maximum(0,1-a*a*.92));P=np.concatenate([np.stack([x,x*0+y,z],1) for y in (0,h)]);N=np.concatenate([np.stack([a*.6,a*0,np.ones(6)],1)]*2)
        emit('bookcloth',P,N,np.stack([P[:,0],P[:,1]],1),gridf(1,5),col)
        if w>.016 and r.random()<.75:
            m=lin(0xe6cf94 if np.mean(lin(col))<.35 else 0x3a2a1e)
            for y in ((.80,.83,.16) if r.random()<.5 else (.72,.22)):surf('foilprint',lambda u,v,y=y:((u-.5)*w*.86,h*y+.0035*(v-.5),d/2+.0012-.0030*(2*u-1)**2),4,1,m,to=(0,0,1))
            if r.random()<.6:hh=h*U(.18,.34);surf('foilprint',lambda u,v:((u-.5)*w*.34,h*.50+hh*(v-.5),d/2+.0012-.0008*(2*u-1)**2),2,1,m,to=(0,0,1))
def shelfbooks(x0,x1,y,z,hmax,depth=.17,fill=1.):
    """a row between x0 and x1, spines at z; some lean, some lie"""
    x=x0
    while x<x1-.012:
        if x>x0+(x1-x0)*fill:return x
        run=int(r.integers(3,9));c0=pick(CLOTHS);same=r.random()<.3;h0=min(hmax-.02,U(.17,.27))
        if r.random()<.14 and x1-x>.24:
            yy=y
            for i in range(int(r.integers(2,5))):
                w=U(.018,.035);h=U(.20,.235)
                if yy+w>y+hmax-.03:break
                with at((x+.118+U(-.004,.004),yy+w/2,z-.075),rot(0,U(-.06,.06),0)@rot(0,0,pi/2)):book((0,-h/2,0),h,.15,w,pick(CLOTHS))
                yy+=w
            x+=.245;continue
        for i in range(run):
            w=.024 if same else U(.012,.040);h=h0 if same else min(hmax-.015,h0*U(.86,1.1));d=min(depth,h*.72)
            if x+w>x1:return x
            book((x+w/2,y,z-d/2-U(0,.006)),h,d,w,c0 if same else pick(CLOTHS));x+=w+.0006
        if r.random()<.22 and x<x1-.09:
            h=U(.18,.23);w=.022;a=.19;book((x+h*sin(a)+w*.5*cos(a)-.001,y,z-.075),h,.15,w,pick(CLOTHS),a);x+=h*sin(a)+w+.006
    return x
# ---- leaves ----------------------------------------------------------------------------------
def blade(P0,yaw,pitch,L,W,col,shape='ovate',bend=.9,fold=.16,wave=.04,roll=0,nu=4,nv=9,mat='leaf'):
    """one leaf from its stalk outwards; pitch above the horizon, bends down on its way"""
    k=r.random(3)*6
    if shape=='monstera':nu,nv=8,30
    def half(v,s):
        if shape=='monstera':
            w=np.sin(np.clip(v*.93+.07,0,1)*pi)**.55*(1.12-.42*v);t=(v*5.6+.35*s+k[0]*.1)%1;return w*np.where((v>.16)&(v<.90),1-.62*np.exp(-((t-.5)/.13)**2),1)
        if shape=='sword':return np.minimum(1,(1.02-v)*3.2)**.7*(.55+.55*np.minimum(1,v*3))
        if shape=='round':return np.sqrt(np.maximum(0,1-(2*v-1)**2))
        if shape=='lance':return np.sin(np.clip(v*.97+.03,0,1)*pi)**.9
        return np.sin(np.clip(v*.95+.05,0,1)**.8*pi)**.7
    def f(u,v):
        t=(u-.5)*2;s=np.sign(t);w=half(v,s)*W/2;a=pitch-bend*v**1.3*.62;z=L*(v*np.cos(pitch-bend*v*.42));y=L*(v*np.sin(pitch-bend*v*.42))
        up=fold*np.abs(t)*w+wave*W*np.sin(t*2.6+k[1]+v*7)*np.abs(t)*.6;x=t*w*(1-.10*fold)
        return x*cos(roll),y+up*np.cos(a)+x*sin(roll),z-up*np.sin(a)
    c=lin(col)*(1+(r.random()-.5)*.28)
    with at(P0,(0,yaw,0)):surf(mat,f,nu,nv,c,uv=lambda u,v:(u,.02+.96*v))
def pot(p,R_,h,col=TERRA,mat='clay',soil=True,saucer=True):
    with at(p):
        if saucer:lathe(mat,[(0,.004),(R_*.92,.004),(R_*1.0,.022),(R_*1.03,.022),(R_*.96,0),(0,0)][::-1],col,28)
        lathe(mat,[(0,.008),(R_*.70,.008),(R_*.90,h*.80),(R_*1.0,h*.80),(R_*1.02,h*.82),(R_*1.02,h*.985),(R_*1.0,h),(R_*.93,h),(R_*.92,h*.97),(R_*.90,h*.88)],col,32)
        if soil:lathe('earth',[(R_*.905,h*.88),(R_*.6,h*.895),(R_*.3,h*.90),(0,h*.905)][::-1],0x3a271b,24)
def stem(mat,pts,a,b,col,seg=6):tube(mat,spline(pts,5),[a,b],col,seg)
@piece
def monstera(p,k=1.,n=16,yaw=0):
    R_=.15*k;pot(p,R_,.25*k,0xe9e2d2,'glaze')
    with at((p[0],p[1]+.22*k,p[2])):
        for i in range(n):
            a=yaw+i*2.4;t=(i+.5)/n;h=k*(.18+.52*t+U(-.05,.05));o=k*(.34-.16*t);e=(sin(a)*o,h,cos(a)*o);stem('leafstem',[(sin(a)*.02,0,cos(a)*.02),(sin(a)*o*.35,h*.62,cos(a)*o*.35),e],.0055*k,.0035*k,0x5d7a3c)
            L=k*U(.24,.34)*(1.1-.3*t);blade(e,a+U(-.3,.3),U(-.15,.35),L,L*.92,pick([0x3f6b32,0x4a7a3a,0x35602f]),'monstera',U(.7,1.2),.10,.05,U(-.2,.2))
@piece
def ficus(p,k=1.,n=54,H_=1.7):
    """fiddle-leaf fig, a small tree"""
    pot(p,.17,.30,TERRA)
    with at((p[0],p[1]+.27,p[2])):
        T=spline([(0,0,0),(.02,.35*k,.01),(-.02,.8*k,.02),(.015,1.15*k,-.01),(0,H_-.35,0)],8);tube('bark',T,[.016,.013,.010,.006],0x7a6248,9)
        for b in range(4):
            a=b*1.9+.4;y0=.62*k+b*.17;tube('bark',spline([(0,y0,0),(sin(a)*.12,y0+.16,cos(a)*.12),(sin(a)*.22,y0+.38,cos(a)*.22)],5),[.008,.004],0x7a6248,7)
            for i in range(15):t=(i+1)/15;q=(sin(a)*.22*t,y0+.38*t**.9,cos(a)*.22*t);blade(q,a+i*2.4,U(.1,.8),U(.16,.24),U(.11,.16),pick([0x47702f,0x3b6630,0x5a8238]),'ovate',U(.6,1.2),.22,.07,U(-.2,.2))
        for i in range(n-24):
            t=.42+.58*i/(n-25);q=T[int(t*(len(T)-1))];blade(q,i*2.4,U(.2,.9),U(.15,.22),U(.10,.14),pick([0x47702f,0x3b6630,0x6a9040]),'ovate',U(.6,1.2),.22,.07)
@piece
def sansevieria(p,k=1.,n=13,pc=0xd8a13c):
    pot(p,.095*k,.17*k,pc,'glaze')
    for i in range(n):a=i*2.4;o=.05*k*sqrt((i+.5)/n);blade((p[0]+sin(a)*o,p[1]+.14*k,p[2]+cos(a)*o),a,1.42-.25*(i/n)+U(-.05,.05),k*U(.30,.52),k*.048,pick([0x5d7d4a,0x6d8a52,0x4d6e46]),'sword',.15,.5,.02,0,3,8)
@piece
def pothos(p,k=1.,strands=7,drop=.55,pc=CREAM,front=0.,spread=2.2):
    """hangs over the edge it stands on"""
    pot(p,.075*k,.12*k,pc,'glaze',saucer=False)
    for s in range(strands):
        a=front+(s/(max(1,strands-1))-.5)*spread;L=drop*U(.45,1.);o=.085*k;y=p[1]+.115*k;P=[(p[0]+sin(a)*.03,y,p[2]+cos(a)*.03),(p[0]+sin(a)*o,y+.03,p[2]+cos(a)*o),(p[0]+sin(a)*(o+.045),y-.06,p[2]+cos(a)*(o+.045)),(p[0]+sin(a)*(o+.05)+U(-.04,.04),y-L*.5,p[2]+cos(a)*(o+.05)),(p[0]+sin(a)*(o+.045)+U(-.06,.06),y-L,p[2]+cos(a)*(o+.045))];T=spline(P,7);tube('leafstem',T,.0016,0x7a8f45,5,maxl=0)
        for i in range(2,len(T),2):blade(T[i],a+(1 if i%4 else -1)*U(.5,1.3),U(-.7,-.1),U(.045,.075)*k,U(.036,.056)*k,pick([0x7fa04a,0x6a913f,0x94ae58]),'ovate',.6,.2,.05,0,2,4)
    for i in range(12):a=i*2.4;blade((p[0]+sin(a)*.03,p[1]+.11*k,p[2]+cos(a)*.03),a,U(.4,1.1),U(.07,.10)*k,U(.05,.07)*k,pick([0x7fa04a,0x6a913f]),'ovate',.8,.2,.05,0,2,5)
@piece
def fern(p,k=1.,n=22,pc=0x8aa39a):
    pot(p,.085*k,.13*k,pc,'glaze')
    for i in range(n):
        a=i*2.4;L=k*U(.24,.38);pt=U(.5,1.2);T=[(0,0,0)]
        for j in range(1,12):b=pt-j/11*1.5;T.append((T[-1][0]+sin(a)*cos(b)*L/11,T[-1][1]+sin(b)*L/11,T[-1][2]+cos(a)*cos(b)*L/11))
        T=np.array(T)+[p[0],p[1]+.115*k,p[2]];tube('leafstem',T,.0011,0x6d8a3e,4,maxl=0)
        for j in range(2,12):
            for s in (-1,1):blade(T[j],a+s*1.25,-.1-j*.05,L*.17*sin(j/11*pi*.9+.25),.013*k,pick([0x7ba24a,0x6b9444,0x86ac52]),'lance',.5,.1,0,0,2,3)
@piece
def olive(p,H_=1.5):
    pot(p,.20,.34,0xcfc4b0,'clay')
    with at((p[0],p[1]+.31,p[2])):
        tube('bark',spline([(0,0,0),(.03,.3,0),(-.02,.62,.02),(0,.85,0)],8),[.020,.014],0x8a7a66,9)
        for b in range(34):
            a=b*2.4;y0=.50+.010*b;e=(sin(a)*U(.18,.34),y0+U(.25,.55),cos(a)*U(.18,.34));T=spline([(0,y0,0),(e[0]*.5,y0+.2,e[2]*.5),e],7);tube('bark',T,[.006,.002],0x8a7a66,5,maxl=0)
            for i in range(2,len(T)):
                for s in (-1,0,1):blade(T[i],a+s*U(.7,1.5),U(-.1,.9),U(.06,.095),.021,pick([0x7e8f63,0x90a075,0x6b7f55]),'lance',.4,.1,0,0,2,3)
# ---- flowers of carriage 01 ------------------------------------------------------------------
_fl={n:(a,b) for n,a,b in json.load(open(DATA/'flora/list.json'))}
def flower(n,p,yaw=0,k=1.):
    nv,ni=_fl[n];d=np.fromfile(DATA/f'flora/{n}.bin',np.float32);c=np.split(d,np.cumsum([nv*3,nv*4,nv*2,nv*4,nv*4]));P=c[0].reshape(-1,3);N=c[1].reshape(-1,4)[:,:3];UV=c[2].reshape(-1,2);Q=c[3].reshape(-1,4);T=c[4].reshape(-1,4);F=c[5].astype(int).reshape(-1,3)
    F=F[Q[F[:,0],0]!=29]   # hairs: too fine for a house this size
    w=np.abs((UV+1)%2-1);w=np.clip(w,.02,.98);l=Q[:,0];u=np.stack([(l%8+w[:,0])/8,1-(l//8+w[:,1])/5],1)
    C=T[:,:3]/255*2*(.55+.45*Q[:,3:4]/255)
    with at(p,(0,yaw,0),k):K.emit('flora',P,N,u,F,C)
