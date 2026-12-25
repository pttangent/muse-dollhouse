"""Reads what harvest.mjs wrote; prints where the loose parts of a mesh are."""
import json,numpy as np
from pathlib import Path
W=Path(__file__).resolve().parents[2]/'.work/doll/harvest'
def load(room):
    d=W/str(room);L=json.load(open(d/'list.json'));B=np.memmap(d/'data.bin',np.uint8,'r')
    f=lambda a,t:None if not a else np.frombuffer(B[a[0]:a[0]+a[1]*4].tobytes(),t)
    out=[]
    for o in L:
        P=f(o['p'],np.float32).reshape(-1,3).astype(float);N=f(o['nn'],np.float32);N=np.zeros_like(P) if N is None else N.reshape(-1,3).astype(float)
        U=f(o['uv'],np.float32);U=np.zeros((len(P),2)) if U is None else U.reshape(-1,2).astype(float);C=f(o['c'],np.float32);C=np.ones((len(P),3)) if C is None or not o['mats'][0].get('vc') else C.reshape(-1,3).astype(float)
        F=f(o['i'],np.uint32);F=np.arange(len(P)) if F is None else F.astype(np.int64);F=F.reshape(-1,3);M=f(o['m'],np.float32).reshape(-1,4,4).transpose(0,2,1).astype(float)
        out.append(dict(path=o['path'],name=o['name'],mats=o['mats'],groups=o['groups'],P=P,N=N,U=U,C=C,F=F,M=M,vis=o['vis']))
    return out
def world(o,i=0):
    A=o['M'][i];P=o['P']@A[:3,:3].T+A[:3,3];N=o['N']@np.linalg.inv(A[:3,:3]);return P,N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
def islands(P,F):
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc
    _,q=np.unique(np.round(P*2e4).astype(np.int64),axis=0,return_inverse=True);q=q.ravel();n=q.max()+1;G=q[F]
    _,l=cc(coo_matrix((np.ones(len(G)*2),(np.r_[G[:,0],G[:,1]],np.r_[G[:,1],G[:,2]])),(n,n)),False);return l[G[:,0]]
