"""Modelling kernel for room 06. Game axes: x right, y up, -z towards the exit, metres.
Every solid carries its own analytic normals, so a one-segment bevel already
shades as a round edge. Two kinds of light storage: 'a' = its own chart in the
4096 lightmap (large flats), 'v' = one value per vertex (everything else)."""
import numpy as np, math
from math import sin,cos,pi,sqrt,atan2,hypot
rng=np.random.default_rng(1872)
def lin(c):
    if not isinstance(c,(int,np.integer)):return np.array(c,float)[:3]
    v=np.array([(c>>s&255)/255 for s in (16,8,0)]);return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
def mixc(a,b,t):return lin(a)*(1-t)+lin(b)*t
parts={};charts=[]
# nothing in a room is whiter than its material can be (measured reflectances, physicallybased.info)
CEIL=dict(paint=.86,plain=.86,wall=.86,ceramic=.77,polish=.80,paper=.87,crease=.87,cloth=.88,satin=.86,rubber=.75,bone=.79,ball=.80,wood=.80,leaf=.80,chalk=.90)
FINISHED={0xd3d8da:'chrome',0xe4e6e7:'alu'}
def honest(mat,c):
    k=CEIL.get(mat)
    return c if k is None else c*np.minimum(1,k/np.maximum(c.max(-1,keepdims=True),1e-6))
STACK=[(np.eye(3),np.zeros(3))]
TAG=['room'];LOG=[];COUNT={}
def piece(f):
    """marks a function that makes one object: tools can then ask what touches what"""
    def g(*a,**k):
        n=f.__name__;COUNT[n]=COUNT.get(n,0)+1;TAG.append(f'{n}#{COUNT[n]}')
        try:return f(*a,**k)
        finally:TAG.pop()
    return g
def mark(n):
    """from here on, inside the current function, a different object"""
    TAG[-1]=TAG[-1].split(':')[0]+':'+n
class named:
    def __init__(s,n):s.n=n
    def __enter__(s):TAG.append(s.n)
    def __exit__(s,*a):TAG.pop()
def rot(x=0,y=0,z=0):
    cx,sx,cy,sy,cz,sz=cos(x),sin(x),cos(y),sin(y),cos(z),sin(z)
    return np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
class at:
    def __init__(s,p=(0,0,0),r=(0,0,0),k=1):
        R=r if isinstance(r,np.ndarray) else rot(*r);s.m=(R@np.diag(np.ones(3)*k),np.array(p,float))
    def __enter__(s):A,t=STACK[-1];B,u=s.m;STACK.append((A@B,A@u+t))
    def __exit__(s,*a):STACK.pop()
def emit(mat,P,N,UV,F,col,kind='v',chart=None):
    if mat=='metal' and not isinstance(col,np.ndarray) and col in FINISHED:mat=FINISHED[col]
    A,t=STACK[-1];P=np.asarray(P,float)@A.T+t;I=np.linalg.inv(A);N=np.asarray(N,float)@I;N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-30)
    b=parts.setdefault((kind,mat),dict(P=[],N=[],U=[],C=[],F=[],L=[],n=0))
    c=np.asarray(col,float) if isinstance(col,np.ndarray) and col.ndim==2 else np.tile(lin(col),(len(P),1))
    c=honest(mat,c);F=np.asarray(F,int)
    if len(F):
        a=P[F[:,0]];g=np.cross(P[F[:,1]]-a,P[F[:,2]]-a);bad=(g*N[F].sum(1)).sum(1)<0;F=F.copy();F[bad]=F[bad][:,[0,2,1]]
    LOG.append((TAG[-1],mat,P,F));b['P'].append(P);b['N'].append(N);b['U'].append(np.asarray(UV,float));b['C'].append(c);b['F'].append(F+b['n'])
    L=np.zeros((len(P),2))
    if chart is not None:charts.append(dict(b=b,i=len(b['L']),st=chart[0],w=chart[1],h=chart[2],k=chart[3] if len(chart)>3 else 1))
    b['L'].append(L);b['n']+=len(P)
def gridf(a,b,o=0):
    i,j=np.mgrid[:a,:b];q=(i*(b+1)+j).ravel()+o
    return np.concatenate([np.stack([q,q+b+1,q+b+2],1),np.stack([q,q+b+2,q+1],1)])
def surf(mat,f,nu,nv,col,flip=False,kind='v',size=None,uv=None,dens=1,tint=None,to=None):
    """f(u,v)->xyz arrays; normals by differentiation."""
    u,v=np.meshgrid(np.linspace(0,1,nu+1),np.linspace(0,1,nv+1),indexing='ij');u=u.ravel();v=v.ravel()
    F=lambda a,b:np.stack(np.broadcast_arrays(*f(a,b)),-1).astype(float);P=F(u,v);e=1e-4
    c=lambda q:np.clip(q,0,1);N=np.cross(F(c(u+e),v)-F(c(u-e),v),F(u,c(v+e))-F(u,c(v-e)));bad=np.linalg.norm(N,axis=1)<1e-22;N[bad]=np.cross(F(c(u+.02),c(v+.02))-F(c(u-.02),v),F(u,c(v+.02))-F(c(u+.01),c(v-.02)))[bad]
    if flip:N=-N
    if to is not None and (N@np.array(to,float)).sum()<0:N=-N
    w,h=size or (np.linalg.norm(F(np.linspace(0,1,33),np.zeros(33)+.5)[1:]-F(np.linspace(0,1,33),np.zeros(33)+.5)[:-1],axis=1).sum(),np.linalg.norm(F(np.zeros(33)+.5,np.linspace(0,1,33))[1:]-F(np.zeros(33)+.5,np.linspace(0,1,33))[:-1],axis=1).sum())
    U=np.stack([u*w,v*h],1) if uv is None else np.stack(np.broadcast_arrays(*uv(u,v)),-1)
    emit(mat,P,N,U,gridf(nu,nv),tint(P) if tint else col,kind,(np.stack([u,v],1),w,h,dens) if kind=='a' else None)
def box(mat,c,s,col,r=.002,rx=0,ry=0,rz=0,cell=.12,atlas=False,skip='',jit=True,tint=None):
    c=np.array(c,float);s=np.array(s,float);r=min(r,min(s)*.49);h=s/2;n=[max(1,int(math.ceil(v/cell-.01))) for v in s]
    o=rng.random(2)*3 if jit else np.zeros(2)
    with at(c,(rx,ry,rz)):
        idx={};P=[];N=[];U=[];FF=[];k=0
        for ax in range(3):
            a,b=(ax+1)%3,(ax+2)%3
            for sg in (-1,1):
                big=atlas and min(s[a],s[b])>.2
                na,nb=n[a],n[b];ta=np.linspace(-1,1,na+1);tb=np.linspace(-1,1,nb+1);A,B=np.meshgrid(ta*(h[a]-r),tb*(h[b]-r),indexing='ij')
                p=np.zeros(((na+1)*(nb+1),3));p[:,a]=A.ravel();p[:,b]=B.ravel();p[:,ax]=sg*h[ax];nn=np.zeros_like(p);nn[:,ax]=sg
                # grain along the longest side of the face
                uv=np.stack([p[:,a],p[:,b]],1) if s[a]<s[b] else np.stack([p[:,b],p[:,a]],1);uv=uv+o
                name='xyz'[ax] if sg<0 else 'XYZ'[ax]
                if big and name not in skip:
                    q=np.stack([(A/(h[a]-r)/2+.5).ravel(),(B/(h[b]-r)/2+.5).ravel()],1);emit(mat,p,nn,uv,gridf(na,nb),tint(p@STACK[-1][0].T+STACK[-1][1]) if tint else col,'a',(q,s[a],s[b]))
                idx[ax,sg]=(k,na,nb);P.append(p);N.append(nn);U.append(uv)
                if not big and name not in skip:FF.append(gridf(na,nb,k))
                k+=len(p)
        if r>0:
            def edge(ax,sg,other,so):  # vertex ids of face(ax,sg) along the side touching face(other,so)
                k0,na,nb=idx[ax,sg];a,b=(ax+1)%3,(ax+2)%3
                return k0+(na if so>0 else 0)*(nb+1)+np.arange(nb+1) if other==a else k0+np.arange(na+1)*(nb+1)+(nb if so>0 else 0)
            for ax in range(3):
                ot=(ax+1)%3
                for s1 in (-1,1):
                    for s2 in (-1,1):
                        e,f=edge(ax,s1,ot,s2),edge(ot,s2,ax,s1);FF.append(np.concatenate([np.stack([e[:-1],e[1:],f[1:]],1),np.stack([e[:-1],f[1:],f[:-1]],1)]))
            for sx in (-1,1):
                for sy in (-1,1):
                    for sz in (-1,1):
                        q=[]
                        for ax,sg in ((0,sx),(1,sy),(2,sz)):
                            k0,na,nb=idx[ax,sg];S=(sx,sy,sz);a,b=(ax+1)%3,(ax+2)%3;q.append(k0+(na if S[a]>0 else 0)*(nb+1)+(nb if S[b]>0 else 0))
                        FF.append(np.array([q]))
        F=np.concatenate(FF) if FF else np.zeros((0,3),int);used=np.unique(F);m=np.full(k,-1);m[used]=np.arange(len(used))
        PP=np.concatenate(P)
        if len(used):emit(mat,PP[used],np.concatenate(N)[used],np.concatenate(U)[used],m[F],tint(PP[used]@STACK[-1][0].T+STACK[-1][1]) if tint else col)
def lathe(mat,prof,col,seg=20,c=(0,0,0),r=(0,0,0),sq=(1,1,1),crease=.6):
    """prof: [(radius,y)...]; a sharp turn in the profile gets its own edge."""
    if crease<=-1:   # round all the way: one skin, no seams for the light to break on
        p=np.array(prof,float);t=np.gradient(p,axis=0);n=np.stack([t[:,1],-t[:,0]],1);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);a=np.linspace(0,2*pi,seg+1);ca,sa=np.cos(a),np.sin(a);l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]);n[0]=[0,n[0][1]] if p[0][0]<1e-9 else n[0];n[-1]=[0,n[-1][1]] if p[-1][0]<1e-9 else n[-1]
        P=np.stack([p[:,:1]*ca,np.repeat(p[:,1:],seg+1,1),p[:,:1]*sa],-1).reshape(-1,3);N=np.stack([n[:,:1]*ca,np.repeat(n[:,1:],seg+1,1),n[:,:1]*sa],-1).reshape(-1,3);U=np.stack([np.repeat(a[None]*p[:,0].max(),len(p),0),np.repeat(l[:,None],seg+1,1)],-1).reshape(-1,2)
        with at(c,rot(*r)@np.diag(np.array(sq,float))):emit(mat,P,N,U,gridf(len(p)-1,seg),col)
        return
    p=[np.array(q,float) for q in prof];rows=[]
    for i in range(len(p)-1):
        d=p[i+1]-p[i];l=np.linalg.norm(d)
        if l<1e-9:continue
        n=np.array([d[1],-d[0]])/l;rows.append((p[i],p[i+1],n))
    P=[];N=[];U=[];F=[];k=0;v=0;a=np.linspace(0,2*pi,seg+1);ca,sa=np.cos(a),np.sin(a)
    for j,(q0,q1,n) in enumerate(rows):
        n0=n1=n
        if j and np.dot(rows[j-1][2],n)>crease:n0=rows[j-1][2]+n
        if j<len(rows)-1 and np.dot(rows[j+1][2],n)>crease:n1=rows[j+1][2]+n
        l=np.linalg.norm(q1-q0)
        for q,nn,vv in ((q0,n0,v),(q1,n1,v+l)):
            nn=nn/np.linalg.norm(nn);P.append(np.stack([q[0]*ca,np.full(seg+1,q[1]),q[0]*sa],1));N.append(np.stack([nn[0]*ca,np.full(seg+1,nn[1]),nn[0]*sa],1));U.append(np.stack([a*max(q0[0],q1[0]),np.full(seg+1,vv)],1))
        i=np.arange(seg)+k;F+=[np.stack([i,i+1,i+seg+2],1),np.stack([i,i+seg+2,i+seg+1],1)];k+=2*(seg+1);v+=l
    with at(c,rot(*r)@np.diag(np.array(sq,float))):emit(mat,np.concatenate(P),np.concatenate(N),np.concatenate(U),np.concatenate(F),col)
def cyl(mat,c,r0,r1,h,col,r=(0,0,0),seg=16,b=None):
    b=min(.0012,min(r0,r1)*.3,h*.3) if b is None else b
    lathe(mat,[(0,-h/2),(r0-b,-h/2),(r0,-h/2+b),(r1,h/2-b),(r1-b,h/2),(0,h/2)],col,seg,c,r)
def ball(mat,c,s,col,seg=12,r=(0,0,0)):
    s=(s,s,s) if np.isscalar(s) else s;t=np.linspace(-pi/2,pi/2,max(5,seg//2+1));lathe(mat,[(max(0,cos(a)),sin(a)) for a in t],col,seg,c,r,s,-1)
def dome(mat,c,rad,h,col,r=(0,0,0),seg=10):lathe(mat,[(rad*cos(a),h*sin(a)) for a in np.linspace(0,pi/2,4)],col,seg,c,r,(1,1,1),-1)
def spline(pts,n):
    p=np.array(pts,float);q=np.concatenate([[2*p[0]-p[1]],p,[2*p[-1]-p[-2]]]);o=[]
    for i in range(len(p)-1):
        a,b,c,d=q[i:i+4]
        for t in np.arange(n)/n:o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[p[-1]])
def bend(pts,R,n=5):
    """A real tube bend: straight runs, circular arcs of radius R at each corner."""
    p=[np.array(q,float) for q in pts];o=[p[0]]
    for a,b,c in zip(p,p[1:],p[2:]):
        u=(a-b)/np.linalg.norm(a-b);v=(c-b)/np.linalg.norm(c-b);th=math.acos(np.clip(np.dot(u,v),-1,1))
        if th>pi-.02:o.append(b);continue
        d=min(R/math.tan(th/2),np.linalg.norm(a-b)*.49,np.linalg.norm(c-b)*.49);r=d*math.tan(th/2);w=(u+v)/np.linalg.norm(u+v);m=b+w*r/sin(th/2)
        s=b+u*d-m;e=b+v*d-m;ph=math.acos(np.clip(np.dot(s,e)/r/r,-1,1))
        for i in range(n+1):t=i/n;o.append(m+(s*sin((1-t)*ph)+e*sin(t*ph))/sin(ph))
    o.append(p[-1]);return np.array(o)
def tube(mat,path,rad,col,seg=10,cap=True,maxl=.10,flat=None,closed=False):
    p=np.array(path,float)
    if maxl:
        q=[p[0]]
        for a,b in zip(p,p[1:]):
            k=max(1,int(np.linalg.norm(b-a)/maxl+.99));q+=[a+(b-a)*i/k for i in range(1,k+1)]
        p=np.array(q)
    n=len(p);T=np.gradient(p,axis=0)
    if closed:T[0]=T[-1]=p[1]-p[-2]
    T/=np.maximum(np.linalg.norm(T,axis=1,keepdims=True),1e-9)
    x=np.cross(T[0],[0,1,0]) if abs(T[0][1])<.9 else np.cross(T[0],[1,0,0]);x/=np.linalg.norm(x);X=[]
    for t in T:x=x-t*np.dot(x,t);x/=np.linalg.norm(x);X.append(x)
    X=np.array(X);Y=np.cross(T,X);a=np.linspace(0,2*pi,seg+1);r=np.full(n,rad) if np.isscalar(rad) else np.interp(np.linspace(0,1,n),np.linspace(0,1,len(rad)),rad)
    fx,fy=flat or (1,1)
    N=X[:,None]*(np.cos(a)*fy)[None,:,None]+Y[:,None]*(np.sin(a)*fx)[None,:,None];D=X[:,None]*(np.cos(a)*fx)[None,:,None]+Y[:,None]*(np.sin(a)*fy)[None,:,None]
    P=p[:,None]+D*r[:,None,None];l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))])
    U=np.stack(np.broadcast_arrays(a[None]*r.max(),l[:,None]),-1)
    emit(mat,P.reshape(-1,3),N.reshape(-1,3),U.reshape(-1,2),gridf(n-1,seg),col)
    if cap and not closed:
        for i,s in ((0,-1),(n-1,1)):
            q=np.concatenate([[p[i]],P[i,:-1]]);F=[[0,j+1,(j+1)%seg+1] for j in range(seg)];emit(mat,q,np.tile(T[i]*s,(seg+1,1)),q[:,:2],F,col)
def torus(mat,c,R,r,col,rt=(0,0,0),seg=20,sub=8,sq=(1,1,1)):
    a=np.linspace(0,2*pi,seg+1)
    with at(c,rot(*rt)@np.diag(np.array(sq,float))):tube(mat,np.stack([R*np.cos(a),0*a,R*np.sin(a)],1),r,col,sub,False,None,None,True)
def loft(mat,rings,col,cap=(True,True),smooth=True):
    """closed rings [n,3], joined; normals by differentiation"""
    P=np.array(rings,float);m,n,_=P.shape;P=np.concatenate([P,P[:,:1]],1)
    du=np.gradient(P,axis=0);dv=np.roll(P[:,:-1],-1,1)-np.roll(P[:,:-1],1,1);dv=np.concatenate([dv,dv[:,:1]],1);N=np.cross(dv,du);c=P.mean(1,keepdims=True)
    if (N*(P-c)).sum()<0:N=-N
    L=np.concatenate([np.zeros((1,n+1)),np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=2),0)]);W=np.concatenate([np.zeros((m,1)),np.cumsum(np.linalg.norm(np.diff(P,axis=1),axis=2),1)],1)
    emit(mat,P.reshape(-1,3),N.reshape(-1,3),np.stack([W,L],-1).reshape(-1,2),gridf(m-1,n),col)
    for i,on in ((0,cap[0]),(m-1,cap[1])):
        if on:
            q=np.concatenate([[P[i,:-1].mean(0)],P[i,:-1]]);nn=np.cross(q[1]-q[0],q[1+n//4]-q[0]);o=q[0]-P[1 if i==0 else m-2,:-1].mean(0)
            if np.dot(nn,o)<0:nn=-nn
            emit(mat,q,np.tile(nn,(n+1,1)),q[:,[0,2]],[[0,j+1,(j+1)%n+1] for j in range(n)],col)
def rrect(w,h,r,n=4):
    r=min(r,w/2,h/2);o=[]
    for k,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for i in range(n+1):a=(k+i/n)*pi/2;o.append(((w/2-r)*sx+r*cos(a),(h/2-r)*sy+r*sin(a)))
    return np.array(o)
def sheet(tex,c,w,h,d,uv=(0,0,1,1),turn=0,curl=0,n=None,col=0xffffff,off=0):
    """printed matter. d: facing '+x','-x','+z','-z','up'; curl lifts the corners"""
    R={'+x':((0,0,-1),(0,1,0),(1,0,0)),'-x':((0,0,1),(0,1,0),(-1,0,0)),'+z':((1,0,0),(0,1,0),(0,0,1)),'-z':((-1,0,0),(0,1,0),(0,0,-1)),'up':((0,0,-1),(-1,0,0),(0,1,0))}[d]
    X,Y,Z=(np.array(v,float) for v in R);ct,st=cos(turn),sin(turn);X,Y=X*ct+Y*st,Y*ct-X*st;k=n or (max(2,int(w/.05)),max(2,int(h/.05)));s=rng.random(4)
    def f(u,v):
        z=off+curl*sum(s[i]*np.clip(1-(np.abs(u-a)*w+np.abs(v-b)*h)/.11,0,1)**2 for i,(a,b) in enumerate(((0,0),(1,0),(0,1),(1,1))))
        p=np.array(c,float)+((u-.5)*w)[...,None]*X+((v-.5)*h)[...,None]*Y+(z+0*u)[...,None]*Z;return p[...,0],p[...,1],p[...,2]
    surf('print:'+tex,f,k[0],k[1],col,uv=lambda u,v:(uv[0]+(uv[2]-uv[0])*u,1-(uv[3]+(uv[1]-uv[3])*v)))
def pack(size=4096,pad=6):
    def attempt(D):
        r=[(max(4,math.ceil(c['w']*D*c['k'])),max(4,math.ceil(c['h']*D*c['k']))) for c in charts];x=y=row=0;o=[None]*len(r)
        for i in sorted(range(len(r)),key=lambda i:-min(r[i])):
            t=r[i][1]>r[i][0];w,h=(r[i][1],r[i][0]) if t else r[i]
            if w+pad>size:return None
            if x+w+pad>size:x=0;y+=row;row=0
            o[i]=(x+pad/2,y+pad/2,w,h,t);x+=w+pad;row=max(row,h+pad)
        return o if y+row<=size else None
    lo,hi=20,600
    for _ in range(22):
        m=(lo+hi)/2
        if attempt(m):lo=m
        else:hi=m
    for c,(x,y,w,h,t) in zip(charts,attempt(lo)):
        q=c['st'][:,::-1] if t else c['st'];c['b']['L'][c['i']]=np.stack([(x+.5+q[:,0]*(w-1))/size,(y+.5+q[:,1]*(h-1))/size],1)
    return lo
