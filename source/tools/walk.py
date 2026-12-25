"""Can she (0.70 m clear, 1.5 m tall) and he (0.45 m, 0.7 m tall) get everywhere? Also: what sinks into what.
Rasterises every triangle at 2 cm; a body is a disc. Draws .work/doll/walk.png"""
import sys;from pathlib import Path;R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'dollhouse/blender'))
import numpy as np,house as Q;from parts import K;from scipy.ndimage import distance_transform_edt as edt,label;from PIL import Image,ImageDraw
Q.build();C=.02;X0,Z0=-.3,-.3;NX,NZ=int(13.2/C),int(7.4/C)
SKIP={'carpet','kilim','oak','deck','terrazzo','ground','pane','sheer','runner','coir','jute','vinyl','rugplain','webbing','felt'}
def grid(y0,y1,skipobj=()):
    g=np.zeros((NZ,NX),bool)
    for tag,mat,P,F in K.LOG:
        if mat in SKIP or tag.startswith(('ground','lawn')):continue
        T=P[F]
        if not len(T):continue
        lo=T[:,:,1].min(1);hi=T[:,:,1].max(1);T=T[(hi>y0)&(lo<y1)]
        if not len(T):continue
        n=int(min(40,np.ceil(np.linalg.norm(T.max(1)-T.min(1),axis=1).max()/C*1.3))+1)
        a=np.linspace(0,1,n);u,v=np.meshgrid(a,a);k=u+v<=1.0001;u,v=u[k],v[k]
        for part in np.array_split(T,max(1,len(T)*len(u)//4000000+1)):
            p=part[:,0,None]*(1-u-v)[None,:,None]+part[:,1,None]*u[None,:,None]+part[:,2,None]*v[None,:,None];p=p.reshape(-1,3);p=p[(p[:,1]>y0)&(p[:,1]<y1)]
            i=((p[:,2]-Z0)/C).astype(int);j=((p[:,0]-X0)/C).astype(int);ok=(i>=0)&(i<NZ)&(j>=0)&(j<NX);g[i[ok],j[ok]]=True
    return g
def at(x,z):return int((z-Z0)/C),int((x-X0)/C)
G0={'stair':(1.62,1.22),'sofa':(3.24,3.10),'window seat':(1.15,2.55),'her chair':(1.85,4.50),'his step':(2.05,5.80),'table, her side':(6.15,4.75),'table, his side':(8.75,5.2),'stove':(7.35,1.05),'sink':(7.35,1.35),'fridge':(7.55,1.15),'game, hers':(8.45,1.75),'arcade':(9.75,1.55),'coats':(7.35,2.6),'bath':(5.55,1.0),'his bowls':(9.6,3.85),'den':(3.98,1.35),'garden door':(10.15,4.95),'front':(3.4,6.1)}
G1={'stair head':(4.75,.55),'her bed':(6.5,1.1),'his bed':(5.5,2.6),'wardrobe':(5.4,.95),'chest':(9.8,1.6),'telescope':(9.6,2.75)}
G2={'garden door':(11.2,4.95),'bench':(11.5,1.2),'lawn':(11.2,5.4),'gate':(11.25,6.4),'flowers':(11.9,3.0)}
im=Image.new('RGB',(NX,NZ*2),'white');bad=0
for lvl,(y,goals,box) in enumerate(((0,G0,(0,Q.W,0,6.8)),(Q.MY,G1,(Q.MX,Q.W,0,Q.MZ)),(0,G2,(Q.W+.1,Q.BALX-.05,0,6.8)))):
    for who,w,h in (('she',.70,1.5),('she',.58,1.5),('he',.45,.68)):
        g=grid(y+.05,y+h);m=np.ones_like(g);a,b=at(box[0],box[2]),at(box[1],box[3]);m[a[0]:b[0],a[1]:b[1]]=False;g|=m;d=edt(~g)*C;free=d>=w/2;L,_=label(free);s={}
        for n,(x,z) in goals.items():
            i,j=at(x,z);q=L[max(0,i-14):i+15,max(0,j-14):j+15];q=q[q>0];s[n]=int(np.bincount(q).argmax()) if len(q) else 0
        v=[k for k in s.values() if k];main=max(set(v),key=v.count) if v else -1;miss=[n for n,k in s.items() if k!=main];bad+=len(miss);print(['ground','upstairs','balcony'][lvl],who,f'{w} m','reaches',len(s)-len(miss),'of',len(s),'missing',miss)
        if w==.70 and lvl<2:
            A=np.full((NZ,NX,3),255,np.uint8);A[free&(L==main)]=[198,224,196];A[g]=[70,64,60];A[(~g)&~(free&(L==main))]=[240,224,200];p=Image.fromarray(A);dr=ImageDraw.Draw(p);[dr.ellipse((at(*c)[1]-4,at(*c)[0]-4,at(*c)[1]+4,at(*c)[0]+4),fill=(200,60,40) if n in miss else (40,90,200)) for n,c in goals.items()];im.paste(p,(0,lvl*NZ))
im.save(R/'.work/doll/walk.png')
