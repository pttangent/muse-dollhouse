"""Every tile of the house, from the train's own photographs and scans plus arithmetic.
<name>.jpg = colour, <name>_nr.jpg = normal x, normal y, roughness/2 (the train's packing)."""
import numpy as np,sys
from PIL import Image
from pathlib import Path
from scipy.ndimage import gaussian_filter as G,map_coordinates
R=Path(__file__).resolve().parents[2];P=R/'public';O=R/'dollhouse/public/tex';O.mkdir(parents=True,exist_ok=True);rng=np.random.default_rng(7)
im=lambda f,s=None:np.asarray((lambda i:i if s is None else i.resize((s,s),Image.LANCZOS))(Image.open(f).convert('RGB'))).astype(np.float32)/255
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4);srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
def save(n,c=None,h=None,nrm=None,rough=None,k=1.,q=90):
    if c is not None:Image.fromarray((np.clip(c,0,1)*255+.5).astype(np.uint8)).save(O/f'{n}.jpg',quality=q,subsampling=0)
    if h is not None:nrm=np.stack([(np.roll(h,1,1)-np.roll(h,-1,1))*k,(np.roll(h,-1,0)-np.roll(h,1,0))*k],-1);l=np.sqrt(1+(nrm**2).sum(-1,keepdims=True));nrm=nrm/l
    if nrm is not None:
        r=np.ones(nrm.shape[:2],np.float32) if rough is None else rough;Image.fromarray((np.clip(np.dstack([nrm*.5+.5,r*.5]),0,1)*255+.5).astype(np.uint8)).save(O/f'{n}_nr.jpg',quality=q,subsampling=0)
def noise(s,sc,seed=0):
    r=np.random.default_rng(seed);n=G(r.standard_normal((s,s)).astype(np.float32),sc,mode='wrap');return n/n.std()
B=P/'bedroom';W=B/'weaves'
ven=lin(im(B/'walnut_veneer_diff_2k.jpg'));ven/=ven.mean((0,1));vn=im(B/'walnut_veneer_nor_gl_1k.jpg',2048)[...,:2]*2-1;vr=im(B/'walnut_veneer_rough_1k.jpg',2048)[...,0];vr/=vr.mean()
def wood():
    c=ven**.9;save('wood',srgb(np.clip(c*.80,0,1)),nrm=vn*.8,rough=vr**1.2)
def oak():
    # herringbone, planks 90 x 540 mm; one tile is 2.16 m, two periods, every plank its own cut of veneer
    S=2048;w=S/24;n=6;y,x=np.mgrid[:S,:S].astype(np.float32);X=x/w;Y=y/w;i=np.floor(X).astype(int);j=np.floor(Y).astype(int);fx=X-i;fy=Y-j
    d=(i-j)%(2*n);hor=d<n   # horizontal planks: six cells to the right along the diagonal
    a0=np.where(hor,i-d,i);b0=np.where(hor,j,j-(2*n-1-d));L=24
    u=np.where(hor,d+fx,(2*n-1-d)+fy)/n;v=np.where(hor,fy,fx)
    key=((a0%L)*L+(b0%L))*2+hor;T=np.random.default_rng(11).random((L*L*2,8)).astype(np.float32);t=T[key]
    # along the plank = along the veneer (its grain runs down the photograph)
    py=(t[...,0]*2048+(u*n*w)*.62*np.where(t[...,5]>.5,1,-1))%2048;px=(t[...,1]*2048+(v*w)*.62)%2048
    c=np.stack([map_coordinates(ven[...,k],[py,px],order=1,mode='wrap') for k in range(3)],-1);g=c.mean(-1,keepdims=True);c=g**1.25*.75+c*.25
    tone=(1+(t[...,2:3]-.5)*.44);warm=np.stack([1+(t[...,3]-.5)*.05,np.ones_like(u),1-(t[...,3]-.5)*.16],-1);base=np.array([.445,.262,.128])
    ex=np.minimum(u,1-u)*n*w;ey=np.minimum(v,1-v)*w;e=np.minimum(ex,ey);gap=np.clip(e/1.3,0,1);bev=np.clip(e/4.5,0,1)
    col=base*c*tone*warm*(.32+.68*gap[...,None])*(.90+.10*bev[...,None]);wear=noise(S,60,3)[...,None];col*=1+.035*wear
    N=np.stack([map_coordinates(vn[...,k],[py,px],order=1,mode='wrap') for k in range(2)],-1);N=np.where(hor[...,None],np.stack([N[...,1],N[...,0]],-1),N)*.55
    h=G(bev*2.2+(t[...,4]-.5)*.5,.8,mode='wrap');gx=(np.roll(h,1,1)-np.roll(h,-1,1))*.5;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5;N=N+np.stack([gx,gy],-1);r=map_coordinates(vr,[py,px],order=1,mode='wrap')*(1+(t[...,6]-.5)*.25)*(1.3-.3*gap)*(1+.09*wear[...,0]);save('oak',srgb(np.clip(col,0,1)),nrm=N/np.sqrt(1+(N**2).sum(-1,keepdims=True)),rough=r)
def deck():
    S=1024;y,x=np.mgrid[:S,:S];b=x*8//S;f=(x*8/S)%1;t=np.random.default_rng(5).random((8,6)).astype(np.float32)[b];c=np.stack([map_coordinates(ven[...,k],[(y*1.4+t[...,0]*2048)%2048,(f*180+t[...,1]*2048)%2048],order=1,mode='wrap') for k in range(3)],-1).mean(-1)
    g=np.clip(np.minimum(f,1-f)*S/8/3.2,0,1);silver=np.clip(.45+.22*noise(S,18,8)+(t[...,2]-.5)*.5,0,1)[...,None];col=(np.array([.30,.17,.09])*(1-silver)+np.array([.32,.27,.215])*silver)*c[...,None]**1.6*(1+(t[...,3:4]-.5)*.35)*(.12+.88*g[...,None])
    save('deck',srgb(np.clip(col,0,1)),h=G(c*2.4+g*7,.7,mode='wrap'),rough=1.05+.1*silver[...,0],k=.5)
def cloths():
    for n,f,tone,bump in (('linen','rough_linen',.45,1.),('boucle','wool_boucle',.62,1.1),('jersey','cotton_jersey',.25,.8),('tweed','poly_wool_herringbone',.35,1.),('terry','terry_cloth',.5,1.),('leather','brown_leather',.25,.9)):
        N=im(W/f'{f}_nor_gl_1k.jpg',1024)[...,:2]*2-1;r=im(W/f'{f}_rough_1k.jpg',1024)[...,0] if (W/f'{f}_rough_1k.jpg').exists() else np.ones((1024,1024),np.float32);r=1+(r/r.mean()-1)*.6
        a=im(W/f'{f}_ao_1k.jpg',1024)[...,0] if (W/f'{f}_ao_1k.jpg').exists() else None
        if a is None:
            z=np.sqrt(np.maximum(0,1-(N**2).sum(-1)));a=G(z,.7,mode='wrap')
        a=a/a.mean();c=np.clip(1+(a-1)*tone,0,1.3);m=noise(1024,2.2,len(n))*.012+noise(1024,40,len(n)+9)*.014;c=(c*(1+m))[...,None]*np.array([.80,.80,.80]);save(n,srgb(np.clip(c,0,1)),nrm=N*bump,rough=r)
def train():
    import shutil
    for n in ('paint','metal','paper','wall','crease'):
        for e in ('','_nr'):shutil.copy(P/f'trauma/tex/{n}{e}.jpg',O/f'{n}{e}.jpg')
    shutil.copy(P/'trauma/tex/floor.jpg',O/'terrazzo.jpg');shutil.copy(P/'trauma/tex/floor_nr.jpg',O/'terrazzo_nr.jpg')
    for a,b in (('plaster','lime'),):
        n=im(P/f'stone/{a}-n.webp');c=lin(im(P/f'stone/{a}.webp')).mean(-1);c=1+(c/c.mean()-1)*.55;save(b,srgb(np.clip(c[...,None]*np.array([.80,.80,.80]),0,1)),nrm=(n[...,:2]*2-1)*1.5,rough=n[...,2]*2)
    c=im(B/'carpet.jpg',1024);g=lin(c).mean(-1);w=np.sin(np.mgrid[:1024,:1024][0]*np.pi*2/4)*.12+rng.standard_normal((1024,1024))*.25;save('carpet',c,h=G(g*2+w,.8,mode='wrap'),rough=np.ones((1024,1024),np.float32),k=.9)
    m=Image.open(R/'.work/doll/harvest/5/map5.png').convert('RGB');m.resize((1024,1024),Image.LANCZOS).save(O/'clouds.jpg',quality=92);h=noise(1024,1.3,4)*.5+noise(1024,4,6);save('clouds',h=h*.14,k=1.,rough=1+.03*noise(1024,30,1))
def rough_things():
    S=512;h=noise(S,2.4,1)+.7*noise(S,1.,2)+.5*noise(S,6,3);c=(.86+.12*noise(S,1.2,5)+.08*noise(S,7,6))[...,None]*np.array([.80,.80,.80]);save('earth',srgb(np.clip(c,.05,1)),h=h*.6,rough=1+.05*noise(S,9,7),k=.8)
    r=np.random.default_rng(3);y,x=np.mgrid[:S,:S];pts=r.random((900,2))*S;from_=np.full((S,S),9e9);idx=np.zeros((S,S),int)
    from scipy.spatial import cKDTree
    Q=np.concatenate([pts+[a,b] for a in(-S,0,S) for b in(-S,0,S)]);d,i=cKDTree(Q).query(np.stack([y.ravel(),x.ravel()],1),k=2);e=(d[:,1]-d[:,0]).reshape(S,S);t=r.random((900,3))[i[:,0]%900].reshape(S,S,3)
    c=np.array([.80,.80,.80])*(1+(t[...,:1]-.5)*.42)*np.clip(.55+e/7,0,1)[...,None];save('cork',srgb(np.clip(c,0,1)),h=np.clip(e/6,0,1)*1.6,rough=np.ones((S,S)),k=.6)
    # leaf: midrib, side veins, faint net.  u across, v from stalk to tip
    S=512;v,u=np.mgrid[:S,:S]/S;a=np.abs(u-.5)*2;s=v-.42*a;f=(s*9)%1;vein=np.exp(-((f-.5)*9)**2)*np.exp(-a*1.1)*(a>.02);mid=np.exp(-(a*26)**2);net=noise(S,1.8,3)*.05;c=np.clip(.66+.16*vein+.34*mid+net-.10*a+.05*noise(S,26,4),0,1);C=np.stack([c*(1+.10*mid),c,c*(.94-.05*mid)],-1)*.88
    save('leaf',srgb(np.clip(C,0,1)),h=G(-vein*3.0-mid*5+np.sin(f*np.pi)*2.2*(1-a),1.1),rough=1+.06*net,k=.5)
def rugs():
    # flat weave for the platform: ochre and cream stripes, 1.6 x 1.0 drawn once
    S=1024;y,x=np.mgrid[:S,:S]/S;st=np.array([[.72,.62,.46],[.60,.36,.12],[.72,.62,.46],[.40,.12,.09],[.72,.62,.46],[.16,.20,.20]]);e=np.array([0,.10,.135,.86,.895,.93,1.0])
    k=np.clip(np.searchsorted(e,y+.004*noise(S,3,1),side='right')-1,0,5);c=st[k];z=((np.abs(((x*14)%1)-.5)*2*.09+((y*5.5)%1))%1);mid=(y>.16)&(y<.84);c=np.where((mid&(z<.10))[...,None],st[3]*.9,c);c=np.where((mid&(z>.5)&(z<.56))[...,None],st[1],c)
    yarn=np.sin(y*S*np.pi*2/6)*np.sign(np.sin(x*S*np.pi*2/10));c=c*(1+.10*yarn[...,None])*(1+.06*noise(S,1.4,8)[...,None])*(1+.05*noise(S,30,9)[...,None]);save('kilim',srgb(np.clip(c,0,1)),h=G(yarn*1.1+noise(S,1.,2)*.3,.6),rough=np.ones((S,S)),k=.6)
def screens():
    # what is on: a game for two on the television, a drawing on hers, a ball on his
    from PIL import ImageDraw
    def pic(w,h,f):i=Image.new('RGB',(w,h));f(ImageDraw.Draw(i),i);return i.resize((1024,768),Image.NEAREST)
    cl=lambda d,x,y,k,c='#f4f8ff':[d.ellipse((x+a*k,y+b*k,x+(a+w_)*k,y+(b+h_)*k),fill=c) for a,b,w_,h_ in ((0,4,8,6),(4,0,10,10),(11,3,9,7))]+[d.rectangle((x+3*k,y+6*k,x+17*k,y+10*k),fill=c)]
    def tv(d,i):
        for y in range(120):d.line((0,y,160,y),fill=(70+y//2,140+y//2,238-y//6))
        for x,y,k in ((12,14,1.2),(98,8,1.),(66,34,.8),(128,40,1.3)):cl(d,x,y,k)
        d.polygon([(0,86),(26,66),(48,82),(78,58),(108,84),(134,68),(160,82),(160,120),(0,120)],fill='#6f8fd8');d.polygon([(0,98),(34,84),(70,98),(104,86),(160,100),(160,120),(0,120)],fill='#58a868');d.rectangle((0,108,160,120),fill='#8a5a34');d.rectangle((0,106,160,109),fill='#7cc860')
        d.rectangle((44,48,66,53),fill='#d8432f');d.rectangle((40,43,45,50),fill='#d8432f');d.rectangle((48,42,62,44),fill='#f0b53a');d.rectangle((66,46,68,55),fill='#fff3d8');d.rectangle((54,45,57,48),fill='#f3c7a0')
        for x in (96,108,120):d.ellipse((x,54,x+6,60),fill='#ffd84a')
    def draw(d,i):
        d.rectangle((0,0,160,120),fill='#d9cfb9');d.rectangle((0,0,160,8),fill='#7d8fb0');d.rectangle((0,8,14,120),fill='#bfb59e')
        for k,c in enumerate(('#c9503a','#e0a63a','#6f9a5a','#4c7ea8','#8a6aa8','#3a3430')):d.rectangle((3,12+k*11,11,20+k*11),fill=c)
        d.rectangle((20,14,154,114),fill='#fbf6ea');cl(d,34,24,1.1,'#bcd6ea');cl(d,112,30,1.,'#bcd6ea');d.rectangle((20,94,154,114),fill='#9cc088');d.rectangle((62,56,106,96),fill='#e8c9a0');d.polygon([(56,58),(84,36),(112,58)],fill='#c9503a');d.rectangle((78,76,90,96),fill='#7a5236');d.rectangle((66,64,74,72),fill='#8fb8d0');d.rectangle((94,64,102,72),fill='#8fb8d0')
        d.ellipse((120,86,138,97),fill='#d9b277');d.ellipse((133,78,145,90),fill='#d9b277');d.rectangle((122,94,125,102),fill='#d9b277');d.rectangle((133,94,136,102),fill='#d9b277')
    def ball(d,i):
        for y in range(120):d.line((0,y,160,y),fill=(46+y//3,120+y//3,190-y//5))
        d.rectangle((0,86,160,120),fill='#6aa85c');d.ellipse((58,40,104,86),fill='#d9e04a');d.arc((38,30,82,88),-60,60,fill='#fbfbe8',width=3);d.arc((82,38,126,96),130,240,fill='#fbfbe8',width=3);d.ellipse((62,84,102,92),fill='#4c8446')
    def race(me,him):
        def f(d,i):
            for y in range(52):d.line((0,y,160,y),fill=(250-y,150+y//2,120+y*2))
            d.ellipse((66,20,94,48),fill='#fff0b0');d.polygon([(0,52),(22,34),(44,52)],fill='#8a5a86');d.polygon([(30,52),(64,30),(98,52)],fill='#a56a8e');d.polygon([(92,52),(130,32),(160,46),(160,52)],fill='#8a5a86')
            for y in range(52,120):
                t=(y-51)/69;w=6+70*t;c=80+14*np.sin(t*2.4);s=int(9/(t+.06))%2;d.line((0,y,160,y),fill='#5fae62' if s else '#54a058');d.line((c-w-4*t-1,y,c+w+4*t+1,y),fill='#e8e2d0' if s else '#c9503a');d.line((c-w,y,c+w,y),fill='#5a5560');d.line((c-1-1.4*t,y,c+1+1.4*t,y),fill='#f4ecd0' if s else '#5a5560')
            def car(x,y,k,c):
                d.rectangle((x-9*k,y-6*k,x+9*k,y+3*k),fill=c);d.rectangle((x-6*k,y-11*k,x+6*k,y-6*k),fill='#2b3a4a');d.rectangle((x-10*k,y,x-6*k,y+5*k),fill='#1c1a1e');d.rectangle((x+6*k,y,x+10*k,y+5*k),fill='#1c1a1e');d.rectangle((x-8*k,y-4*k,x-5*k,y-2*k),fill='#ffd84a');d.rectangle((x+5*k,y-4*k,x+8*k,y-2*k),fill='#ffd84a')
            car(104,76,.7,him);car(74,106,1.5,me);d.rectangle((6,6,44,12),fill='#1c1a1e');d.rectangle((7,7,34,11),fill=me);d.rectangle((6,14,44,20),fill='#1c1a1e');d.rectangle((7,15,30,19),fill=him)
        return f
    for n,f in (('race',race('#d8432f','#3a78c8')),('race2',race('#3a78c8','#d8432f')),('tv',tv),('draw',draw),('ball',ball),('marquee',lambda d,i:([d.rectangle((0,y*10,160,y*10+10),fill=c) for y,c in enumerate(('#31465f','#31465f','#3e6f8f','#6f9fb0','#d8a13c','#d8a13c','#c9694a','#b8593a','#9c3f2a','#31465f','#31465f','#31465f'))],d.ellipse((58,22,102,98),fill='#f6e3b0'),[d.polygon([(80+22*np.cos(a)*1.0,60+38*np.sin(a)) for a in (k*np.pi/4-.1,k*np.pi/4+.1)]+[(80,60)],fill='#c9503a') for k in range(8)]))):pic(160,120,f).save(O/f'screen-{n}.png')
F=dict(screens=screens,wood=wood,oak=oak,deck=deck,cloths=cloths,train=train,rough=rough_things,rugs=rugs)
if __name__=='__main__':
    for n in sys.argv[1:] or F:F[n]();print(n,flush=True)
