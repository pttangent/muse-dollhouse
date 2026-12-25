"""Cuts the harvested carriages into single pieces of furniture.
Each piece: origin under its middle, its own front towards +z, metres.  -> .work/doll/lib/*.npz"""
import sys,re,shutil;sys.path.insert(0,__file__.rsplit('/',1)[0])
from raw import *
from math import pi,cos,sin
OUT=W.parent/'lib';MAPS=W.parent/'maps';OUT.mkdir(exist_ok=True);MAPS.mkdir(exist_ok=True)
MAT=[('walnut|Bookmatched|^oak|^stain','wood'),('pulp|Varnished paper|Offset ink|Hand lacquered|celluloid|Painted grille','paper'),('rubber · |Vulcanised','rubber'),('Hard rubber|Phenolic','bakelite'),('Washed cotton|canvas|ticking|piping|flannel|cotton squares|Pillow','cloth'),('ABS|MeshStandardMaterial','abs'),
 ('Stove enamel|Aluminium enamel','enamel'),('aluminium$|Brushed','alu'),('chrome','chrome'),('Nickel|Tin plate','nickel'),('brass','brass'),('steel','steel'),('foil|film','foil'),('Gloss|Physical','polish'),('PVC','vinyl'),('mohair|guard fibres','fur'),('CRT','crt'),('MeshBasic|parchment|glass|acrylic|Alabaster|bulb|Emerald|Frosted','shade'),('LED','led'),('objective|glazing|soda','glass')]
def mat(m,ob):
    n=m['name'] or m['type']
    if 'jar' in ob['path'] or 'Canning' in ob['path']:return 'glass'
    for r,k in MAT:
        if re.search(r,n):return k
    return 'abs'
def take(R,room,name,path='.',box=None,yaw=0,no=None,own=False,up=0,keep=None):
    parts={};M0=None
    for o in R:
        if not re.search(path,o['path']) or (no and re.search(no,o['path'])):continue
        for i in range(len(o['M'])):
            P,N=world(o,i);F=o['F']
            if own and M0 is None:M0=o['M'][i]
            if box is not None:
                l=islands(P,F);n=l.max()+1;c=P[F].mean(1);cnt=np.bincount(l,minlength=n);cen=np.stack([np.bincount(l,c[:,k],n) for k in range(3)],1)/np.maximum(cnt,1)[:,None]
                b=np.array(box,float).reshape(3,2);ok=((cen>=b[:,0])&(cen<=b[:,1])).all(1);F=F[ok[l]]
            if not len(F):continue
            for g in (o['groups'] if len(o['mats'])>1 else [None]):
                m=o['mats'][g['materialIndex'] if g else 0];f=F if g is None else F
                k=mat(m,o);C=o['C']*np.array(m['color'] or [1,1,1])[:3]
                U=o['U'].copy()
                if m['map']:
                    q=f"r{room}_{m['map']}"
                    if not (MAPS/q).exists():shutil.copy(W/str(room)/m['map'],MAPS/q)
                    if m['rep']:U=U*np.array(m['rep'][:2])+np.array(m['rep'][2:4])
                    k=k+'|'+q
                u,inv=np.unique(f,return_inverse=True);parts.setdefault(k,[]).append((P[u],N[u],U[u],C[u],inv.reshape(-1,3)))
                break
    if not parts:print('NOTHING',name);return
    if own:
        a=M0[:3,2];yaw=np.arctan2(a[0],a[2])
    c,s=cos(-yaw),sin(-yaw);Ry=np.array([[c,0,s],[0,1,0],[-s,0,c]]);A=np.concatenate([p[0] for v in parts.values() for p in v])@Ry.T
    lo,hi=A.min(0),A.max(0);o0=np.array([(lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2]);D={};t=0
    for k,v in parts.items():
        n=0;q=[[],[],[],[],[]]
        for P,N,U,C,F in v:
            for a,b in zip(q,(P@Ry.T-o0,N@Ry.T,U,C,F+n)):a.append(b)
            n+=len(P)
        q=[np.concatenate(a) for a in q];t+=len(q[4])
        for a,b,ty in zip('PNUCF',q,(np.float32,)*4+(np.int32,)):D[k+'/'+a]=b.astype(ty)
    np.savez_compressed(OUT/(name+'.npz'),size=hi-lo,**D);print(f'{name:14s}',np.round(hi-lo,3),t)
B=lambda c,s:[v for i in range(3) for v in (c[i]-s[i]/2,c[i]+s[i]/2)]
if __name__=='__main__':
    R=load(5);T=lambda n,*a,**k:take(R,5,n,*a,**k)
    for n,p in (('tv','^Stereo/'),('redtv','^Portable/'),('boombox','^Boombox/'),('vcr','^RecordDeck/'),('pc','^Desktop/'),('keys','^Keyboard/'),('console','^Console/'),('lcd','^LCD/')):T(n,p,own=True)
    T('speaker','^Speaker/',B((2.129,.9,-2.872),(.4,.6,.4)),own=True);T('pad','^Controller/',B((.733,.05,1.413),(.4,.3,.24)),own=True);T('cart','^Cart/',None,own=True) if 0 else None
    T('mouse','^Desk · peripherals',B((1.875,.79,-2.046),(.2,.08,.2)),yaw=-1.432)
    T('worklamp','^Nickel work lamp',yaw=-pi/2);T('bear','^First birthday',yaw=1.2);T('biplane','Suspended biplane');T('planets','^Suspended planets')
    T('saturnv','^SaturnV');T('shuttle','^Columbia');T('eagle','^Eagle');T('rover','^Pathfinder|Six wheels|Knurled',no='Rolling contact');T('fan','^Oscillating floor fan',yaw=0);T('refractor','^Christmas 1994',yaw=.114)
    T('bed','^Bed wood|^bed-|^Soft pillow|^Cotton welt',B((-1.8,.5,-1.7),(2.6,2,3.6)),yaw=0);T('shirt','^Plaid overshirt',yaw=0)
    T('globe','globe ·|display shelves (wood|steel|paint)',B((-2.515,1.56,.56),(.31,.33,.31)),yaw=pi/2)
    T('rocket','display shelves',B((-2.25,.86,2.145),(.17,.36,.17)));T('rocket2','display shelves',B((-2.49,1.56,.85),(.15,.34,.15)))
    T('jeep','display shelves',B((-2.26,.755,2.37),(.24,.1,.2)));T('jeep2','display shelves',B((-1.93,.755,1.85),(.2,.1,.22)))
    for i,z in enumerate((1.93,2.08,2.24)):T(f'car{i}','display shelves',B((-2.44,.745,z),(.12,.07,.13)))
    T('jar','Canning|display shelves',B((2.16,.71,1.24),(.12,.22,.12)));T('cube','display shelves',B((-2.48,1.45,1.0),(.12,.1,.12)))
    T('orrery','display shelves',B((-2.49,1.85,.55),(.26,.28,.32)));T('nightlamp','parchment|Lamps from home',B((-2.08,1.1,.51),(.6,.95,.6)))
    T('banker','Emerald|Lamps from home',B((-2.23,1.15,-4.53),(.34,.6,.36)),yaw=pi/2);T('mushroom','mushroom|Lamps from home',B((2.1,1.0,-13.02),(.36,.5,.36)))
    T('sconce','Frosted bell|Lamps from home',B((-1.63,2.0,-7.6),(.4,.6,.5)));T('ceiling','Milk glass|Ceiling fixtures',B((0,2.95,3.28),(.6,.5,.6)))
    T('chair','^School desk',B((1.4,.5,-2.1),(.75,1.2,.85)),yaw=1.2);T('backpack','belongings',B((1.03,.25,-1.4),(.6,.6,.6)),yaw=-1.05);T('shoes','belongings',B((-.92,.08,.73),(.4,.2,.4)),yaw=.34)
    T('train','steam train|steam-train|child toys',B((.0,.1,.4),(3,.5,3)));T('clock','Westfield|hand$|Quartz sec|Pins, tabs',B((-2.6,1.9,-.1),(.4,.9,.9)),yaw=pi/2)
    T('stool','^Basement workshop',B((-1.532,.24,-8.188),(.46,.52,.46)));T('jarfruit','^Summer reading',B((0,0,0),(.1,.1,.1))) if 0 else None
    T('telescope_chart','^Clippings',B((-2.71,1.83,-9.63),(.1,.95,.85)),yaw=pi/2)
    for n,c,s in (('poster_a',(-2.71,1.81,-1.39),(.06,1.5,2.05)),('poster_b',(-2.71,2.01,-5.06),(.06,1.1,1.12)),('poster_c',(-2.71,1.66,-8.14),(.06,1.1,.6)),('poster_d',(-2.72,1.89,-10.43),(.05,.86,.79)),('poster_e',(-2.72,2.0,-13.43),(.05,1.2,.92))):T(n,'^Clippings|Pins, tabs',B(c,s),yaw=pi/2)
    for n,c,s in (('poster_f',(2.71,1.86,-4.79),(.06,.84,.92)),('poster_g',(2.71,2.13,2.54),(.06,.8,.65)),('poster_h',(2.71,1.78,-12.29),(.05,.8,.6)),('poster_i',(2.71,1.83,1.88),(.05,.75,.57))):T(n,'^Clippings|Pins, tabs',B(c,s),yaw=-pi/2)
    np.savez(OUT/'_books.npz',0) if 0 else None
    R=load(3);T=lambda n,*a,**k:take(R,3,n,*a,**k);T('duck','^小鴨');T('folded','^疊好的衣服');T('ring','^泳圈');T('rattan','^藤椅')
    R=load(7);T=lambda n,*a,**k:take(R,7,n,*a,**k);R=[o for o in R if not re.search('影子|網頁',o['path']) and not any(m['type']=='ShaderMaterial' for m in o['mats'])]
    T('bluepc','^computer/',yaw=-pi/2);T('bluephone','^phone-base/|^phone-hand/',yaw=0);T('mouse','^滑鼠')
