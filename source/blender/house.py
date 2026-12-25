"""The house of one person and one dog. Plan: dollhouse/README.md.  Everything is built by build()."""
from parts import *
W,D,H=10.6,6.8,5.4;MX,MZ,MY=4.365,3.1,2.72;T=.22      # room, mezzanine edge, mezzanine floor, wall
BX1,BZ=6.25,2.0;BALX=12.75;GX=8.05;GZ=3.05;Z1,Z2=3.1,5.2             # bathroom; balcony; the two roof beams
TR=.255;RI=.17;tread=lambda k:.51+RI*k;tx=lambda k:1.05+TR*k
FR=dict(back=((0,0,0),0),left=((0,0,0),pi/2),right=((W,0,0),-pi/2))
# ---- walls ---------------------------------------------------------------------------------
def face(mat,col,ax,at_,u0,u1,y0,y1,holes,to,dens=1):
    us=sorted({u0,u1,*[min(max(h,u0),u1) for q in holes for h in q[:2]]})
    for a,b in zip(us,us[1:]):
        m=(a+b)/2;cut=sorted((max(q[2],y0),min(q[3],y1)) for q in holes if q[0]<m<q[1]);y=y0
        for c,d in cut+[(y1,y1)]:
            if c-y>.005:o,X=((a,y,at_),(b-a,0,0)) if ax=='x' else ((at_,y,a),(0,0,b-a));quad(mat,o,X,(0,c-y,0),col,to,dens=dens,n=(max(1,int((b-a)/.6)),max(1,int((c-y)/.6))))
            y=max(y,d)
def wall(ax,at_,s,u0,u1,y0,y1,holes=(),inside=('lime',LIME)):
    """s: which way the inside lies. Outside is limewashed render; the cut edge shows the ply"""
    o=at_-s*T;to=(0,0,s) if ax=='x' else (s,0,0);back=tuple(-v for v in to)
    face(*inside,ax,at_,u0,u1,y0,y1,holes,to);face('lime',0xe6dccb,ax,o,u0-(T if ax=='z' else 0),u1,y0-(.055 if y0==0 else 0),y1,holes,back,.35)   # the outer skin turns the corner and goes down to the plinth
    for a,b,c,d in holes:
        for (p,q,t_) in (((a,c),(b,c),(0,1,0)),((a,d),(b,d),(0,-1,0))):
            P=(p[0],p[1],at_) if ax=='x' else (at_,p[1],p[0]);X=(b-a,0,0) if ax=='x' else (0,0,b-a);Y=(0,0,-s*T) if ax=='x' else (-s*T,0,0);quad('paint',P,X,Y,MILK,t_,dens=.6)
        for u,g in ((a,1),(b,-1)):
            P=(u,c,at_) if ax=='x' else (at_,c,u);Y=(0,0,-s*T) if ax=='x' else (-s*T,0,0);quad('paint',P,(0,d-c,0),Y,MILK,(g,0,0) if ax=='x' else (0,0,g),dens=.6)
@piece
def window(side,u,w,y0,y1,n,m,sill=.0):
    """blackened steel, small panes; one vent light that opens. u: middle along the wall"""
    o,ry=FR[side];p=(u,(y0+y1)/2,0) if side=='back' else (o[0],(y0+y1)/2,u);h=y1-y0
    with at(p,(0,ry,0)):
        z=-.12;f=.045
        for s in (-1,1):bar('iron',(s*(w/2-f/2),-h/2,z),(s*(w/2-f/2),h/2,z),(f,.06),IRON);bar('iron',(-w/2+f,s*(h/2-f/2),z),(w/2-f,s*(h/2-f/2),z),(.06,f),IRON)
        for i in range(1,n):x=-w/2+w*i/n;bar('iron',(x,-h/2+f,z),(x,h/2-f,z),(.026,.045),IRON)
        for j in range(1,m):y=-h/2+h*j/m;bar('iron',(-w/2+f,y,z),(w/2-f,y,z),(.045,.026),IRON)
        quad('pane',(-w/2,-h/2,z),(w,0,0),(0,h,0),0xffffff,(0,0,1),'v')
        x=-w/2+w*(n//2)/n;tube('brass',bend([(x,-h/2+h/m*.5,z+.01),(x,-h/2+h/m*.5,z+.045),(x+.004,-h/2+h/m*.5-.10,z+.05)],.01),.005,BRASS,8)
        if sill:box('oakwood',(0,-h/2-.018,-.03+sill/2-.05),(w+.12,.036,sill+.10),HONEY,.006,atlas=True)
@piece
def curtain(side,u,w,y0,y1,x=.075,part=.30,col=0xf2e9d6,mat='sheer'):
    o,ry=FR[side];p=(o[0],0,u)
    with at(p,(0,ry,0)):
        tube('iron',[(-w/2-.16,y1,x),(w/2+.16,y1,x)],.011,IRON,10)
        for s in (-1,1):
            ball('iron',(s*(w/2+.17),y1,x),.022,IRON,10);bar('iron',(s*(w/2+.10),y1,0),(s*(w/2+.10),y1,x),(.012,.012),IRON)
            a,b=s*(w/2+.12),s*(w/2+.12-w*part);nf=9;ph=U(0,6)
            def f(u_,v,a=a,b=b):   # gathered at the top, looser and wider below
                q=u_*nf*2*pi;am=.030*(1-.25*v)+.012*np.sin(u_*7+ph)*(1-v);d=(1-v);return a+(b-a)*(u_+.018*np.sin(q*.5+ph)*d)*(1+.05*d),y0+(y1-.03-y0)*v,x+am*np.sin(q+.7*np.sin(v*3+ph)*d*.6)+.012*d*np.sin(u_*5+ph)
            surf(mat,f,nf*8,14,col,to=(0,0,1),uv=lambda u_,v:(u_*w*part*1.9,v*(y1-y0)))
            for i in range(nf):xx=a+(b-a)*(i+.5)/nf;torus('iron',(xx,y1-.010,x),.018,.0022,IRON,(0,0,pi/2),10,5)
def shell():
    WA,WB=(3.85,6.45,.95,3.95),(1.65,3.45,.62,3.95);HW=(1.55,3.45,3.55,4.95);KW=(.42,1.22,1.50,2.20);MW=(.85,2.35,3.65,4.95)
    TAG.append('floor')
    bx=(MX+.115,BX1);oak=lambda x0,x1,z0,z1,y=0.:quad('oak',(x0,y,z0),(x1-x0,0,0),(0,0,z1-z0),0xffffff,(0,1,0),n=(6,6),uv=lambda u,v:(x0+(x1-x0)*u,-(z0+(z1-z0)*v)))
    oak(0,W,BZ,D);oak(0,bx[0],0,BZ);oak(bx[1],W,0,BZ)
    quad('terrazzo',(bx[0],.004,0),(bx[1]-bx[0],0,0),(0,0,BZ),0xffffff,(0,1,0),n=(3,3))
    oak(MX,W,0,MZ,MY);TAG[-1]='walls'
    wall('x',0,1,-T,W+T,0,MY-.22,[]);wall('x',0,1,-T,MX,MY-.22,H,[HW]);wall('x',0,1,MX,W+T,MY-.22,H,[],('clouds',0xffffff))
    wall('z',0,1,0,D,0,H,[WA,WB]);wall('z',W,-1,0,MZ,0,H,[KW,MW])
    # cut edges: limewashed ply, and the oak cap that runs along the top
    for c,s in (((W/2,H+.02,-T/2),(W+2*T+.05,.04,T+.05)),((-T/2,H+.02,D/2),(T+.05,.04,D)),((W+T/2,H+.02,MZ/2),(T+.05,.04,MZ))):box('oakwood',c,s,WALNUT,.008,atlas=True)
    quad('birch',(-T,-.055,D),(T,0,0),(0,H+.055,0),0xf0dcbc,(0,0,1),n=(1,6));quad('birch',(W,-.055,MZ),(T,0,0),(0,H+.055,0),0xf0dcbc,(0,0,1),n=(1,6))
    # skirting
    def skirt(a,b,y=0,h=.11):
        a,b=np.array(a,float),np.array(b,float);d=b-a;l=np.hypot(*d);n=np.array([-d[1],d[0]])/l;m=(a+b)/2+n*.007;box('paint',(m[0],y+h/2,m[1]),(l,h,.014),MILK,.004,ry=-math.atan2(d[1],d[0]),cell=.2)
    skirt((GX+.03,0),(W,0));skirt((W,0),(W,GZ-.03));skirt((MX,0),(W,0),MY);skirt((W,0),(W,MZ),MY);skirt((0,D),(0,3.56));skirt((0,1.5),(0,1.46)) if 0 else None
    TAG[-1]='mezzanine'
    quad('paint',(MX,MY-.22,0),(W-MX,0,0),(0,0,MZ),MILK,(0,-1,0),n=(4,3))
    for a,b in (((MX,0),(MX,MZ)),((MX,MZ),(W,MZ))):   # the steel that carries it
        p,q=np.array([a[0],MY-.12,a[1]]),np.array([b[0],MY-.12,b[1]])
        for dy,s in ((0,(.012,.20)),(.097,(.09,.012)),(-.097,(.09,.012))):
            x=b[0]==a[0];c=(p+q)/2+[0,dy,0];box('iron',c,(s[0],s[1],MZ+.04) if x else (W-MX+.04,s[1],s[0]),IRON,.002,atlas=False,cell=.3)
    box('oakwood',(MX+.01,MY-.012,(MZ+.93)/2),(.06,.030,MZ-.93+.06),HONEY,.006);box('oakwood',((MX+W)/2,MY-.012,MZ+.01),(W-MX+.06,.030,.06),HONEY,.006)
    for i in range(1,7):x=MX+(W-MX)*i/7;box('oakwood',(x,MY-.27,MZ/2),(.07,.10,MZ-.04),HONEY,.006,cell=.3) if not 4.4<x<6.3 else None
    TAG[-1]='frame'
    for x,z,h in ((MX,MZ,H),(W-.05,MZ+.05,H),(W-.05,D-.05,H),(.06,D-.06,H)):
        for a,b in ((.10,.012),(.012,.10)):box('iron',(x,h/2,z),(a,h,b),IRON,.002,cell=.4)
    for z in (Z1,Z2):
        for dy,s in ((0,(.012,.18)),(.09,(.10,.012)),(-.09,(.10,.012))):box('iron',(W/2,H-.14+dy,z),(W,s[1],s[0]),IRON,.002,cell=.4)
    TAG[-1]='glass wall'
    zs=np.linspace(MZ+.05,D-.05,5);zd=(zs[1],zs[3])
    for y in (.03,2.15,3.8,H-.03):bar('iron',(W,y,zs[0]),(W,y,zs[-1]),(.05,.05),IRON)
    for z in zs[1:-1]:bar('iron',(W,0,z),(W,H,z),(.05,.05),IRON)
    for i in range(4):
        quad('pane',(W,.05,zs[i]),(0,0,zs[i+1]-zs[i]),(0,H-.1,0),0xffffff,(-1,0,0),'v')
        a,b=zs[i]+.05,zs[i+1]-.05
        if i in(1,2):   # two leaves; the lower light of the first is his
            for z in (a,b):bar('iron',(W-.012,.06,z),(W-.012,2.11,z),(.045,.05),IRON)
            for y in (.09,.72,2.08):bar('iron',(W-.012,y,a),(W-.012,y,b),(.05,.045),IRON)
            z=(b-.05) if i==1 else (a+.05);tube('brass',bend([(W-.03,1.02,z),(W-.075,1.02,z),(W-.075,1.02,z+(-.11 if i==1 else .11))],.012),.007,BRASS,10);box('brass',(W-.036,1.02,z),(.006,.16,.034),BRASS,.003)
            if i==1:
                m=(a+b)/2
                for s in (-1,1):bar('oakwood',(W-.02,.13,m+s*.20),(W-.02,.68,m+s*.20),(.045,.035),HONEY)
                for y in (.13,.68):bar('oakwood',(W-.02,y,m-.2),(W-.02,y,m+.2),(.035,.045),HONEY)
                surf('rubber',lambda u,v:(W-.012+.03*(1-v)**2,.15+.515*v,m+(u-.5)*.36),4,6,0x5b5148,to=(-1,0,0))
    window('left',5.15,2.6,.95,3.95,4,4,.14);window('left',2.55,1.8,.62,3.95,3,4,.10);window('back',2.5,1.9,3.55,4.95,3,2);window('right',.82,.80,1.50,2.20,2,1,.12);window('right',1.6,1.5,3.65,4.95,2,2,.12)
    curtain('left',5.15,2.6,.80,4.12,part=.17);curtain('left',2.55,1.8,.50,4.12,part=.18)
    TAG.pop()
@piece
def ground():
    x0,x1,z0,z1=-.62,BALX+.42,-.62,D+.55
    box('oakwood',((x0+x1)/2,-.10,(z0+z1)/2),(x1-x0,.10,z1-z0),0x43372d,.012,atlas=True);box('oakwood',((x0+x1)/2,-.19,(z0+z1)/2),(x1-x0+.10,.08,z1-z0+.10),0x382e26,.020,atlas=True,skip='Y')
    box('oakwood',(W/2,-.026,D/2+.015),(W+.02,.05,D+.03),HONEY,.006,skip='Y',cell=.3)
    quad('ground',(-16,-.23,-16),(44,0,0),(0,0,40),0xd9cfc0,(0,1,0),dens=.06,n=(4,4))
@piece
def stairs():
    A='oakwood';J='wood'
    box(J,(.675,RI/2-.018,1.20),(1.31,RI-.036,.55),WALNUT,.003,atlas=True);box(A,(.685,RI-.018,1.20),(1.35,.036,.60),HONEY,.006,atlas=True);box(J,(.53,RI-.018,.465),(1.02,2*RI-.036,.89),WALNUT,.003,atlas=True);box(A,(.535,2*RI-.018,.47),(1.05,.036,.94),HONEY,.006,atlas=True)
    if 1:
        pass
    for k in range(13):
        x=tx(k);y=tread(k)
        box(A,(x+TR/2-.012,y-.018,.465),(TR+.026,.036,.93),HONEY,.007,cell=.09);box('paint',(x+.008,y-.036-(RI-.036)/2,.45),(.016,RI-.036,.88),MILK,.001,cell=.12)
        # a runner, so that paws hold; a brass rod in every corner
        o=.0105
        def f(u,v,x=x,y=y):
            s=v*(TR+RI);return np.where(s<TR,x+TR-.018-s,x-.026+0*s),np.where(s<TR,y+o-.004*np.clip((s-TR+.03)/.03,0,1)**2,y+o-(s-TR)*1.0-.004),.17+.56*u
        surf('runner',f,6,14,0xffffff,to=(-.6,1,0),uv=lambda u,v:(u*.56,k*(TR+RI)+v*(TR+RI)))
        tube('brass',[(x+.014-.026-.006,y-RI+.020,.13),(x+.014-.026-.006,y-RI+.020,.77)],.0055,BRASS,8) if k else None
    # joinery below
    def up(k,ot):box(J,(tx(k)+(0 if k else .014),ot/2,.45),(.028,ot,.86),WALNUT,.002,cell=.13)
    for k in (0,2,4,6,10,13):up(k,(.30 if k else .30)+RI*k if k else .44)
    bays=((2,4,[.40]),(4,6,[.40,.76]),(10,13,[.80,1.16,1.50,1.84]))
    op={2:.78,4:1.12,6:1.46,10:2.14}
    for a,b in ((0,2),(2,4),(4,6),(6,10),(10,13)):
        for k in range(a,b):
            y0=op.get(a,.06);y1=tread(k)-.036
            if y1-y0>.004:box(J,(tx(k)+TR/2,(y0+y1)/2,.882),(TR-.0005,y1-y0,.022),WALNUT,.0006,cell=.1)
    box(J,((tx(0)+tx(10))/2,.03,.86),(tx(10)-tx(0),.06,.02),0x3a2417,.001)
    for k in (0,1):ball('brass',(tx(k)+TR/2,tread(k)-.13,.905),.013,BRASS,14)
    for a,b,sh in bays:
        x0,x1=tx(a)+.014,tx(b)-.014
        for y in [.07]+sh if a!=10 else sh:box(J,((x0+x1)/2,y-.012,.46),(x1-x0,.024,.84),WALNUT,.002,cell=.12)
        box(J,((x0+x1)/2,op[a]/2+.03,.40),(x1-x0,op[a]-.06,.012),0x6d4128,.001,cell=.14) if a!=10 else box(J,((x0+x1)/2,(op[a]+.8)/2,.40),(x1-x0,op[a]-.8,.012),0x6d4128,.001,cell=.14)
    x0,x1=tx(6)+.014,tx(10)-.014;m=(x0+x1)/2
    for y in (.41,1.115):box(J,(m,y-.013,.45),(x1-x0,.026,.86),WALNUT,.002,cell=.1)
    for s in (-1,1):box(J,(m+s*(x1-x0)/4,.225,.878),((x1-x0)/2-.006,.31,.022),0x84502f,.003,cell=.1);tube('brass',bend([(m+s*(x1-x0)/4-.05,.27,.888),(m+s*(x1-x0)/4-.05,.27,.915),(m+s*(x1-x0)/4+.05,.27,.915),(m+s*(x1-x0)/4+.05,.27,.888)],.010),.0048,BRASS,8)
    # his den: an arch, a lining, a bed that fits the hollow
    x0,x1=tx(10)+.014,tx(13)-.014;m=(x0+x1)/2;w=x1-x0
    a=np.linspace(0,pi,25);R_=.30;arch=[(R_*cos(t),.46+R_*sin(t)) for t in a];top=.776
    P=[];F=[]
    for i,(px,py) in enumerate(arch):t=a[i];qx=np.clip(1.6*cos(t),-1,1)*w/2;qy=top if abs(qx)<w/2-1e-6 or i in (0,) and 0 else np.interp(abs(t-pi/2),[0,pi/2],[top,.46]) if abs(t-pi/2)>.9 else top;P+=[(m+px,py),(m+qx,qy)]
    P=np.array(P);P3=np.stack([P[:,0],P[:,1],np.full(len(P),.889)],1);n=len(arch);F=np.concatenate([[[2*i,2*i+1,2*i+3],[2*i,2*i+3,2*i+2]] for i in range(n-1)]);emit(J,P3,np.tile([0,0,1.],(len(P3),1)),P[:,::1],F,lin(0x84502f))
    for s in (-1,1):box(J,(m+s*(w/2+R_)/2,.25,.882),(w/2-R_,.44,.014),0x84502f,.0006,cell=.1);quad(J,(m+s*R_,.03,.889),(0,0,-.02),(0,.43,0),WALNUT,(-s,0,0),'v',(1,3))
    tube('oakwood',[(m-R_,.03,.892),(m-R_,.46,.892)]+[(m+q[0],q[1],.892) for q in arch[::-1]]+[(m+R_,.03,.892)],.012,HONEY,8,maxl=0)
    quad('tweed',(x0,.034,.05),(w,0,0),(0,0,.80),0x8f6b48,(0,1,0),'v',(5,5));quad(J,(x0,.03,.05),(w,0,0),(0,.75,0),0x6d4128,(0,0,1),'v',(5,5))
    slab('boucle',(m,.10,.47),(w-.05,.12,.72),0xd9c7a8,.045,.02,0xb89a70);cushion('boucle',(m,.20,.14),(w-.12,.15,.17),0xcbb48f,.6)
    # balusters stand 11 cm apart: no nose fits between
    tp=lambda x:np.interp(x,[1.05,tx(12)+TR],[.51,tread(12)+.0])
    for k in range(13):
        for t in (.05,.16):x=tx(k)+t;tube('iron',[(x,tread(k),.905),(x,tp(x)+.86,.905)],.0062,IRON,7,maxl=.25)
    tube('oakwood',spline([(1.0,1.30,.905),(1.10,tp(1.10)+.875,.905),(2.6,tp(2.6)+.875,.905),(4.25,tp(4.25)+.875,.905),(MX,MY+.93,.905)],8),.024,HONEY,14,flat=(1,1.25));box('oakwood',(1.02,.80,.905),(.055,.94,.055),HONEY,.008,cell=.1);ball('oakwood',(1.02,1.30,.905),.036,HONEY,16)
@piece
def railing():
    y=MY
    for (a,b) in (((MX,.905),(MX,MZ)),((MX,MZ),(W-.10,MZ))):
        a,b=np.array(a),np.array(b);l=np.hypot(*(b-a));n=int(l/.112)
        for i in range(n+1):
            q=a+(b-a)*i/n;big=i in (0,n) or i%8==0;tube('iron',[(q[0],y,q[1]),(q[0],y+.92,q[1])],.011 if big else .0062,IRON,8 if big else 7,maxl=.25)
        d=(b-a)/l;m=(a+b)/2;bar('iron',(a[0],y+.07,a[1]),(b[0],y+.07,b[1]),(.018,.018),IRON);tube('oakwood',[(a[0],y+.93,a[1]),(b[0],y+.93,b[1])],.026,HONEY,14,flat=(1.25,1) if abs(d[0])>.5 else (1,1.25))
@piece
def wallbooks():
    Z=.872
    shelfbooks(tx(2)+.02,tx(4)-.02,.071,Z,.31);shelfbooks(tx(2)+.02,tx(4)-.02,.401,Z,.36,fill=.62)
    shelfbooks(tx(4)+.02,tx(6)-.02,.071,Z,.31);shelfbooks(tx(4)+.02,tx(6)-.02,.401,Z,.34);shelfbooks(tx(4)+.02,tx(6)-.02,.761,Z,.34,fill=.55)
    a=tx(6)+.02;b=tx(10)-.02;put('vcr',(a+.23,1.116,.68),0,.92);shelfbooks(a+.48,b,1.116,Z,.32,fill=.85)
    a=tx(10)+.02;b=tx(13)-.02;shelfbooks(a,b,.801,Z,.34,fill=.62);shelfbooks(a+.24,b,1.161,Z,.32);shelfbooks(a,b,1.501,Z,.32,fill=.66);shelfbooks(a+.3,b,1.841,Z,.28)
@piece
def shelfthings():
    put('rocket',(tx(4)-.07,.401,.74),.3,.88);put('jeep',(tx(6)-.14,.761,.76),.5,1.);put('orrery',(tx(13)-.16,.801,.72),.4,.95)
    put('globe',(tx(10)+.14,1.161,.70),.5,.95);put('cube',(tx(13)-.10,1.501,.78),.4,.8);put('jar',(tx(10)+.10,1.841,.76));put('car0',(tx(10)+.23,1.841,.80),1.2);sansevieria((.30,2*RI,.22),1.3,pc=0xd8a13c)
@piece
def television():put('tv',(3.09,.411,.545),0,.88,swap={'crt':'screen:tv'});put('console',(2.72,.0,1.30),.15);[put('pad',(2.78+i*.55,.0135,1.72+i*.10),pi+.3-i*.5) for i in (0,1)]
@piece
def frames():
    """on the stair wall and over the bed: the pictures of the boy who grew up"""
    def fr(n,c,ry=0,k=.62,col=WALNUT):
        s=lib(n)[0]*k
        with at(c,(0,ry,0)):
            put(n,(0,-s[1]/2,.0065+s[2]/2),0,k);w,h=s[0]+.07,s[1]+.07;quad('paper',(-w/2,-h/2,.005),(w,0,0),(0,h,0),MILK,(0,0,1),'v',(3,3))
            for sx in (-1,1):box('wood',(sx*w/2,0,.013),(.022,h+.022,.026),col,.003)
            for sy in (-1,1):box('wood',(0,sy*h/2,.013),(w+.022,.022,.026),col,.003)
    fr('poster_d',(1.15,2.02,0),0,.62);fr('poster_g',(1.86,2.42,0),0,.60,HONEY);fr('poster_h',(2.52,2.78,0),0,.58);fr('poster_i',(3.95,3.98,0),0,.66,HONEY);put('clock',(.50,2.28,.0+.002),0,1.,fine=.05)
    fr('poster_a',(W,1.58,2.54),-pi/2,.33);fr('poster_c',(W,1.90,1.98),-pi/2,.34,HONEY) if 0 else None
    fr('poster_b',(9.75,MY+1.62,0),0,.70);fr('poster_e',(6.80,MY+1.72,0),0,.50)
    fr('poster_f',(0,1.98,3.65),pi/2,.36) if 0 else None
# ---- reading, working, watching ----------------------------------------------------------------
@piece
def windowseat():
    z0,z1=1.56,3.56;m=(z0+z1)/2;d=.74
    box('paint',(d/2,.195,m),(d-.02,.33,z1-z0),SAGE,.004,atlas=True);box('paint',(d/2-.02,.02,m),(d-.06,.04,z1-z0-.02),0x4d5b50,.002);box('oakwood',(d/2+.005,.372,m),(d+.02,.026,z1-z0+.012),HONEY,.006,cell=.12)
    for i in range(3):
        z=z0+(z1-z0)*(i+.5)/3;box('paint',(d-.008,.20,z),(.020,.27,(z1-z0)/3-.022),SAGE2,.004,cell=.1);cyl('brass',(d+.012,.23,z),.011,.014,.022,BRASS,(0,0,-pi/2),14)
    with at((d/2+.005,.435,m),(0,pi/2,0)):slab('boucle',(0,0,0),(z1-z0-.04,.10,d-.03),0xe6dac3,.035,.014,0xc9b792)
    cushion('linen',(.17,.73,1.80),(.50,.15,.48),TERRA,.45,0x8d4028,ry=pi/2+.12,rx=pi/2-.28);cushion('tweed',(.36,.69,2.10),(.40,.13,.40),OCHRE,.45,0x9d6f20,ry=pi/2-.2,rx=pi/2-.42);cushion('linen',(.16,.73,3.34),(.48,.15,.46),SAGE,.45,0x55685a,ry=pi/2-.1,rx=pi/2-.25)
    # a throw he has made his own
    f=lambda u,v:(.10+.70*np.minimum(v,.915)/.915*1.0+.004+.012*np.sin(u*9)*np.minimum(1,v*3),.509+.0055*np.sin(u*23+v*3)*np.sin(v*9+u*4)+.003*np.sin(u*41)-np.where(v>.90,(v-.90)*3.0,0)-.012*np.clip((v-.8)/.1,0,1),2.66+.52*u+.03*np.sin(v*7))
    surf('knit',f,40,34,0xc9853a,to=(0,1,0),uv=lambda u,v:(u*.52,v*.8))
    def g(s):return lambda u,v:(.44+.135*(v-.5)*2*.72,.494+.022*np.sin(u*pi*.55+.12)*(1-.3*u),2.40+s*.125*u)
    for s in (-1,1):surf('page',g(s),8,3,0xf3ead6,to=(0,1,0));surf('bookcloth',lambda u,v,s=s:(.44+.20*(v-.5),.490+0*u,2.40+s*.131*u),1,1,0x2f4a5c,to=(0,1,0))
    for s in (-1,1):   # print, too small to read
        for i in range(13):q=.05+i*.012;surf('ink',lambda u,v,s=s,q=q:(.35+q*1.05+.0022*v,.4965+.022*np.sin((.14+.74*u)*pi*.55+.12)*(1-.3*(.14+.74*u))+.0006,2.40+s*.125*(.14+(.74 if i%5 else .5)*u)),5,1,0x6b625a,to=(0,1,0))
    with at((.58,.488,1.98),(0,.3,0)):
        for i in range(3):box('bookcloth',(0,.014+i*.026,0),(.15,.024,.21),[0x8c3b2a,0xe2d6bb,0x4d6148][i],.002,ry=U(-.2,.2));box('page',(.004,.014+i*.026,0),(.146,.018,.206),0xe9dfc6,0,ry=0) if 0 else None
@piece
def arclamp():
    cyl('iron',(.30,.012,3.73),.14,.145,.024,IRON,seg=36);T=spline([(.30,.02,3.73),(.30,.9,3.73),(.30,1.80,3.68),(.38,2.24,3.56),(.60,2.40,3.22),(.80,2.30,2.98)],10);tube('iron',T,.009,IRON,10);tube('rubber',[(.80,2.30,2.98),(.80,2.18,2.98)],.003,INK,6);cyl('brass',(.80,2.175,2.98),.018,.022,.03,BRASS)
    n=11;P=[(.168*sin(t)+.0035*(i%2),.142*-cos(t)) for i,t in enumerate(np.linspace(.32,pi-.20,n*2))];lathe('lantern',P,0xfff3dd,36,(.80,2.035,2.98),crease=2)
@piece
def desk():
    z0,z1=3.80,6.50;m=5.15;x1=.90;Y=.74
    box('oakwood',((x1+.05)/2,Y-.018,m),(x1-.05,.036,z1-z0),HONEY,.008,atlas=True)
    for z in (z0+.10,z1-.10):
        for x in (.12,x1-.07):bar('iron',(x,0,z),(x,Y-.036,z),(.034,.034),IRON)
        bar('iron',(.12,.03,z),(x1-.07,.03,z),(.034,.034),IRON);bar('iron',(.12,Y-.054,z),(x1-.07,Y-.054,z),(.034,.034),IRON)
    bar('iron',(.12,Y-.054,z0+.1),(.12,Y-.054,z1-.1),(.034,.034),IRON)
    for i in range(3):   # one chest between them, for what they share
        box('paint',(x1-.30,.155+i*.185,m),(.50,.180,.44),SAGE,.004,cell=.12) if i==0 else None
        box('paint',(x1-.045,.135+i*.19,m),(.018,.182,.425),SAGE2,.004,cell=.1);cyl('brass',(x1-.028,.135+i*.19,m),.010,.013,.020,BRASS,(0,0,-pi/2),14)
    box('paint',(x1-.30,.335,m),(.49,.60,.44),SAGE,.004,cell=.12)
@piece
def herside():
    Y=.741;put('pc',(.37,Y,4.50),pi/2,1.,swap={'crt':'screen:draw'});put('keys',(.735,Y,4.50),pi/2+.05)
    with at((.74,Y,4.10),(0,pi/2-.1,0)):
        box('vinyl',(0,.002,0),(.20,.004,.17),0x7d3a2a,.002);S_=lambda u,v:(np.cos(u*2*pi)*.030*np.cos(v*pi/2)**.6,.005+.033*np.sin(v*pi/2),np.sin(u*2*pi)*.052*np.cos(v*pi/2)**.6);surf('abs',S_,24,8,0xe6decb,to=(0,1,0));tube('rubber',spline([(0,.012,-.05),(.01,.006,-.12),(-.06,.006,-.24),(-.05,.006,-.34)],7),.0021,0xcfc6ae,6)
    put('worklamp',(.285,Y,4.02),pi/2-.55)
    with at((.60,Y,4.88),(0,.5,0)):
        for i in range(4):box('bookcloth',(U(-.01,.01),.010+i*.020,0),(.15,.019,.21),pick(CLOTHS),.0015,ry=U(-.15,.15))
        mug((0,.081,0),0xe9e2d2,1.2)
    pencils((.22,Y,4.92))
@piece
def hisside():
    Y=.741;put('bluepc',(.34,Y,5.78),pi/2-.14,.95,swap={'abs':'gel'})
    with at((.34,Y,5.78),(0,pi/2,0),.95):surf('screen:ball',lambda u,v:((u-.5)*.285,.130+.205*v,.160+.014*(1-(2*u-1)**2)*(1-(2*v-1)**2)),12,8,0xffffff,to=(0,0,1),uv=lambda u,v:(u,v))
    box('oakwood',(.70,Y+.012,5.78),(.20,.024,.26),HONEY,.006,cell=.06);box('vinyl',(.70,Y+.026,5.78),(.18,.004,.24),0x3e5f78,.001,cell=.06);tennis((.70,Y+.061,5.78));tube('gelcord',spline([(.62,Y+.008,5.70),(.56,Y+.005,5.60),(.44,Y+.005,5.56)],7),.0026,0x7fb8d8,6)
    # a bowl with something in it, for the difficult parts
    with at((.62,Y,6.18)):lathe('glaze',[(0,.003),(.042,.003),(.050,.010),(.068,.042),(.070,.046),(.066,.046),(.050,.016),(0,.012)],0x3e6f8f,30);[biscuit((U(-.03,.03),.018+i*.006,U(-.03,.03)),U(0,6)) for i in range(6)]
@piece
def deskmiddle():
    Y=.741;put('banker',(.26,Y,5.16),pi/2,1.05,swap={'shade':'greenglass'})
    with at((.62,Y,5.20),(0,pi/2,0)):   # one notebook open for both
        for s in (-1,1):surf('page',lambda u,v,s=s:(s*.15*u,.004+.010*np.sin(u*pi*.6),(v-.5)*.21),6,2,0xf6eedb,to=(0,1,0))
        for i in range(7):surf('ink',lambda u,v,i=i:(-.13+.10*(.9 if i%3 else .6)*u,.0135-.003*u,-.08+.024*i+.0016*v),3,1,0x5a5a68,to=(0,1,0))
        paw=[(0,.012,.030,.024),(-.030,-.018,.010,.014),(-.010,-.034,.010,.014),(.014,-.034,.010,.014),(.033,-.016,.010,.014)]
        for (a,b,w,h) in paw:surf('ink',lambda u,v,a=a,b=b,w=w,h=h:(.075+a+w*v*np.cos(u*2*pi),.0148+0*u,b+h*v*np.sin(u*2*pi)),12,1,0x7b4a33,to=(0,1,0))
    pencil((.55,Y+.018,5.02),0xd8a13c,.6)
@piece
def deskseats():
    stool((1.27,0,4.50),RUST)
    # his place: 30 cm up, a step on the way
    box('oakwood',(1.24,.135,5.80),(.56,.27,.62),HONEY,.010,atlas=True);box('oakwood',(1.62,.07,5.80),(.22,.14,.50),HONEY,.010,cell=.1);slab('tweed',(1.24,.30,5.80),(.54,.06,.60),0x5f7a86,.022,.012,0x3f5560);slab('tweed',(1.62,.150,5.80),(.20,.022,.47),0x5f7a86,.008,.003)
    put('bin',(.42,0,4.02),0,.95,tint={'steel':0x3a3a3a})
@piece
def sofa():
    C=0xdccdb2;cx,cz=3.24,3.92;w,d=1.94,.94
    for sx in (-1,1):
        for sz in (-1,1):cyl('oakwood',(cx+sx*(w/2-.12),.06,cz+sz*(d/2-.10)),.020,.014,.12,WALNUT,seg=16)
    slab('sofacloth',(cx,.21,cz),(w,.18,d),C,.03,.0,None,.09);slab('sofacloth',(cx,.46,cz+d/2-.12),(w,.42,.22),C,.07,.004,0xb8a480,.08)
    for s in (-1,1):slab('sofacloth',(cx+s*(w/2-.10),.41,cz-.02),(.20,.30,d-.06),C,.07,.004,0xb8a480,.08)
    for s in (-1,1):slab('sofacloth',(cx+s*.385,.365,cz-.13),(.755,.16,.66),C,.05,.022,0xb8a480,.06)
    for s in (-1,1):cushion('sofacloth',(cx+s*.38,.60,cz+.20),(.74,.20,.40),C,.38,0xb8a480,rx=pi/2+.16,n=(56,20))
    cushion('linen',(cx-.62,.665,cz-.08),(.42,.14,.42),RUST,.45,0x6e2a1a,ry=.35,rx=pi/2+.35);cushion('tweed',(cx+.60,.65,cz-.07),(.40,.14,.40),0x47636b,.45,0x2f444b,ry=-.45,rx=pi/2+.45)
    # a blanket over the back
    q=lambda v:np.interp(v,[0,.30,.40,.46,1],[0,1,2,3,4])
    def f(u,v):
        s=v*1.15;b=cz+d/2;yT=.682;z=np.where(s<.46,b-.255+0*s,np.where(s<.70,b-.255+(s-.46)/.24*.27,b+.016+0*s));y=np.where(s<.46,yT-(.46-s)*.12,np.where(s<.70,yT+.004*np.sin((s-.46)/.24*pi),yT-(s-.70)*.98))
        w_=.018*np.sin(u*21+s*2)*np.abs(np.sin(s*2.2+1));return cx+.18+.62*(u-.5)+.02*np.sin(s*5),y+.008+np.where((s>.44)&(s<.72),w_*.3,0),z+np.where(s>=.70,np.abs(w_)+.004,-np.abs(w_)*.6-.004)
    surf('knit',f,44,40,0x7d9180,to=(0,1,.2),uv=lambda u,v:(u*.62,v*1.15))
    # his way up
    box('oakwood',(cx+w/2+.20,.11,cz-.12),(.34,.22,.46),HONEY,.010,cell=.1);slab('tweed',(cx+w/2+.20,.233,cz-.12),(.32,.03,.44),0x8f6b48,.010,.004)
@piece
def livingrug():
    cx,cz,w,d=3.20,2.42,2.7,1.95
    surf('carpet',lambda u,v:(cx+(u-.5)*w,.011+.0012*np.sin(u*23)*np.sin(v*17),cz+(v-.5)*d),30,20,0xffffff,kind='a',size=(w,d),to=(0,1,0),uv=lambda u,v:(u*w,-v*d))
    for s in (-1,1):
        quad('carpet',(cx-w/2,.0,cz+s*d/2),(w,0,0),(0,.011,0),0x805040,(0,0,s),'v',(20,1))
        for i in range(140):z=cz-d/2+d*(i+.5)/140;x=cx+s*w/2;tube('fringe',[(x,.007,z),(x+s*.022,.005,z+U(-.003,.003)),(x+s*.05,.002,z+U(-.008,.008))],[.0026,.0016],0xd9c7a0,4,False,0)
@piece
def coffeetable():
    cx,cz=3.20,2.30;a=np.linspace(0,2*pi,49)[:-1];q=lambda k,y:[(cx+.52*k*np.sign(cos(t))*abs(cos(t))**.8,y,cz+.29*k*np.sign(sin(t))*abs(sin(t))**.8) for t in a]
    loft('wood',[q(.965,.325),q(.995,.332),q(1,.345),q(.995,.357),q(.98,.36)],WALNUT,(True,False));K.surf('wood',lambda u,v:(cx+.52*.98*v*np.sign(np.cos(u*2*pi))*np.abs(np.cos(u*2*pi))**.8,.36+0*u,cz+.29*.98*v*np.sign(np.sin(u*2*pi))*np.abs(np.sin(u*2*pi))**.8),48,8,WALNUT,to=(0,1,0),uv=lambda u,v:(.29*v*np.sin(u*2*pi),.52*v*np.cos(u*2*pi)),kind='v')
    for sx in (-1,1):
        for sz in (-1,1):tube('wood',[(cx+sx*.30,.33,cz+sz*.15),(cx+sx*.40,0,cz+sz*.21)],[.018,.011],WALNUT,12)
    with at((cx-.24,.36,cz-.02),(0,.25,0)):
        for i,(w,h,c) in enumerate(((.30,.22,0x31465f),(.27,.20,0xe2d6bb),(.24,.17,0xa85a3a))):box('bookcloth',(U(-.01,.01),.011+i*.021,0),(w,.020,h),c,.0015,ry=U(-.1,.1))
        put('jeep2',(0,.063,0),.8,.9)
    mug((cx+.20,.36,cz+.12),0xb8593a,.7);mug((cx+.34,.36,cz-.06),0x3e6f8f,2.4);put('lcd',(cx+.06,.36,cz-.13),.5)
@piece
def console_table():
    cx,cz=3.24,4.62;w,d,h=1.60,.28,.66
    box('wood',(cx,h-.014,cz),(w,.028,d),WALNUT,.006,atlas=True);box('wood',(cx,.20,cz),(w-.06,.020,d-.03),WALNUT,.004,cell=.12)
    for sx in (-1,1):
        for sz in (-1,1):bar('wood',(cx+sx*(w/2-.03),0,cz+sz*(d/2-.03)),(cx+sx*(w/2-.03),h-.028,cz+sz*(d/2-.03)),(.030,.030),WALNUT)
    put('boombox',(cx-.28,h,cz),0,.92);put('nightlamp',(cx+.55,h+.215,cz),0,.50);lathe('glaze',[(0,.002),(.052,.002),(.060,.010),(.070,.07),(.045,.15),(.018,.19),(.014,.215),(0,.215)],0x3f6d62,32,(cx+.55,h,cz));tube('brass',[(cx+.55,h+.2,cz),(cx+.55,h+.33,cz)],.004,BRASS,8);ball('lit',(cx+.55,h+.29,cz),.022,0xfff0d0,12)
    pothos((cx-.70,h,cz+.02),1.,5,.50,CREAM,0,2.4);put('train',(0,0,0)) if 0 else None
    for x,n in ((cx-.5,.5),(cx+.15,.9)):shelfbooks(x,min(x+.5,cx+.40),.21,cz+.115,.30,fill=n)
    basket((cx+.52,.21,cz),.11,.15)
# ---- little things ------------------------------------------------------------------------------
def mug(p,c,yaw=0,k=1):
    with at(p,(0,yaw,0),k):lathe('glaze',[(0,.001),(.030,.001),(.032,.004),(.0335,.010),(.0405,.030),(.0410,.088),(.0400,.0925),(.0375,.0905),(.0372,.034),(.028,.010),(0,.009)],c,36);cyl('coffee',(0,.070,0),.0368,.0368,.0006,0x2a160c,seg=28);tube('glaze',spline([(.040,.074,0),(.056,.076,0),(.066,.060,0),(.062,.036,0),(.040,.026,0)],7),.0052,c,10,True,None,(.75,1.35))
def pencil(p,c,yaw):
    with at(p,(0,yaw,0)):tube('polish',[(-.07,.0036,0),(.06,.0036,0)],.0036,c,6,maxl=0);lathe('oakwood',[(.0036,0),(.0008,.014)],BIRCH,6,(.06,.0036,0),(0,0,-pi/2));cyl('rubber',(-.075,.0036,0),.0035,.0035,.010,0xd98a8a,(0,0,pi/2),10)
def pencils(p):
    with at(p):
        lathe('clay',[(0,.002),(.036,.002),(.038,.10),(.035,.10),(.034,.01),(0,.01)],0x7b8a6b,28)
        for i in range(8):a=i*2.4;t=(U(-.16,.16),0,U(-.16,.16));tube('polish',[(sin(a)*.012,.012,cos(a)*.012),(sin(a)*.026,U(.15,.19),cos(a)*.026)],.0036,pick([OCHRE,RUST,0x31465f,SAGE,0x2a2a2a]),6)
def tennis(p,k=1.):
    ball('felt',p,.0335*k,0xd2dd3f,24);t=np.linspace(0,2*pi,65);b=.44;P=np.stack([np.cos(t)*(1-b)+b*np.cos(3*t),np.sin(t)*(1-b)-b*np.sin(3*t),2*sqrt(b*(1-b))*np.sin(2*t)],1);tube('paper',np.array(p)+P*.0337*k,.0011*k,0xf6f3e6,5,False,0,None,True)
def biscuit(p,yaw,k=1.):
    with at(p,(U(-.3,.3),yaw,U(-.3,.3)),k):
        box('biscuit',(0,0,0),(.030,.008,.010),0xc4894a,.003,cell=1)
        for s in (-1,1):
            for t in (-1,1):ball('biscuit',(s*.016,0,t*.0055),(.0075,.0045,.0075),0xc4894a,8)
def basket(p,R_,h,c=0xc9a063):
    n=int(h/.014)
    for i in range(n):
        k=R_*(.86+.14*sin(i/n*pi*.8+.3));a=np.linspace(0,2*pi,61);w=.0035*np.where((np.arange(61)//2+i)%2,1,-1);tube('cane',np.stack([(k+w)*np.cos(a)+p[0],a*0+p[1]+.007+i*.014,(k+w)*np.sin(a)+p[2]],1),.0072,mixc(c,0x8a5f30,U(0,.35)),5,False,0,None,True)
    cyl('cane',(p[0],p[1]+.006,p[2]),R_*.86,R_*.86,.008,c,seg=30)
def bulb(p,s=.02):ball('lit',p,s,0xfff0d0,12)
def stool(p,c):
    """hers have no backs: the hair needs to hang"""
    with at(p):
        R_=.178;lathe('wood',[(0,.418),(R_-.03,.418),(R_-.004,.424),(R_,.434),(R_-.003,.444),(R_-.02,.449),(0,.445)],0xb5622a,48)
        for i in range(4):a=pi/4+i*pi/2;tube('nickel',bend([(sin(a)*.07,.410,cos(a)*.07),(sin(a)*.135,.410,cos(a)*.135),(sin(a)*.205,.012,cos(a)*.205)],.03),.0105,CHROMEC,14);cyl('rubber',(sin(a)*.206,.010,cos(a)*.206),.014,.015,.020,INK,seg=18)
        torus('nickel',(0,.165,0),.174,.0075,CHROMEC,(0,0,0),56,12)
        lathe('tweed',[(0,.446),(.140,.446),(.155,.455),(.158,.466),(.150,.479),(.110,.488),(.030,.486),(0,.482)],c,48);torus('tweed',(0,.466,0),.158,.0035,mixc(c,0x2a1d16,.3),(0,0,0),56,8);ball('tweed',(0,.4835,0),(.010,.004,.010),mixc(c,0x2a1d16,.3),14)
def pendant(x,z,y,rad=.19,col=IRON,inner=0xf4ead6):
    tube('rubber',[(x,H-.24,z),(x,y+rad*.72,z)],.0032,INK,6,maxl=.4);cyl('brass',(x,y+rad*.74,z),.016,.024,.05,BRASS,seg=20)
    P=[(rad*cos(t)*1.0,rad*.70*sin(t)) for t in np.linspace(0,pi/2-.10,13)];lathe('enamel',P,col,44,(x,y,z),crease=-1);lathe('enamelin',[(q[0]*.985,q[1]*.98) for q in P][::-1],inner,44,(x,y,z),crease=-1);torus('enamel',(x,y,z),rad*.993,.003,col,seg=44,sub=6);ball('lit',(x,y+rad*.26,z),rad*.19,0xfff0d0,16)
@piece
def dinner():
    cx,cz=7.35,Z2;w,d,h=1.25,.80,.72
    box('oakwood',(cx,h-.016,cz),(w,.032,d),HONEY,.010,atlas=True)
    for sx in (-1,1):
        for sz in (-1,1):tube('oakwood',[(cx+sx*(w/2-.09),h-.03,cz+sz*(d/2-.08)),(cx+sx*(w/2-.05),0,cz+sz*(d/2-.05))],[.024,.015],HONEY,14)
        bar('oakwood',(cx+sx*(w/2-.10),h-.065,cz-d/2+.08),(cx+sx*(w/2-.10),h-.065,cz+d/2-.08),(.07,.020),HONEY)
    for sz in (-1,1):bar('oakwood',(cx-w/2+.10,h-.065,cz+sz*(d/2-.08)),(cx+w/2-.10,h-.065,cz+sz*(d/2-.08)),(.020,.07),HONEY)
    stool((cx-w/2-.20,0,cz),SAGE)
    # and a bench on his side
    x=cx+w/2+.19;box('oakwood',(x,.285,cz),(.42,.030,.58),HONEY,.008,cell=.1);[box('oakwood',(x,.135,cz+s*.24),(.36,.27,.028),HONEY,.005,cell=.1) for s in (-1,1)];slab('tweed',(x,.322,cz),(.40,.045,.56),0x5f7a86,.016,.010,0x3f5560)
    plate=lambda p,c,k=1.:lathe('glaze',[(0,.003),(.055,.003),(.060,.001),(.064,.004),(.100,.014),(.112,.018),(.110,.021),(.095,.016),(.062,.008),(0,.007)],c,48,p,(0,0,0),(k,k,k))
    for s,c in ((-1,0xf2ead9),(1,0x3e6f8f)):
        p=(cx+s*.42,h,cz);surf('linen',lambda u,v,p=p:(p[0]+(u-.5)*.34,h+.0022,p[2]+(v-.5)*.44),8,8,0xcdb58e if s<0 else 0xa9b7a4,to=(0,1,0));plate((p[0],h+.002,p[2]),c)
    lathe('glaze',[(0,.010),(.044,.010),(.052,.018),(.074,.052),(.078,.056),(.073,.056),(.050,.024),(0,.020)],0xf2ead9,36,(cx-.42,h+.002,cz));cyl('soup',(cx-.42,h+.044,cz),.062,.062,.002,0xc96a28,seg=28)
    lathe('glaze',[(0,.010),(.056,.010),(.066,.016),(.080,.050),(.082,.054),(.076,.054),(.062,.022),(0,.018)],0x3e6f8f,36,(cx+.42,h+.002,cz));[biscuit((cx+.42+U(-.045,.045),h+.030+U(0,.018),cz+U(-.045,.045)),U(0,6),.8) for _ in range(22)]
    tube('steel',spline([(cx-.27,h+.004,cz+.09),(cx-.268,h+.008,cz+.0),(cx-.268,h+.005,cz-.05)],6),[.0045,.003,.003],STEELC,8,flat=(1.4,.6));ball('steel',(cx-.268,h+.006,cz-.075),(.017,.004,.026),STEELC,14)
    mug((cx-.26,h,cz-.20),0xe9e2d2,1.)
    # flowers from the balcony in a stoneware jug
    v=(cx+.02,h,cz-.05);lathe('glaze',[(0,.002),(.045,.002),(.058,.030),(.060,.075),(.040,.125),(.034,.150),(.040,.165),(.036,.165),(.030,.150),(0,.14)],0xe7d9bd,36,v);[flower(n,(v[0]+U(-.012,.012),h+.02,v[2]+U(-.012,.012)),i*1.3,k) for i,(n,k) in enumerate((('cosmos0',.40),('cosmos1',.44),('daisy0',.46),('daisy2',.50),('daisy1',.44),('cornflower0',.50),('cornflower1',.46),('buttercup0',.48),('lace0',.40),('poppy0',.42),('delphinium0',.30)))]
    pendant(cx,cz,1.62,.24,0x2c3a33)
# ---- kitchen --------------------------------------------------------------------------------------
@piece
def kitchen():
    with at((15.895,0,0),np.diag([-1.,1,1])):_kitchen()
def _kitchen():
    W=9.60;Y=.86;x0,x1=8.46,W-.01;d=.60;zr=1.975
    def front(o,ry,w,h,kind='door'):
        with at(o,(0,ry,0)):   # frame and panel, a brass knob
            box('paint',(0,h/2,.008),(w-.005,h-.005,.018),SAGE,.003,cell=.12)
            for s in (-1,1):box('paint',(s*(w/2-.030),h/2,.020),(.055,h-.008,.010),SAGE2,.002,cell=.14)
            for y in (.028,h-.028):box('paint',(0,y,.020),(w-.115,.050,.010),SAGE2,.002,cell=.14)
            ball('brass',(0 if kind!='door' else w/2-.05,h/2 if kind!='door' else h-.10,.044),.013,BRASS,14);cyl('brass',(0 if kind!='door' else w/2-.05,h/2 if kind!='door' else h-.10,.03),.006,.008,.014,BRASS,(pi/2,0,0),12)
    box('paint',((8.995+x1)/2,(Y-.03+.08)/2,d/2-.01),(x1-8.995,Y-.11,d-.04),SAGE,.003,cell=.2);box('paint',(x1-d/2+.01,(Y-.03+.08)/2,(d+zr)/2),(d-.04,Y-.11,zr-d),SAGE,.003,atlas=True)
    box('paint',((8.995+x1)/2,.04,d/2-.05),(x1-8.995,.08,d-.10),0x39443c,.001,cell=.3);box('paint',(x1-d/2+.05,.04,(d+zr)/2),(d-.10,.08,zr-d-.04),0x39443c,.001,cell=.3)
    # butcher-block top, one L
    box('oakwood',((x0+x1)/2,Y-.018,d/2+.01),(x1-x0,.036,d+.02),HONEY,.007,atlas=True)
    sz=(.94,1.52);sx=(x1-.50,x1-.12)
    for a,b,c,e in ((x1-d-.02,x1,d+.02,sz[0]),(x1-d-.02,x1,sz[1],zr+.02),(x1-d-.02,sx[0],*sz),(sx[1],x1,*sz)):box('oakwood',((a+b)/2,Y-.018,(c+e)/2),(b-a,.036,e-c),HONEY,.004,atlas=True)
    # Belfast sink under the window
    m=((sx[0]+sx[1])/2,(sz[0]+sz[1])/2);w,l=sx[1]-sx[0]+.03,sz[1]-sz[0]+.03;R4=lambda k,y,ins:[(m[0]+a,y,m[1]+b) for a,b in rrect(w-2*ins,l-2*ins,.05,5)]
    loft('ceramic',[R4(1,Y+.004,0),R4(1,Y+.010,.006),R4(1,Y+.008,.018),R4(1,Y-.02,.024),R4(1,Y-.17,.030),R4(1,Y-.195,.050),R4(1,Y-.20,.09)],0xf4f1ea,(False,True));cyl('chrome',(m[0],Y-.197,m[1]),.022,.022,.004,CHROMEC,seg=20)
    tube('brass',bend([(x1-.075,Y,m[1]),(x1-.075,Y+.26,m[1]),(x1-.26,Y+.26,m[1]),(x1-.26,Y+.20,m[1])],.07,8),.011,BRASS,14);[lathe('brass',[(0,0),(.022,0),(.022,.006),(.010,.012),(.009,.045),(.017,.050),(.017,.058),(0,.060)],BRASS,20,(x1-.075,Y,m[1]+s*.10)) for s in (-1,1)]
    # fronts
    sx0=8.47;
    for i,(z,w,k) in enumerate(((.785,.29,'door'),(1.23,.58,'door'),(1.75,.44,'drawer'))):
        if k=='drawer':[front((x1-d+.03,.09+j*.24,z),-pi/2,w,.235,'drawer') for j in range(3)]
        else:front((x1-d+.03,.09,z),-pi/2,w,Y-.14)
    # range: enamel, two knobs too many
    sx1=8.99;m=(sx0+sx1)/2;w=sx1-sx0
    box('enamel',(m,.436,d/2+.012),(w,.772,d),0xf0e8d6,.012,cell=.12);box('ebony',(m,Y+.002,d/2+.012),(w,.014,d-.01),0x161616,.004,cell=.12);box('enamel',(m,.34,d+.020),(w-.06,.40,.022),0xf0e8d6,.008,cell=.1);box('oven',(m,.35,d+.032),(w-.18,.22,.004),0x0c0b0a,.002,cell=.1);tube('chrome',bend([(m-w/2+.08,.57,d+.025),(m-w/2+.08,.57,d+.065),(m+w/2-.08,.57,d+.065),(m+w/2-.08,.57,d+.025)],.012),.0075,CHROMEC,12)
    for i in range(4):cyl('bakelite',(m-w/2+.10+i*.105,.71,d+.028),.016,.019,.026,0x26241f,(pi/2,0,0),20)
    for sx_ in (-1,1):
        for z in (.17,.44):torus('iron',(m+sx_*.13,Y+.016,z),.066,.005,IRON,seg=28,sub=6);[bar('iron',(m+sx_*.13+cos(a)*.025,Y+.022,z+sin(a)*.025),(m+sx_*.13+cos(a)*.085,Y+.022,z+sin(a)*.085),(.008,.010),IRON) for a in (0,pi/2,pi,3*pi/2)]
    # kettle, pot
    with at((m-.13,Y+.026,.17)):lathe('enamel',[(0,.002),(.080,.002),(.088,.012),(.090,.05),(.070,.10),(.036,.122),(.034,.128),(0,.134)],RUST,36);ball('bakelite',(0,.142,0),.012,INK);tube('enamel',spline([(.075,.05,0),(.115,.085,0),(.128,.118,0)],7),[.018,.011],RUST,12);tube('bakelite',spline([(-.062,.105,0),(-.055,.185,0),(0,.215,0),(.055,.185,0),(.062,.105,0)],8),.0075,INK,10)
    with at((m+.13,Y+.026,.44)):lathe('copper',[(0,.001),(.082,.001),(.088,.006),(.088,.095),(.091,.098),(.086,.098),(.084,.008),(0,.007)],0xc4754a,40);cyl('soup',(0,.070,0),.084,.084,.002,0xb85a24,seg=30);tube('oakwood',[(.0,.075,0),(.07,.17,.05)],.0055,BIRCH,8);[tube('brass',bend([(s*.086,.075,-.022),(s*.112,.075,-.022),(s*.112,.075,.022),(s*.086,.075,.022)],.01),.004,BRASS,8) for s in (-1,1)]
    # tiles behind, each a little out of true
    for j in range(5):
        for i in range(11):
            x=x0+.05+i*.1;y=Y+.055+j*.1
            box('tile',(x,y,.006),(.097,.097,.012),mixc(0xf3ecdd,0xe4d8c2,U(0,1)),.003,rx=U(-.012,.012),ry=U(-.012,.012),cell=1,skip='z')
    for i in range(20):
        z=d*0+.05+i*.1
        if 1:[box('tile',(W-.006,Y+.055+j*.1,z),(.012,.097,.097),mixc(0xf3ecdd,0xe4d8c2,U(0,1)),.003,ry=U(-.012,.012),cell=1,skip='X') for j in range(5)]
        else:[box('tile',(W-.006,Y+.055+j*.1,z),(.012,.097,.097),mixc(0xf3ecdd,0xe4d8c2,U(0,1)),.003,cell=1,skip='X') for j in range(2)]
    # hood and shelf
    q=lambda w_,d_,y:[(m+a,y,.02+d_/2+b) for a,b in rrect(w_,d_,.02,3)];loft('enamel',[q(.53,.42,1.54),q(.53,.42,1.59),q(.26,.24,1.86),q(.22,.22,2.5)],0xf0e8d6,(True,False));loft('brass',[q(.536,.426,1.555),q(.536,.426,1.575)],BRASS,(False,False));bulb((m,1.535,.22),.022)
    for (a,b) in ((9.06,W-.02),):
        for y in (1.50,1.84):
            box('oakwood',((a+b)/2,y,.115),(b-a,.026,.21),HONEY,.005,cell=.09);[bar('iron',(xx,y-.10,.02),(xx,y-.013,.20),(.010,.016),IRON) for xx in (a+.06,b-.06)]
    for i in range(4):with_jar((9.12+i*.118,1.513,.11),[0xc9a063,0x7a4a2e,0xe9dcc0,0xa03a22][i],[.12,.15,.11,.14][i])
    for i in range(3):lathe('glaze',[(0,.002),(.040,.002),(.062,.045),(.066,.050),(.062,.050),(.040,.010),(0,.008)],[0x3e6f8f,0xf2ead9,0xd8a13c][i],30,(9.18,1.853+i*.022,.115))
    pothos((9.44,1.853,.115),.9,6,.45,0x8aa39a,.2,2.4)
    # a long shelf over the sink
    box('oakwood',(W-.11,1.50,1.34),(.21,.026,1.18),HONEY,.005,cell=.09);[bar('iron',(W-.02,1.40,z),(W-.20,1.487,z),(.016,.010),IRON) for z in (.84,1.84)]
    for i in range(6):lathe('glaze',[(0,.003),(.055,.003),(.060,.001),(.064,.004),(.100,.014),(.112,.018),(.110,.021),(.095,.016),(.062,.008),(0,.007)],[0xf2ead9,0xf2ead9,0x3e6f8f,0xf2ead9,0x3e6f8f,0xf2ead9][i],40,(W-.12,1.513+i*.010,.93))
    for i in range(2):mug((W-.11,1.513,1.13+i*.12),[0xd8a13c,0x8aa39a][i],1.2+i)
    fern((W-.11,1.513,1.72),.55,14,0xb8593a);with_jar((W-.11,1.513,1.42),0xc9a063,.17);with_jar((W-.11,1.513,1.53),0xa03a22,.12)
    for i in range(3):z=1.02+i*.17;tube('iron',[(W-.012,1.36,z),(W-.05,1.36,z),(W-.05,1.38,z)],.004,IRON,6);[tube('steel',[(W-.05,1.355,z),(W-.05,1.20,z)],.004,STEELC,8),ball('steel',(W-.05,1.165,z),(.010,.038,.028),STEELC,14)]
    # on the top
    with at((9.28,Y,.30),(0,-.5,0)):box('oakwood',(0,.012,0),(.36,.024,.24),WALNUT,.008,cell=.08);loaf((-.05,.024,.0));[lathe('veg',[(0,-.028),(.020,-.024),(.030,0),(.022,.022),(.004,.026),(0,.022)],0xc23a20,20,(.10+.045*(i%2),.052,-.05+.055*i),(0,0,0)) for i in range(3)]
    with at((9.27,Y,1.74)):lathe('glaze',[(0,.004),(.07,.004),(.09,.018),(.135,.070),(.138,.075),(.130,.074),(.085,.028),(0,.020)],0xf2ead9,40);[ball('fruit',(cos(i*1.35)*.055*(i<5),.066+.05*(i>4),sin(i*1.35)*.055*(i<5)),U(.034,.038),[0xd9702a,0xc23a20,0xd9a02a,0x9cae3a,0xd9702a,0xc23a20][i],18) for i in range(6)]
    with at((x1-.09,Y,1.60)):lathe('gelsoap',[(0,.002),(.028,.002),(.030,.01),(.030,.10),(.012,.12),(.012,.14),(0,.14)],0x9cb86a,22);tube('bakelite',[(0,.14,0),(0,.165,0),(-.04,.165,0)],.004,INK,8)
    # tea towel on the rail of the range
    surf('terry',lambda u,v:(m-.02+(u-.5)*.17,.575-.27*v+.006*np.sin(u*9),d+.075+.005*np.sin(u*12)*v),16,10,0xd8a13c,to=(0,0,1),uv=lambda u,v:(u*.17,v*.27));surf('terry',lambda u,v:(m-.02+(u-.5)*.17,.575-.20*v,d+.055+.004*np.sin(u*12)*v),16,8,0xd8a13c,to=(0,0,-1),uv=lambda u,v:(u*.17,v*.2))
def with_jar(p,c,h):
    with at(p):lathe('glass',[(0,.002),(.040,.002),(.044,.008),(.044,h),(.038,h+.008),(.036,h+.008),(.0415,h-.004),(.0415,.008),(0,.006)],0xffffff,30);lathe('grain',[(0,.008),(.040,.010),(.040,h*.72),(.02,h*.76),(0,h*.76)],c,24);cyl('cork',(0,h+.016,0),.038,.036,.022,0xc69a62,seg=26)
def loaf(p):
    f=lambda u,v:(np.cos(u*2*pi)*.10*np.cos((v-.5)*pi)**.5,np.maximum(0,.030+np.sin((v-.5)*pi)*.046+.004*np.sin(u*2*pi*3)*np.cos((v-.5)*pi)),np.sin(u*2*pi)*.052*np.cos((v-.5)*pi)**.5)
    with at(p,(0,.3,0)):surf('crust',f,40,16,0xb87333)
@piece
def fridge():
    x,z,w,h,d=7.717,.02,.545,1.62,.62;C=0xc6d6c4
    q=lambda y,ins:[(x+a,y,z+d/2+b) for a,b in rrect(w-2*ins,d-2*ins,.07,5)]
    loft('enamel',[q(.07,0)]+[q(y,0) for y in np.linspace(.08,h-.10,14)]+[q(h-.10+.10*sin(t),.10*(1-cos(t))) for t in np.linspace(.2,pi/2,7)],C,(True,True))
    for y0,y1 in ((.10,1.02),(1.04,1.50)):
        q2=lambda k,e:[(x+a,(y0+y1)/2+b,z+d+k) for a,b in rrect(w-.03-2*e,y1-y0-2*e,.05,5)];loft('enamel',[q2(-.01,0),q2(.030,0),q2(.040,.006),q2(.044,.018)],C,(False,True))
        yy=(y1-.10) if y1<1.2 else (y0+.10);tube('chrome',bend([(x-w/2+.07,yy-.07,z+d+.04),(x-w/2+.07,yy-.07,z+d+.085),(x-w/2+.07,yy+.07,z+d+.085),(x-w/2+.07,yy+.07,z+d+.04)],.02),.009,CHROMEC,14)
    for sx in (-1,1):cyl('rubber',(x+sx*.22,.035,z+d-.08),.02,.02,.07,INK)
    for (a,b,c,t) in ((.05,1.30,0xd9a02a,.1),(-.06,1.22,0xc23a20,-.2),(.12,1.16,0x3e6f8f,.3)):box('polish',(x+a,b,z+d+.048),(.028,.028,.007),c,.003,rz=t)
    box('paper',(x+.05,1.21,z+d+.0455),(.10,.13,.0008),MILK,0,rz=.05,cell=.05);basket((x,h,z+.32),.17,.17)
@piece
def bowls():
    x,z=9.75,3.34;box('oakwood',(x,.20,z),(.52,.028,.25),HONEY,.010,cell=.08);[box('oakwood',(x+s*.23,.095,z),(.026,.19,.22),HONEY,.005,cell=.08) for s in (-1,1)]
    for s in (-1,1):
        lathe('steel',[(0,.216),(.098,.216),(.112,.222),(.110,.262),(.106,.274),(.101,.272),(.098,.232),(.090,.224),(0,.223)],STEELC,44,(x+s*.125,0,z))
    cyl('water',(x+.125,.255,z),.099,.098,.002,0xe8f2f2,seg=36);[biscuit((x-.125+U(-.055,.055),.236+U(0,.024),z+U(-.055,.055)),U(0,6),.9) for _ in range(34)]
    box('cork',(x,.003,z+.02),(.66,.006,.40),0xb98a58,.002,cell=.1)
# ---- the glass room for two players ------------------------------------------------------------------
def screenwall(x0,x1,dx,z=GZ,col=0xe9b9b4,slide=1):
    """steel and glass, boarded below, one leaf that slides"""
    hh=MY-.22
    for a,b in ((x0,dx[0]),(dx[1],x1)):
        if b-a<.03:continue
        box('paint',((a+b)/2,.45,z),(b-a-.02,.90,.030),col,.003,cell=.14)
        for y in (.03,.92,hh-.03):bar('iron',(a,y,z),(b,y,z),(.045,.045),IRON)
        for x in (a+.02,b-.02,*([(a+b)/2] if b-a>.7 else [])):bar('iron',(x,.0,z),(x,hh,z),(.035,.045),IRON)
        quad('pane',(a,.94,z),(b-a,0,0),(0,hh-.97,0),0xffffff,(0,0,1),'v')
    bar('iron',(dx[0],2.06,z),(dx[1],2.06,z),(.045,.045),IRON);quad('pane',(dx[0],2.08,z),(dx[1]-dx[0],0,0),(0,hh-2.1,0),0xffffff,(0,0,1),'v')
    w=dx[1]-dx[0];a,b=(dx[1]-.03,dx[1]+w-.03) if slide>0 else (dx[0]-w+.03,dx[0]+.03);bar('iron',(min(a,dx[0]),2.12,z+.05),(max(b,dx[1]),2.12,z+.05),(.02,.035),IRON)
    for x in (a,b):bar('iron',(x,.03,z+.055),(x,2.09,z+.055),(.04,.03),IRON)
    for y in (.04,.92,2.07):bar('iron',(a,y,z+.055),(b,y,z+.055),(.03,.04),IRON)
    box('paint',((a+b)/2,.48,z+.055),(b-a-.03,.84,.018),col,.003,cell=.14);quad('pane',(a,.94,z+.055),(b-a,0,0),(0,1.12,0),0xffffff,(0,0,1),'v');[cyl('iron',(x,2.115,z+.068),.03,.03,.012,IRON,(pi/2,0,0),22) for x in (a+.1,b-.1)]
def racer(x,z,yaw,c,c2):
    """a low bucket on five castors; no back, there is a great deal of hair"""
    with at((x,0,z),(0,yaw,0)):
        for i in range(5):a=i*2*pi/5+.3;tube('alu',[(0,.115,0),(sin(a)*.27,.075,cos(a)*.27)],[.030,.018],0x55565a,12,flat=(1.1,.8));cyl('rubber',(sin(a)*.27,.030,cos(a)*.27),.030,.030,.040,INK,(0,a,pi/2),18);cyl('alu',(sin(a)*.27,.062,cos(a)*.27),.012,.014,.03,0x55565a)
        cyl('chrome',(0,.20,0),.020,.020,.22,CHROMEC,seg=20);cyl('bakelite',(0,.14,0),.034,.040,.10,INK,seg=20);box('iron',(0,.325,0),(.24,.035,.26),IRON,.006)
        slab('vinyl',(0,.395,.02),(.44,.11,.44),c,.045,.012,c2,.06);[slab('vinyl',(s*.225,.435,.02),(.085,.13,.42),c2,.038,.0,None,.06) for s in (-1,1)]
def keyboard(p,yaw,glow):
    with at(p,(0,yaw,0)):
        box('abs',(0,.010,0),(.36,.018,.135),0x26262a,.005,cell=.06);box(glow,(0,.0195,0),(.345,.001,.12),0xffffff,0,cell=.1)
        for j in range(5):
            for i in range(15 if j<4 else 1):
                w=.0205 if j<4 else .13;box('abs',(-.1645+i*.0235 if j<4 else 0,.0265,-.047+j*.0235),(w,.011,.0205),[0xeae2d0,0xeae2d0,0xeae2d0,0xb8593a,0x3e6f8f][(i*7+j)%5 if i in(0,14) else 0],.0025,cell=1)
@piece
def gameroom():
    x0,x1,z1=GX,W,GZ;hh=MY-.22;m=(x0+x1)/2
    # towards the kitchen: boarded, glass above
    LB,DB=0xb9c8cb,0x6f8a94
    quad('lime',(x0,0,0),(0,0,.66),(0,hh,0),LB,(1,0,0),n=(2,4));quad('lime',(x0-.05,0,0),(0,0,.66),(0,hh,0),LIME,(-1,0,0),n=(2,4));quad('birch',(x0-.05,0,.66),(.05,0,0),(0,hh,0),0xf0dcbc,(0,0,1),n=(1,3))
    for y in (.03,hh-.03):bar('iron',(x0-.02,y,.67),(x0-.02,y,z1),(.045,.045),IRON)
    for z in (.68,1.33,1.98,z1-.02):bar('iron',(x0-.02,0,z),(x0-.02,hh,z),(.045,.035),IRON)
    for a,b,h in ((.68,1.98,.92),(1.98,z1-.02,1.72)):   # higher where coats hang on the other side
        bar('iron',(x0-.02,h,a),(x0-.02,h,b),(.045,.045),IRON);box('paint',(x0-.02,h/2,(a+b)/2),(.030,h-.05,b-a-.02),DB,.003,atlas=True);quad('pane',(x0-.02,h+.02,a),(0,0,b-a),(0,hh-h-.05,0),0xffffff,(1,0,0),'v')
    screenwall(x0,x1,(x0+.05,x0+.95),z1,DB,1)
    # soft panels on the back wall: two heights, two colours
    for i in range(8):
        for j in range(4):
            x=x0+.265+i*.29;y=1.02+j*.29;c=[0xa9bcc2,0x8ea5ae][(i+j)%2] if (i*3+j*5)%7 else [0xc9694a,0xe0aa4a][(i+j)%2]
            slab_v('tweed',(x,y,.018),(.28,.28,.034),c)
    # light in the corners
    box('ledv',(m,.840,.030),(x1-x0-.10,.014,.012),0xffffff,.002,cell=.1);box('ledc',(m,hh-.030,.02),(x1-x0-.10,.012,.012),0xffffff,.002,cell=.1);box('ledc',(x1-.02,hh-.030,1.52),(.012,.012,2.85),0xffffff,.002,cell=.1);box('ledv',(m,.683,.575),(x1-x0-.16,.008,.010),0xffffff,.002,cell=.1)
    Y=.72;box('wood',(m,Y-.016,.33),(x1-x0-.05,.032,.60),WALNUT,.006,atlas=True);[bar('iron',(x,0,z),(x,Y-.032,z),(.034,.034),IRON) for x in (x0+.07,m,x1-.07) for z in (.08,.56)];[bar('iron',(x,.03,.08),(x,.03,.56),(.034,.034),IRON) for x in (x0+.07,m,x1-.07)]
    for k,(x,sc,gl,mt) in enumerate(((x0+.64,'race','ledv',0xb8593a),(x1-.64,'race2','ledc',0x3e6f8f))):
        with at((x,Y,.25),(0,(-.10 if k==0 else .10)*-1,0)):   # a tube each, side by side
            q=lambda w,h,z,cy:[(a,cy+b,z) for a,b in rrect(w,h,.03,4)]
            loft('abs',[q(.40,.36,.13,.265),q(.43,.385,.125,.265),q(.43,.385,.09,.265),q(.41,.37,.05,.265),q(.33,.30,-.08,.255),q(.24,.20,-.19,.25)],0x2c2c31,(False,True));loft('abs',[q(.43,.385,.125,.265),q(.425,.38,.132,.265),q(.372,.292,.132,.275),q(.362,.282,.118,.275)],0x35353b,(False,False))
            surf('screen:'+sc,lambda u,v:((u-.5)*.366,.275+(v-.5)*.286,.113+.012*(1-(2*u-1)**2)*(1-(2*v-1)**2)),12,10,0xffffff,to=(0,0,1),uv=lambda u,v:(u,v))
            lathe('abs',[(0,0),(.13,0),(.135,.012),(.06,.03),(.05,.075),(0,.08)],0x2c2c31,30,(0,0,-.01));ball('ledled',(.18,.088,.133),.0035,0xffffff,8)
        box('vinyl',(x+.02,Y+.0025,.485),(.74,.005,.25),mt,.002,cell=.08);keyboard((x-.08,Y+.005,.485),.04,gl)
        with at((x+.22,Y+.005,.48),(0,-.15,0)):surf('abs',lambda u,v:(np.cos(u*2*pi)*.031*np.cos(v*pi/2)**.6,.004+.036*np.sin(v*pi/2),np.sin(u*2*pi)*.056*np.cos(v*pi/2)**.6),24,8,0x2c2c31 if k==0 else 0xeae2d0,to=(0,1,0));box(gl,(0,.034,-.030),(.004,.008,.014),0xffffff,.001)
    # between them: what they fight over
    with at((m,Y,.42),(0,.2,0)):lathe('glaze',[(0,.003),(.050,.003),(.075,.045),(.078,.050),(.072,.050),(.046,.012),(0,.010)],0xd8a13c,34);[biscuit((U(-.04,.04),.022+i*.005,U(-.04,.04)),U(0,6),.9) for i in range(9)]
    mug((m+.02,Y,.24),0xb8593a,1.);headset((x0+.10,1.36,.088),0,0xeae2d0,False);headset((x1-.12,1.36,.088),0,0x3e6f8f,True)
    racer(x0+.66,1.10,pi-.25,0xe9dfcc,0xb8593a)
    # his: a padded block at the right height, and a step
    x=x1-.72;box('oakwood',(x,.20,1.02),(.52,.40,.46),HONEY,.010,cell=.09);slab('vinyl',(x,.435,1.02),(.50,.07,.44),0x3e6f8f,.028,.010,0xeae2d0);box('oakwood',(x-.03,.10,1.36),(.40,.20,.20),HONEY,.008,cell=.09);slab('tweed',(x-.03,.211,1.36),(.38,.022,.18),0x5f7a86,.008,.003)
    arcade(x1-.33,1.78)
    # and for when one would rather lie down: two bags, a small set, a shelf of cartridges
    cx,cz=x1-.24,2.60;box('wood',(cx,.21,cz),(.40,.34,.70),WALNUT,.005,cell=.1);box('wood',(cx,.39,cz),(.43,.024,.74),WALNUT,.005,cell=.12);[box('wood',(cx-.205,.21,cz+t*.175),(.012,.30,.335),0x84502f,.003,cell=.1) for t in (-1,1)];[ball('brass',(cx-.22,.21,cz+t*.03),.010,BRASS,12) for t in (-1,1)];[cyl('wood',(cx+a*.15,.02,cz+t*.30),.018,.014,.04,WALNUT) for a in (-1,1) for t in (-1,1)]
    put('redtv',(cx+.01,.403,cz-.06),-pi/2,.92,swap={'crt':'screen:ball'});put('console',(9.86,.014,2.36),-pi/2+.2,.95);put('pad',(9.86,.014,2.72),1.9);put('pad',(9.90,.014,2.92),1.2)
    beanbag((9.30,0,2.54),.46,0xb8593a,1.25)   # one, wide enough for both
    shelf=[(1.50,.62)];box('oakwood',(x0+.10,1.98,1.33),(.18,.024,1.24),HONEY,.004,cell=.1);[bar('iron',(x0+.01,1.90,z),(x0+.17,1.967,z),(.014,.010),IRON) for z in (.80,1.86)]
    with at((x0+.10,0,1.33),(0,pi/2,0)):shelfbooks(-.58,.10,1.993,.075,.24,.13,1.);put('rocket2',(.28,1.993,0),.3,.72);put('eagle',(.46,1.993,0),.5,.42)
    surf('rugplain',lambda u,v:(x0+1.30+(u-.5)*1.95,.008+.001*np.sin(u*31)*np.sin(v*23),1.90+(v-.5)*1.70),20,14,0x8a9aa0,to=(0,1,0),uv=lambda u,v:(u*1.95,v*1.7))
@piece
def beanbag(p,R_,col,yaw):
    """a sack of beans someone has just got up from"""
    k=r.random(4)*6
    def f(u,v):
        a=u*2*pi;b=v*pi;rad=np.sin(b)**.62;y=np.where(v<.5,1-(1-np.cos(b))*.95,.05-(v-.5)*.10);lean=.34*y;hollow=.30*np.exp(-(((rad*np.cos(a))**2+(rad*np.sin(a)-.35)**2)/.20))*np.clip(y*2,0,1)
        w=1+.030*np.sin(a*6+k[0]+y*4)+.018*np.sin(a*11+k[1])*(1-y);return rad*w*np.cos(a)*R_,np.maximum(.004,(y*.98-hollow)*R_*1.32+.02*np.sin(a*5+k[2])*R_*np.sin(b)),(rad*w*np.sin(a)-lean*.8)*R_
    with at(p,(0,yaw,0)):surf('linen',f,56,30,col,to=(0,1,0),uv=lambda u,v:(u*2*pi*R_,v*pi*R_));t=np.linspace(.08,.5,16);[tube('linen',np.stack(f(t*0+q,t),1)+[0,.002,0],.004,mixc(col,0x2a1d16,.35),6,maxl=0) for q in (0,.25,.5,.75)]
def slab_v(mat,c,s,col):
    with at(c,(pi/2,0,0)):slab(mat,(0,0,0),(s[0],s[2],s[1]),col,.014,.006,None,.07)
def headset(p,yaw,c,ears):
    with at(p,(0,yaw,0)):
        tube('iron',[(0,.075,-.05),(0,.075,.03),(0,.09,.035)],.005,IRON,8);a=np.linspace(-.25,pi+.25,20);tube('abs',np.stack([.082*np.cos(a),.0+.088*np.sin(a),a*0],1),.0085,c,10,flat=(1.6,.7))
        for s in (-1,1):cyl('abs',(s*.090,-.025,0),.040,.036,.028,c,(0,0,-s*pi/2),26);torus('vinyl',(s*.070,-.025,0),.030,.012,INK,(0,0,pi/2),22,8)
        if ears:[cushion('felt',(s*.062,.090,.0),(.045,.075,.018),0xd9b277,.8,rz=s*.55,n=(20,10)) for s in (-1,1)]
        tube('abs',spline([(-.095,-.04,.0),(-.085,-.085,.05),(-.03,-.10,.085)],6),.0035,INK,6)
def arcade(x,z):
    """a cabinet for one at a time; faces the room"""
    with at((x,0,z),(0,-pi/2,0)):
        w=.54;S_=[(-.30,0),(.26,0),(.26,.74),(.33,.80),(.33,.90),(.13,1.02),(.05,1.40),(.17,1.46),(.17,1.64),(-.30,1.64)]   # (depth, height)
        c=[(-.02,.35),(-.02,1.2),(.0,.9)]
        for s in (-1,1):
            for off,d_ in ((s*w/2,s),(s*(w/2-.018),-s)):
                P=np.array([(off,y,zz) for zz,y in S_]+[(off,.7,-.05),(off,1.25,-.08)]);n=len(S_);F=[]
                for i in range(n):
                    a,b=S_[i],S_[(i+1)%n];mid=(a[1]+b[1])/2;F.append([i,(i+1)%n,n if mid<.98 else n+1])
                F.append([n,n+1,5]);F.append([n,n+1,9]);emit('polish',P,np.tile([d_,0,0.],(len(P),1)),P[:,[2,1]],F,lin(0x31465f))
            e=[(s*(w/2-.009),y,zz) for zz,y in S_];tube('polish',e,.010,0xd8a13c,6,False,None,None,False)
            for i,cc in enumerate((0xd39a35,0xb8593a,0xf3ead8)):quad('polish',(s*(w/2+.0008),.18+i*.07,-.27),(0,.17,.50),(0,.055,0),cc,(s,0,0),'v')
        def panel(a,b,mat,col,**k):a,b=np.array(a),np.array(b);quad(mat,(-w/2+.02,a[1],a[0]),(w-.04,0,0),(0,b[1]-a[1],b[0]-a[0]),col,(0,.3,1),'v',(4,3),uv=lambda u,v:(u,v),**k)
        panel((.24,.02),(.24,.74),'polish',0x26262a);panel((.31,.80),(.31,.90),'polish',0x26262a);panel((.24,.74),(.31,.80),'polish',0x26262a);panel((.31,.90),(.11,1.02),'polish',0x35353b);panel((.11,1.02),(.035,1.40),'polish',0x111114);panel((.035,1.40),(.15,1.46),'polish',0x26262a);panel((.155,1.47),(.155,1.63),'screen:marquee',0xffffff);quad('polish',(-w/2,1.64,-.30),(w,0,0),(0,0,.47),0x31465f,(0,1,0),'v')
        n=np.array([0,.075,.38]);n/=np.linalg.norm(n);surf('screen:tv',lambda u,v:((u-.5)*.40,1.055+.30*v+n[1]*.012*(1-(2*u-1)**2),.108-.0592*v+.012*(1-(2*u-1)**2)*(1-(2*v-1)**2)),12,8,0xffffff,to=(0,0,1),uv=lambda u,v:(u,v))
        f=lambda q:(q[0],.90+.12*q[1]+.002,.31-.20*q[1]);a=f((-.13,.45));tube('chrome',[a,(a[0],a[1]+.050,a[2]+.012)],.005,CHROMEC,10);ball('polish',(a[0],a[1]+.062,a[2]+.015),.017,0xc23a20,16)
        for i,cc in enumerate((0xc23a20,0xd8a13c,0x3e6f8f,0xf3ead8,0x7d9180,0xc23a20)):b=f((.02+(i%3)*.055,.62-.36*(i//3)));cyl('polish',(b[0],b[1]+.005,b[2]+.003),.017,.018,.012,cc,(.55,0,0),20)
        box('iron',(0,.34,.245),(.26,.30,.012),IRON,.004);[box('steel',(s*.06,.40,.253),(.022,.045,.006),STEELC,.002) for s in (-1,1)];[box('ledled',(s*.06,.40,.2565),(.006,.022,.002),0xffffff,0) for s in (-1,1)]
# ---- bathroom, entrance ------------------------------------------------------------------------------
@piece
def bathroom():
    x0,x1=MX+.115,BX1;hh=MY-.22
    for x,s in ((x0,1),(x1,-1)):
        quad('lime',(x,1.2,0),(0,0,BZ),(0,hh-1.2,0),0xf2d9d2,(s,0,0),n=(3,2));quad('lime',(x-s*(.10 if s>0 else .05),0,0),(0,0,BZ),(0,hh,0),LIME,(-s,0,0),n=(3,3))
    quad('lime',(x0,1.2,.004),(x1-x0,0,0),(0,hh-1.2,0),0xf2d9d2,(0,0,1),n=(3,2));quad('birch',(x0-.10,0,BZ),(.10,0,0),(0,hh,0),0xf0dcbc,(0,0,1),n=(1,3));quad('birch',(x1,0,BZ),(.05,0,0),(0,hh,0),0xf0dcbc,(0,0,1),n=(1,3))
    def tiles(o,X,n,t,rows=8):
        for j in range(rows):
            for i in range(n):
                with at((o[0]+X[0]*(i+.5)*.15,.075+j*.15,o[1]+X[1]*(i+.5)*.15),(0,t,0)):box('tile',(0,0,.005),(.147,.147,.012),mixc(0xf5c9cc,0xf9e6e0,U(0,.8)) if (i+j)%2 else mixc(0xfbf4ec,0xf3e6dc,U(0,1)),.003,cell=1,skip='z')
    tiles((x0,.002),(1,0),12,0);tiles((x0+.001,0),(0,1),13,pi/2);tiles((x1-.001,0),(0,1),13,-pi/2)
    # screen: steel, glass above, boarding below; the door slides
    dx=(5.27,5.97)
    for a,b in ((x0,dx[0]),(dx[1],x1)):
        box('paint',((a+b)/2,.45,BZ),(b-a-.02,.90,.030),0xe9b9b4,.003,cell=.14)
        for y in (.03,.92,hh-.03):bar('iron',(a,y,BZ),(b,y,BZ),(.045,.045),IRON)
        for x in (a+.02,b-.02,*([(a+b)/2] if b-a>.5 else [])):bar('iron',(x,.0,BZ),(x,hh,BZ),(.035,.045),IRON)
        quad('pane',(a,.94,BZ),(b-a,0,0),(0,hh-.97,0),0xffffff,(0,0,1),'v')
    bar('iron',(dx[0],2.06,BZ),(dx[1],2.06,BZ),(.045,.045),IRON);quad('pane',(dx[0],2.08,BZ),(dx[1]-dx[0],0,0),(0,hh-2.1,0),0xffffff,(0,0,1),'v');bar('iron',(x0,2.12,BZ+.05),(dx[1]+.02,2.12,BZ+.05),(.02,.035),IRON)
    a,b=dx[0]-.66,dx[0]+.03
    for x in (a,b):bar('iron',(x,.03,BZ+.055),(x,2.09,BZ+.055),(.04,.03),IRON)
    for y in (.04,.92,2.07):bar('iron',(a,y,BZ+.055),(b,y,BZ+.055),(.03,.04),IRON)
    box('paint',((a+b)/2,.48,BZ+.055),(b-a-.03,.84,.018),0xe9b9b4,.003,cell=.14);quad('pane',(a,.94,BZ+.055),(b-a,0,0),(0,1.12,0),0xffffff,(0,0,1),'v');[cyl('iron',(x,2.115,BZ+.068),.03,.03,.012,IRON,(pi/2,0,0),22) for x in (a+.1,b-.1)]
    # a short tub with a rolled rim, a tread beside it
    m=(x0+.36,.72);w,l=.62,1.26;q=lambda y,ins:[(m[0]+a,y,m[1]+b) for a,b in rrect(w-2*ins,l-2*ins,.32-ins*.8,8)]
    loft('ceramic',[q(.09,.13),q(.12,.10),q(.25,.05),q(.44,.025),q(.50,.015),q(.525,.0),q(.535,.005),q(.538,.018),q(.530,.032),q(.50,.040),q(.40,.050),q(.24,.080),q(.17,.13),q(.155,.20)],0xf8f3ec,(True,True))
    for sx in (-1,1):
        for sz in (-1,1):tube('brass',spline([(m[0]+sx*.19,.14,m[1]+sz*.46),(m[0]+sx*.25,.07,m[1]+sz*.50),(m[0]+sx*.24,.018,m[1]+sz*.51)],6),[.016,.012,.020],BRASS,12)
    f=lambda u,v:(m[0]+(w/2-.055)*v*np.sign(np.cos(u*2*pi))*np.abs(np.cos(u*2*pi))**.75,.375+0*u,m[1]+(l/2-.055)*v*np.sign(np.sin(u*2*pi))*np.abs(np.sin(u*2*pi))**.55);surf('bathwater',f,40,6,0xd8ecec,to=(0,1,0))
    for i in range(60):a=U(0,6.28);rr=sqrt(U(0,1));ball('foam',(m[0]+.22*rr*cos(a),.378,m[1]+.30+.22*rr*sin(a)),U(.012,.032),0xffffff,8)
    put('duck',(m[0]+.02,.355,m[1]-.16),1.2,.24)
    tube('brass',bend([(m[0]-.09,.62,.02),(m[0]-.09,.62,.09),(m[0]+.09,.62,.09),(m[0]+.09,.62,.02)],.012),.012,BRASS,12);tube('brass',bend([(m[0],.62,.09),(m[0],.72,.09),(m[0],.72,.20),(m[0],.66,.20)],.03,6),.011,BRASS,12);tube('brass',spline([(m[0]+.05,.63,.09),(m[0]+.18,.50,.14),(m[0]+.22,.75,.06),(m[0]+.10,1.0,.045),(m[0],1.35,.05)],9),.006,BRASS,8);lathe('brass',[(0,0),(.012,0),(.014,.03),(.045,.05),(.046,.056),(0,.056)],BRASS,26,(m[0],1.38,.05),(2.2,0,0))
    box('oakwood',(x0+.36,.09,1.56),(.44,.18,.24),HONEY,.008,cell=.09);surf('terry',lambda u,v:(x0+.36+(u-.5)*.40,.186+.002*np.sin(u*8),1.56+(v-.5)*.20),20,12,0xf3e3d0,to=(0,1,0),uv=lambda u,v:(u*.3,v*.36))
    put('toilet',(5.66,.004,.02),0,1.,skip=('^water',))
    # basin on the wall, a round mirror, a lamp
    sx,sz=x1,1.28
    q=lambda y,ins,sh=0:[(sx-.19+sh+a,y,sz+b) for a,b in rrect(.36-2*ins,.44-2*ins,.10,6)]
    loft('ceramic',[q(.66,.13,.05),q(.70,.08,.03),q(.79,.01),q(.815,0),q(.822,.008),q(.820,.030),q(.80,.040),q(.74,.07),q(.72,.13)],0xf8f3ec,(True,True));tube('brass',bend([(sx-.05,.82,sz),(sx-.05,.93,sz),(sx-.17,.93,sz),(sx-.17,.89,sz)],.03,6),.010,BRASS,12);tube('chrome',bend([(sx-.20,.68,sz),(sx-.20,.48,sz),(sx-.01,.48,sz)],.05,6),.015,CHROMEC,12)
    lathe('mirror',[(0,.012),(.225,.012)][::-1],0xffffff,48,(sx-.0,1.52,sz),(0,0,pi/2));torus('brass',(sx-.012,1.52,sz),.228,.010,BRASS,(0,0,pi/2),48,8);put('sconce',(sx-.01,1.83,sz-.02),-pi/2,.70) if 0 else None
    lathe('opal',[(0,-.05),(.03,-.045),(.05,-.02),(.05,.02),(.03,.045),(0,.05)],0xfff3e0,24,(sx-.075,1.90,sz),crease=-1);cyl('brass',(sx-.02,1.90,sz),.024,.03,.04,BRASS,(0,0,pi/2),20)
    with at((sx-.10,.823,sz-.17)):lathe('glaze',[(0,.002),(.026,.002),(.030,.07),(.027,.07),(.024,.008),(0,.007)],0x8aa39a,24);tube('polish',[(-.008,.01,0),(.02,.15,.01)],.0035,RUST,8);tube('polish',[(.006,.01,0),(-.022,.15,-.005)],.0035,0x3e6f8f,8)
    # towels: hers on the rail, his on the hook
    tube('brass',[(x1-.05,1.12,.30),(x1-.05,1.12,.80)],.008,BRASS,10)
    surf('terry',lambda u,v:(x1-.066-.006*np.sin(u*14)*v,1.128-.55*v,.38+.34*u),22,16,0xf3e3d0,to=(-1,0,0),uv=lambda u,v:(u*.34,v*.55));surf('terry',lambda u,v:(x1-.034,1.128-.40*v,.38+.34*u),12,8,0xf3e3d0,to=(1,0,0),uv=lambda u,v:(u*.34,v*.4));surf('terry',lambda u,v:(x1-.066+.016*(1-np.cos(v*pi)),1.128+.008*np.sin(v*pi),.38+.34*u),12,5,0xf3e3d0,to=(0,1,0),uv=lambda u,v:(u*.34,v*.05))
@piece
def entrance():
    m,mz=W-.42,4.95
    surf('coir',lambda u,v:(m+(u-.5)*.46,.016+.0015*np.sin(u*60)*np.sin(v*90),mz+(v-.5)*.80),16,24,0xa87c48,to=(0,1,0));box('coir',(m,.007,mz),(.46,.014,.80),0x8f6638,.003,cell=.08,skip='Y')
    with at((GX-.055+BX1+.05,0,1.42),np.diag([-1.,1,1])):_hooks()
def _hooks():
    # one rail for coats and leads, one bench for shoes
    X=BX1+.05;box('oakwood',(X+.012,1.55,1.12),(.022,.09,1.04),HONEY,.005,cell=.12)
    for i in range(4):z=.84+i*.26-.0*i;tube('brass',bend([(X+.02,1.55,z),(X+.075,1.55,z),(X+.075,1.59,z)],.012),.006,BRASS,10);ball('brass',(X+.075,1.594,z),.010,BRASS,12)
    put('backpack',(X+.155,1.10,1.36),pi/2,.86);tube('webbing',bend([(X+.10,1.47,1.33),(X+.082,1.575,1.36),(X+.10,1.47,1.39)],.02),.006,0x26334d,8)
    for s in (-1,1):   # her scarf
        L=.62 if s<0 else .80;f=lambda u,v,s=s,L=L:(X+.062+.020*np.sin(v*2.4+s)+.012*np.sin(u*9+v*4),1.603-.02*abs(s)-L*v+.010*np.sin(u*pi),.84+s*.045+(u-.5)*(.07+.09*np.minimum(1,v*2.5)))
        surf('knit',f,14,34,0,to=(1,0,0),uv=lambda u,v,L=L:(u*.16,v*L),tint=lambda P:np.where(((P[:,1]*14).astype(int)%4==0)[:,None],lin(0xf3ead8),lin(0xb8593a)))
    ball('knit',(X+.066,1.588,.84),(.022,.022,.060),0xb8593a,12)
    P=spline([(X+.075,1.60,1.62),(X+.09,1.42,1.58),(X+.085,1.12,1.56),(X+.08,1.02,1.62),(X+.085,1.12,1.69),(X+.09,1.42,1.66),(X+.075,1.60,1.62)],9);tube('webbing',P,.007,0xb03a28,8,flat=(1.5,.35));tube('webbing',spline([(X+.08,1.02,1.62),(X+.10,.92,1.62),(X+.10,.86,1.63)],7),.007,0xb03a28,8,flat=(1.5,.35));tube('brass',[(X+.10,.86,1.63),(X+.10,.80,1.63)],.006,BRASS,8)
    box('oakwood',(X+.17,.385,1.12),(.30,.030,1.04),HONEY,.006,cell=.1);[box('oakwood',(X+.17,.185,1.12+s*.49),(.28,.37,.028),HONEY,.004,cell=.1) for s in (-1,1)];box('oakwood',(X+.17,.15,1.12),(.28,.022,.95),HONEY,.003,cell=.1);put('shoes',(X+.17,.161,1.32),pi/2,.92);boots((X+.17,.161,.86));slab('tweed',(X+.17,.417,1.12),(.29,.034,1.00),RUST,.012,.006);tennis((X+.12,.468,1.50))
def boots(p):
    for s in (-1,1):
        with at((p[0],p[1],p[2]+s*.055),(0,pi/2+s*.06,0)):
            q=lambda y,w,l,z:[(a,y,z+b) for a,b in rrect(w,l,min(w,l)*.48,5)];loft('rubber',[q(.0,.084,.225,.0),q(.018,.086,.228,0),q(.022,.078,.215,0),q(.05,.076,.200,-.004),q(.075,.074,.150,-.030),q(.10,.074,.108,-.052),q(.16,.076,.100,-.055),q(.21,.084,.106,-.055),q(.215,.080,.102,-.055),q(.19,.070,.092,-.055)],0xd8a13c,(True,True))
# ---- upstairs -----------------------------------------------------------------------------------------
@piece
def bedroom():
    y=MY;put('bed',(8.00,y,1.20),0,1.,swap={'cloth':'cotton'});put('bear',(8.57,y+.56,.80),-.35,.80)
    # his own, round, within reach of a hand
    c=(4.86,y,2.60);torus('boucle',(c[0],y+.105,c[2]),.32,.095,0xd9c7a8,seg=48,sub=14);lathe('boucle',[(0,.095),(.15,.090),(.26,.075),(.30,.05),(.30,.02),(0,.02)][::-1],0xeadfc8,40,c);surf('knit',lambda u,v:(c[0]-.05+.34*(u-.5)+.03*np.sin(v*8),y+.118+.012*np.sin(u*17)*np.sin(v*13)+.10*np.clip(np.hypot((u-.5)*.34-.05,(v-.5)*.46)/.27-.55,0,1),c[2]-.04+.46*(v-.5)),28,32,0xb8593a,to=(0,1,0),uv=lambda u,v:(u*.34,v*.46));bone((c[0]+.14,y+.125,c[2]+.10),.6)
    # two steps to the big one
    for i,h in enumerate((.17,.34)):box('oakwood',(6.84+i*.24,y+h/2,1.62),(.24,h,.46),HONEY,.008,cell=.1);slab('tweed',(6.84+i*.24,y+h+.010,1.62),(.225,.022,.44),0x5f7a86,.008,.003)
    x=9.16;box('wood',(x,y+.235,.24),(.40,.43,.36),WALNUT,.006,cell=.1);[box('wood',(x,y+.14+i*.19,.424),(.37,.175,.018),0x84502f,.004,cell=.09) for i in (0,1)];[ball('brass',(x,y+.14+i*.19,.44),.011,BRASS,12) for i in (0,1)];put('mushroom',(x-.02,y+.451,.21),0,.92,swap={'shade':'opal'});mug((x+.12,y+.451,.33),0xe9e2d2,.4,.9)
    for i in range(2):box('bookcloth',(x-.10,y+.462+i*.022,.36),(.13,.021,.09),pick(CLOTHS),.0015,ry=.2*i)
    # chest under the window, telescope beside it
    X=W-.24;box('wood',(X,y+.39,1.60),(.44,.70,1.16),WALNUT,.006,atlas=True);box('wood',(X-.005,y+.752,1.60),(.47,.026,1.20),WALNUT,.006,cell=.12)
    for j in range(3):
        for s in (-1,1):box('wood',(X-.226,y+.16+j*.225,1.60+s*.285),(.018,.212,.560),0x84502f,.004,cell=.1);[ball('brass',(X-.244,y+.16+j*.225,1.60+s*.285+t*.16),.011,BRASS,12) for t in (-1,1)]
    for sz in (-1,1):[cyl('wood',(X+t*.17,y+.02,1.60+sz*.50),.022,.016,.04,WALNUT) for t in (-1,1)]
    put('eagle',(X,y+.766,1.28),-.6,.72);put('folded',(X,y+.766,1.92),-pi/2,.58,swap={'abs':'jersey'});put('refractor',(10.18,y,2.72),.9,.74)
    # wardrobe
    x=5.62;w,h,d=1.05,1.86,.52;box('wood',(x,y+h/2+.03,d/2+.01),(w,h-.06,d-.02),WALNUT,.006,atlas=True);box('wood',(x,y+h+.012,d/2+.015),(w+.05,.034,d+.03),WALNUT,.008,cell=.14);box('wood',(x,y+.03,d/2-.01),(w-.04,.06,d-.06),0x3a2417,.002)
    for s in (-1,1):
        box('wood',(x+s*w/4,y+h/2+.04,d+.006),(w/2-.008,h-.11,.020),0x84502f,.004,atlas=True)
        for u0 in (.30,1.05):box('wood',(x+s*w/4,y+u0+.33,d+.018),(w/2-.12,.62 if u0<1 else .60,.010),0x8d5836,.008,cell=.12)
        tube('brass',bend([(x+s*.045,y+.90,d+.015),(x+s*.045,y+.90,d+.045),(x+s*.045,y+1.04,d+.045),(x+s*.045,y+1.04,d+.015)],.010),.005,BRASS,10)
    basket((x-.26,y+h+.03,.27),.17,.17);put('rocket2',(x+.30,y+h+.03,.26),.4,1.)
    # kilim between them
    K.surf('kilim',lambda u,v:(6.10+(u-.5)*1.45,y+.006+.0015*np.sin(u*21)*np.sin(v*15),1.45+(v-.5)*.92),24,16,0xffffff,kind='a',size=(1.45,.92),to=(0,1,0),uv=lambda u,v:(u,1-v))
def bone(p,yaw,k=1.):
    with at(p,(0,yaw,0),k):
        tube('vinyl',[(-.05,.018,0),(.05,.018,0)],[.013,.011,.013],0xeadfc4,14)
        for s in (-1,1):
            for t in (-1,1):ball('vinyl',(s*.056,.018,t*.015),(.020,.018,.019),0xeadfc4,14)
@piece
def hanging():
    put('planets',(3.15,H-.24-1.151*.72,Z1),0,.72);put('biplane',(1.80,H-.24-1.024,Z2),.5,1.);put('fan',(4.62,0,4.72),-2.5,1.)
    put('ceiling',(7.48,MY-.22-.255,1.10),0,.9);put('ceiling',(6.60,MY-.22-.255,2.56),0,.9);put('ceiling',(9.42,MY-.22-.255,1.98),0,.8);put('ceiling',(5.36,MY-.22-.255,1.15),0,.85)
@piece
def playcorner():
    ficus((10.05,0,6.32),1.,54,2.0);monstera((9.42,0,6.38),.95,16,-1.2);x,z=5.02,5.78;braid(5.02,5.72,.86);basket((x,0,z),.20,.22)
    tennis((x+.03,.20,z+.05));tennis((x-.07,.18,z-.05));bone((x+.07,.19,z-.07),.8,1.1);put('ring',(x-.02,.235,z+.02),.3,.17)
    TAG.append('ball');tennis((5.62,.0535,5.45));TAG.pop();tennis((2.10,.0335,5.25));bone((4.58,.02,5.42),1.1);P=spline([(5.02,.034,5.22),(5.12,.034,5.28),(5.25,.034,5.22),(5.37,.034,5.26)],9);tube('webbing',P,.012,0x3e6f8f,8);[ball('webbing',(q[0],.046,q[2]),.026,0x3e6f8f,12) for q in (P[4],P[-5])]
    c=(6.05,0,6.32)
def braid(cx,cz,R_):
    n=int(R_/.026);cs=[0xc9a878,0xc9a878,0xb98f5c,0xd8bd90]
    for i in range(1,n+1):
        q=R_*i/n;m=max(16,int(q*2*pi/.030));a=np.linspace(0,2*pi,m+1);tube('jute',np.stack([cx+q*np.cos(a),.011+.002*np.sin(np.arange(m+1)*pi),cz+q*np.sin(a)],1),.0132*np.where(np.arange(m+1)%2,1.,.86),0x3e6f8f if i in(n-3,n-4) else pick(cs),6,False,0,(1.1,.62),True)
# ---- outside ---------------------------------------------------------------------------------------------
@piece
def balcony():
    x0,x1=W+T,BALX;quad('deck',(W+.03,-.012,0),(x1-W-.03,0,0),(0,0,D),0xffffff,(0,1,0),n=(6,14),uv=lambda u,v:((W+(x1-W)*u),v*D));box('deckwood',((W+x1)/2,-.03,D+.010),(x1-W,.034,.02),0x7d6247,.004);box('deckwood',(x1+.010,-.03,D/2),(.02,.034,D),0x7d6247,.004)
    X=x1-.05
    def run(a,b):
        a,b=np.array(a),np.array(b);l=np.hypot(*(b-a));n=int(l/.112)
        for i in range(n+1):q=a+(b-a)*i/n;big=i in(0,n) or i%10==0;tube('iron',[(q[0],-.01,q[1]),(q[0],.96,q[1])],.013 if big else .0062,IRON,8,maxl=.3)
        bar('iron',(a[0],.06,a[1]),(b[0],.06,b[1]),(.018,.018),IRON);tube('oakwood',[(a[0],.97,a[1]),(b[0],.97,b[1])],.028,HONEY,14,flat=(1.25,1) if abs(b[0]-a[0])>.5 else (1,1.25))
    run((X,.05),(X,D-.05));run((W+T+.02,.05),(X,.05));run((W+.08,D-.05),(X,D-.05));[box('iron',(x,.50,D-.05),(.045,1.02,.045),IRON,.004,cell=.2) for x in (W+.26,W+1.00)];box('brass',(W+.93,.80,D-.028),(.05,.09,.012),BRASS,.003);[cyl('iron',(W+.29,y,D-.03),.012,.012,.08,IRON) for y in (.25,.80)]
    # troughs along the rail: low at the front where one looks in, tall at the back
    def trough(cz,l,h=.32,w=.30):
        box('zinc',(X-.24,h/2,cz),(w,h,l),0x9aa09c,.010,cell=.12,skip='Y');box('zinc',(X-.24,h-.006,cz),(w+.03,.016,l+.03),0x9aa09c,.004,skip='Yy',cell=.3);quad('earth',(X-.24-w/2,h-.03,cz-l/2),(w,0,0),(0,0,l),0x3a271b,(0,1,0),'v',(4,12))
        return X-.24,h-.03
    tall=['delphinium0','delphinium1','delphinium2','cosmos0','cosmos1','cosmos2','lace0','lace1','poppy0','poppy1'];low=['daisy0','daisy1','daisy2','buttercup0','buttercup1','cornflower0','cornflower1','clover0']
    for cz,l in ((.75,1.2),(2.1,1.2),(3.45,1.2),(4.80,1.2),(6.08,1.05)):
        cx,h=trough(cz,l);f=np.interp(cz,[1.,6.],[1.,0.]);n=int(26*l)
        for i in range(n):z=cz+(U(-.5,.5))*(l-.08);x=cx+U(-.12,.12);nme=pick(tall) if r.random()<f*.75 else pick(low);flower(nme,(x,h,z),U(0,6),U(.62,.9) if nme in tall else U(.6,.85))
        for i in range(int(22*l)):flower('grass%d'%int(r.integers(4)),(cx+U(-.13,.13),h,cz+U(-.5,.5)*(l-.05)),U(0,6),U(.5,.95))
        for i in range(int(7*l)):flower('rosette%d'%int(r.integers(2)),(cx+U(-.12,.12),h,cz+U(-.5,.5)*(l-.1)),U(0,6),.9)
    put('y2k_ivy-hang',(X+.10,.30,2.9),pi/2,.55);put('y2k_ivy-hang',(X+.10,.30,5.4),pi/2,.55)
    # a rose against the kitchen wall
    o=(W+T+.14,0,2.78);pot(o,.15,.28,TERRA)
    for i in range(6):a=-.7+i*.28;L=U(1.3,2.1);S_=spline([(o[0],.25,o[2]),(o[0]-.05,.7,o[2]+a*.25),(o[0]-.08,1.2,o[2]+a*.55),(o[0]-.10,.3+L,o[2]+a*.8)],9);tube('bark',S_,[.007,.003],0x6b7a42,6);[flower('shoot%d'%int(r.integers(5)),tuple(S_[j]),U(0,6),U(1.3,1.9)) for j in range(4,len(S_),1)]
    # herbs under the kitchen window
    box('zinc',(W+T+.11,1.36,.82),(.18,.15,.94),0x9aa09c,.006,cell=.12,skip='Y');quad('earth',(W+T+.02,1.42,.36),(.18,0,0),(0,0,.93),0x3a271b,(0,1,0),'v',(2,10));[flower(pick(['clover0','clover1','clover2','rosette0','lace1','grass1','grass3']),(W+T+U(.06,.17),1.42,.40+i*.054),U(0,6),U(.6,.85)) for i in range(16)]
    # bench for two
    bx,bz=W+T+.32,1.10
    for i in range(4):box('deckwood',(bx-.15+i*.105,.40,bz),(.092,.026,1.30),0x9a7a56,.005,cell=.12)
    for i in range(3):box('deckwood',(bx-.225-.012*i,.52+i*.105,bz),(.022,.090,1.30),0x9a7a56,.005,cell=.12)
    for s in (-1,1):z=bz+s*.55;bar('iron',(bx+.17,0,z),(bx+.17,.385,z),(.03,.03),IRON);bar('iron',(bx-.19,0,z),(bx-.245,.82,z),(.03,.03),IRON);bar('iron',(bx-.19,.375,z),(bx+.17,.375,z),(.03,.03),IRON)
    cushion('linen',(bx-.04,.455,bz-.32),(.46,.08,.50),0xe6dac3,.35,0xc9b792);cushion('linen',(bx-.04,.455,bz+.30),(.46,.08,.50),0x7d9180,.35,0x55685a)
    # a square of real lawn, a tin can to water it
    gx,gz=11.92,5.55;w,l=.70,1.20;box('deckwood',(gx,.05,gz),(w+.06,.12,l+.06),0x8a6a48,.008,skip='Y',cell=.12);quad('earth',(gx-w/2,.10,gz-l/2),(w,0,0),(0,0,l),0x33401f,(0,1,0),'v',(10,12))
    lawn(gx,gz,w,l,.10);tennis((gx+.14,.16,gz-.2))
    with at((11.95,-.01,2.35),(0,.8,0)):lathe('zinc',[(0,.004),(.095,.004),(.100,.0),(.100,.19),(.092,.20),(.05,.215),(.05,.20),(0,.20)],0x8aa39a,36);tube('zinc',spline([(.095,.05,0),(.17,.13,0),(.25,.24,0)],7),[.017,.011],0x8aa39a,12);lathe('zinc',[(0,.02),(.036,.018),(.010,-.02)],0x8aa39a,22,(.262,.256,0),(0,0,-.85));tube('zinc',spline([(-.09,.05,0),(-.17,.13,0),(-.12,.25,0),(0,.27,0),(.05,.205,0)],8),.007,0x8aa39a,10)
    olive((11.00,-.01,3.42),1.5)
    # bulbs on a wire
    ps=[(W+.02,2.55,D-.05),(X,2.35,D-.05),(X,2.35,3.4),(X,2.35,.05),(W+T,2.55,.05)]
    for p in ps[1:4]:tube('iron',[(p[0],.95,p[2]),(p[0],p[1]+.03,p[2])],.013,IRON,8,maxl=.3)
    for a,b in zip(ps,ps[1:]):
        a,b=np.array(a),np.array(b);l=np.linalg.norm(b-a);n=max(3,int(l/.42));C=[a+(b-a)*t-[0,.20*l/3.2*4*t*(1-t),0] for t in np.linspace(0,1,n*4+1)];tube('rubber',C,.0032,INK,6,maxl=0)
        for i in range(n):q=C[i*4+2];cyl('bakelite',(q[0],q[1]-.022,q[2]),.010,.012,.034,INK,seg=14);ball('lit',(q[0],q[1]-.066,q[2]),(.024,.030,.024),0xffe2b0,14)
def lawn(gx,gz,w,l,y,n=5200):
    P=[];N=[];F=[];C=[];k=0;g=[lin(c) for c in (0x5f8f35,0x74a140,0x4f7d2e,0x8aac50)]
    for i in range(n):
        x,z=gx+(U(-.5,.5))*w,gz+U(-.5,.5)*l;a=U(0,6.28);h=U(.035,.062);b=U(.2,.9);d=np.array([cos(a),0,sin(a)]);e=np.array([-sin(a),0,cos(a)])*.0022;c=g[int(r.integers(4))]*U(.8,1.15)
        for t in (0,.5):q=np.array([x,y+h*t,z])+d*b*h*t*t;P+=[q-e*(1-t*.4),q+e*(1-t*.4)];C+=[c*(.45+.8*t)]*2
        P.append(np.array([x,y+h,z])+d*b*h);C.append(c*1.1);N+=[d*-.4+[0,.9,0]]*5;F+=[[k,k+1,k+3],[k,k+3,k+2],[k+2,k+3,k+4]];k+=5
    K.emit('lawn',np.array(P),np.array(N),np.array(P)[:,[0,2]],np.array(F),np.array(C))
LIST=(ground,shell,stairs,railing,wallbooks,shelfthings,television,frames,windowseat,arclamp,desk,herside,hisside,deskmiddle,deskseats,sofa,livingrug,coffeetable,console_table,dinner,kitchen,fridge,gameroom,bowls,bathroom,entrance,bedroom,hanging,playcorner,balcony)
# ---- what can be switched, and what can move ----------------------------------------------------------
LAMPS=['read','desk','side','dining','kitchen','bath','game','bed','string','tv','computers','games']
LIGHTS={'lit','lantern','shade','ledv','ledc','ledled','marquee','greenglass','opal','led'}
def lamp_of(m,c):
    x,y,z=c
    if m.startswith('screen'):return 9 if m.endswith(':tv') and x<4.4 else 10 if x<1.5 else 11
    if m=='marquee':return 11
    if m=='greenglass':return 1
    if x>W+.05:return 8
    if y>MY:return 7
    if x>GX-.06 and z<GZ+.1:return 6
    if MX<x<BX1+.02 and z<BZ+.1:return 5
    if x>6. and z<3.2:return 4
    if x<1.5:return 0 if z<3.6 else 1
    return 3 if x>6 else 2
def islands(P,F):
    _,i=np.unique(np.round(P,5),axis=0,return_inverse=True);i=i.ravel();par=np.arange(i.max()+1)
    def f(a):
        while par[a]!=a:par[a]=par[par[a]];a=par[a]
        return a
    for t in i[F]:
        a=f(t[0])
        for q in t[1:]:par[f(q)]=a
    return np.array([f(q) for q in i])
THINGS={}
def sort_out():
    """gives every light its switch (@n) and every moving part its own name (#n)"""
    tag={id(e[2]):e[0] for e in K.LOG};box={}
    for t,_,P,_ in K.LOG:
        if t.startswith('put:'):q=box.setdefault(t[4:],[]);q.append((P.min(0),P.max(0)))
    MOVE={'put:planets':'planets','put:biplane':'plane'};glow={}
    for key in [k for k in K.parts if k[0]=='v']:
        b=K.parts[key];m=key[1];o=0;keep=[];moved=[]
        for j in range(len(b['P'])):
            P=b['P'][j];F=np.asarray(b['F'][j])-o;o+=len(P);t=tag.get(id(P),'');name=m;D=[b[q][j] for q in 'PNUCL'];
            if m in LIGHTS or m.startswith('screen'):g=lamp_of(m,(P.min(0)+P.max(0))/2);name=f'{m}@{g}';glow.setdefault(g,[]).append([*P.min(0),*P.max(0)])
            if t in MOVE:name+='#'+MOVE[t]
            elif t=='ball':name+='#ball'
            sets=[(name,np.ones(len(P),bool))]
            if t=='put:fan' and m=='enamel':   # four blades, each drawn five times over as if it were turning: one of each will do
                c=islands(P,F);bl=[g for g in np.unique(c) if (c==g).sum()==378 and b['C'][j][c==g][0].mean()>.4];M=np.array([P[c==g].mean(0) for g in bl]);C0=M.mean(0);n=np.linalg.svd(M-C0)[2][2];u=np.cross(n,[0,1,0]);u/=np.linalg.norm(u);w=np.cross(n,u);A=np.arctan2((M-C0)@w,(M-C0)@u);r_=np.argsort(A);A=A[r_];cut=np.argmax(np.diff(np.r_[A,A[0]+2*pi]));r_=np.roll(r_,-cut-1);pick=[bl[r_[i*5+2]] for i in range(4)]
                sets=[(m,~np.isin(c,bl)),(m+'#fan',np.isin(c,pick))];THINGS['fan']=dict(p=C0.tolist(),n=n.tolist())
            if t=='put:fan' and m in('chrome',):THINGS['fanhub']=P.mean(0).tolist()
            if t=='put:biplane' and m=='wood':
                c=islands(P,F);best=[g for g in np.unique(c) if (c==g).sum()==542];sets=[(name,~np.isin(c,best)),(m+'#prop',np.isin(c,best))];q=P[np.isin(c,best)];n=np.linalg.svd(q-q.mean(0),full_matrices=False)[2][2];THINGS['prop']=dict(p=q.mean(0).tolist(),n=n.tolist())
            for nm,s in sets:
                if s.all():keep.append((nm,D,F));continue
                r_=np.cumsum(s)-1;keep.append((nm,[d[s] for d in D],r_[F[s[F].all(1)]]))
        if all(n==m for n,_,_ in keep) and len(keep)==len(b['P']):continue
        del K.parts[key]
        for nm,D,F in keep:
            q=K.parts.setdefault(('v',nm),dict(P=[],N=[],U=[],C=[],F=[],L=[],n=0))
            for a,d in zip('PNUCL',D):q[a].append(d)
            q['F'].append(F+q['n']);q['n']+=len(D[0])
    one=lambda q:[np.min([a for a,_ in q],0).round(3).tolist(),np.max([b for _,b in q],0).round(3).tolist()]
    THINGS['box']={k:one(v) for k,v in box.items() if k in('fan','tv','pc','bluepc','boombox','biplane','planets','redtv','worklamp','banker','nightlamp')};THINGS['glow']={LAMPS[g]:np.round(v,3).tolist() for g,v in glow.items()}
    THINGS['hook']=dict(plane=[1.80,H-.24,Z2],planets=[3.15,H-.24,Z1]);THINGS['lamps']=LAMPS;THINGS['ball']=[5.62,.0535,5.45]
def build(size=4096):
    for f in LIST:
        TAG.append(f.__name__);f();TAG.pop()
    sort_out();return pack(size)
if __name__=='__main__':
    import time
    for f in LIST:
        t=time.time();n=sum(len(q) for b in K.parts.values() for q in b['F']);f();print(f'{f.__name__:14s}',sum(len(q) for b in K.parts.values() for q in b['F'])-n,round(time.time()-t,1))
    print('texel/m',pack(4096));c={}
    for (k,m),b in K.parts.items():c[m]=c.get(m,0)+sum(len(f) for f in b['F'])
    print(sum(c.values()),sorted(c.items(),key=lambda q:-q[1])[:30]);print(sorted(c))
