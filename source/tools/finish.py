"""What everything is made of, for Blender and for the browser alike -> dollhouse/src/finish.json
name: tile, repeats per metre, roughness, metalness, bump + o: fuzz, thr(ough), cc (lacquer), em(ission), kind"""
import json,numpy as np;from pathlib import Path;from PIL import Image
R=Path(__file__).resolve().parents[1];M={}
def m(n,t=None,rep=1,r=.5,k=0,b=1,**o):
    for x in n.split():M[x]=dict(t=t,rep=rep,r=r,m=k,b=b,**o)
m('oak','oak',1/2.16,.40,b=.9);m('deck','deck',1,.72);m('oakwood','wood',1/.9,.40,b=.8);m('wood','wood',1/.9,.33,b=.7);m('deckwood','wood',1/.7,.70);m('birch','wood',1/.6,.6,b=.4);m('bark','wood',5,.85,b=2)
m('lime','lime',1/1.6,.86,b=1.2);m('clouds','clouds',1/1.73,.80);m('ground','lime',1/3.,.92,b=.5);m('terrazzo','terrazzo',1/1.2,.24,b=.7)
m('carpet','carpet',1/1.15,.96,fuzz=.22);m('runner','carpet',1/.8,.96,fuzz=.2);m('kilim','kilim',1,.95,fuzz=.12);m('coir','earth',9,.95,fuzz=.2)
m('paint','paint',4,.42);m('iron','metal',4,.42,.75);m('steel metal','metal',4,.28,1);m('chrome','metal',4,.09,1,.6);m('brass','metal',4,.25,1);m('nickel','metal',4,.17,1,.7);m('alu','metal',4,.36,1,1.3);m('copper','metal',4,.24,1);m('zinc','metal',3,.46,.85);m('foil','crease',9,.33,.86,2);m('foilprint',None,1,.32,.7)
m('cloth cotton jersey flannel','jersey',4,.92,fuzz=.25);m('linen','linen',3,.90,fuzz=.22);m('sofacloth','boucle',2.6,.95,fuzz=.32);m('boucle','boucle',3,.96,fuzz=.4);m('knit','boucle',4.5,.96,b=1.3,fuzz=.4);m('tweed','tweed',4,.93,fuzz=.25);m('terry','terry',5,.96,b=1.3,fuzz=.4);m('felt','boucle',9,.95,fuzz=.6);m('fur','boucle',6,.95,fuzz=.55);m('webbing','jersey',14,.8,fuzz=.1);m('fringe',None,1,.95,fuzz=.2)
m('sheer','linen',3,.92,fuzz=.1,thr=.55,a=.86)
m('clay','lime',2,.82,b=1.4);m('glaze','paint',3,.11,b=.4,cc=.6);m('ceramic','paint',2,.055,b=.25);m('tile','paint',3,.12,b=.8);m('enamel','paint',3,.16,b=.2,cc=.6);m('enamelin','paint',3,.4);m('polish','paint',4,.16,b=.4);m('vinyl','paint',5,.36);m('abs','paint',6,.40,b=1.3);m('bakelite','paint',4,.20,b=.5);m('rubber','paint',5,.58,b=1.4);m('ebony',None,1,.12);m('oven',None,1,.05);m('mirror',None,1,.015,1)
m('earth','earth',4,.96,b=1.6);m('cork','cork',8,.9);m('cane',None,1,.55);m('leaf','leaf',1,.38,thr=.34);m('leafstem',None,1,.5);m('lawn',None,1,.6,thr=.45);m('flora',None,1,.55,thr=.45,kind='flora')
m('bookcloth','linen',7,.72,b=.8);m('page','paper',10,.85);m('paper','paper',10,.80);m('ink',None,1,.8)
m('glass pane',None,1,.02,kind='glass',a=.10);m('water bathwater',None,1,.02,kind='glass',a=.35);m('gel gelcord gelsoap',None,1,.10,kind='gel',a=.42);m('foam',None,1,.6,thr=.3)
m('coffee soup',None,1,.12);m('biscuit crust','lime',9,.75,b=1.6);m('veg fruit','paint',6,.24);m('grain','earth',12,.9)
m('lit',None,1,.4,em=[58,37,17]);m('lantern','crease',4,.9,em=[5.2,3.5,1.75]);m('shade',None,1,.6,em=[7.5,4.6,2.0]);m('ledv',None,1,.4,em=[9.,2.2,22.]);m('ledc',None,1,.4,em=[1.2,11.,19.]);m('ledled',None,1,.4,em=[3.5,.5,.2]);m('marquee',None,1,.3,em=[3.2,2.2,.9]);m('rugplain','boucle',3,.96,fuzz=.35);m('greenglass',None,1,.12,em=[.55,1.75,.75]);m('jute','jersey',9,.95,b=1.4,fuzz=.2);m('opal',None,1,.3,em=[8.0,5.9,3.4]);m('frost','crease',8,.5,em=[.55,.52,.46]);m('led',None,1,.3,em=[1.6,1.2,.3]);m('screen',None,1,.08,em=[2.6,2.6,2.6],kind='screen')
G={}
for t in {v['t'] for v in M.values() if v['t']}:
    a=np.asarray(Image.open(R/f'public/tex/{t}.jpg').convert('RGB')).reshape(-1,3)[::11]/255;a=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).mean(0);G[t]=1. if t in('oak','deck','terrazzo','carpet','clouds','kilim') else round(1/float(a.mean()),3)
    M_=a*G[t];G[t]=[G[t],*[round(float(x),3) for x in M_]]
json.dump(dict(tiles=G,mats=M),open(R/'src/finish.json','w'),indent=0);print(G)
