"""The toilet and the paper from the cubicle of carriage 06, without the flood."""
import sys,numpy as np;from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'blender'))
import trauma_room as T,trauma_kit as K
T.stall();C=T.G['STALL'];D={};lo=np.full(3,9e9);hi=-lo;t=0;parts={}
print(C)
from collections import Counter
for (tag,mat,P,F) in K.LOG:print(tag,mat,np.round(P.min(0),2),np.round(P.max(0),2),len(F)) if len(F)>250 else None
yy=[];A={}
for tag,mat,P,F in K.LOG:
    if tag=='stall#1:toilet':A.setdefault(mat,[]).append((P,F))
for (kind,mat),b in K.parts.items():
    for i,P in enumerate(b['P']):
        for m,v in A.items():
            for Q,F in v:
                if Q is P:parts.setdefault(mat,[]).append((P,b['N'][i],b['U'][i],b['C'][i],F))
Q=np.concatenate([p[0] for v in parts.values() for p in v]);lo,hi=Q.min(0),Q.max(0);o=np.array([(lo[0]+hi[0])/2,0,lo[2]]);D={}
for k,v in parts.items():
    n=0;q=[[],[],[],[],[]]
    for P,N,U,C,F in v:
        for a,b in zip(q,(P-o,N,U,C,F+n)):a.append(b)
        n+=len(P)
    for a,b,ty in zip('PNUCF',[np.concatenate(a) for a in q],(np.float32,)*4+(np.int32,)):D[k+'/'+a]=b.astype(ty)
np.savez_compressed(R/'.work/doll/lib/toilet.npz',size=hi-lo,**D);print('toilet',hi-lo,list(parts))
