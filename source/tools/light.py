"""The denoised charts as pictures. Light: (v/16)^(1/4). Lamps: all of them together, and four pictures that say
how much of it each switch is answerable for (square root of the share, three switches to a picture)."""
import numpy as np;from PIL import Image;from pathlib import Path;R=Path(__file__).resolve().parents[2];W=R/'.work/doll/final';O=R/'dollhouse/public'
g8=lambda a:Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8));pk=lambda a:np.clip(a/16,0,1)**.25;half=lambda a:a.reshape(a.shape[0]//2,2,a.shape[1]//2,2,-1).mean((1,3))
def save(n,a,q=92):g8(a).save(O/n,quality=q,method=5);return (O/n).stat().st_size>>10
d=np.load(W/'day_clean.npy').astype(np.float32)[::-1];print('day',save('day.webp',pk(d),93),save('day-2k.webp',pk(half(d))),'KB')
L=[np.maximum(0,np.load(W/f'lamp{g}_clean.npy').astype(np.float32)[::-1]) for g in range(12)];t=sum(L);print('lamps',save('lamp.webp',pk(t),93),save('lamp-2k.webp',pk(half(t))),'KB')
w=np.stack([l@np.array([.3,.55,.15],np.float32) for l in L],-1);w=(w+2e-5)/(w.sum(-1,keepdims=True)+2.4e-4);print('shares',[save(f'share{k}.webp',np.sqrt(w[...,k*3:k*3+3]),91) for k in range(4)],[save(f'share{k}-2k.webp',np.sqrt(half(w[...,k*3:k*3+3])),88) for k in range(4)],'KB')
