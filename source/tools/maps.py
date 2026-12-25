"""Only the pictures the house really uses, small enough for a page -> dollhouse/public/maps"""
import sys,json;from pathlib import Path;from PIL import Image
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'dollhouse/blender'))
import house as Q
Q.build(4096);n=0;O=R/'dollhouse/public/maps';keep=set()
for k in Q.K.parts:
    if k[1].startswith('img:'):
        f=k[1].split(':')[1];i=Image.open(R/'.work/doll/maps'/f);i.thumbnail((1024,1024),Image.LANCZOS);a='A' in i.getbands() and i.getchannel('A').getextrema()[0]<250;o=O/(Path(f).stem+'.webp');i.convert('RGBA' if a else 'RGB').save(o,quality=88,method=5);n+=o.stat().st_size;keep.add(o.name)
i=Image.open(R/'.work/doll/flora/skin.png');i.save(O/'skin.webp',quality=90);keep.add('skin.webp')
for p in O.glob('*.webp'):
    if p.name not in keep:p.unlink()
print(len(keep),'maps',n>>10,'KB');print(sorted({k[1] for k in Q.K.parts if k[1].startswith(('img:','screen'))}))
