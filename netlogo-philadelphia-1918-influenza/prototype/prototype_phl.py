"""
Simplified Python prototype of the Philadelphia 1918 rules (no crowd multiplier),
used to choose the NetLogo model's default settings.

Usage: python prototype_phl.py transmission_prob parade_day closure_day closure_effect [daily_travel]
Use 0 for parade_day or closure_day to switch the parade or closures off.
Example: python prototype_phl.py 0.15 11 16 0.5
"""
import numpy as np, sys
from collections import defaultdict
a=sys.argv; rng=np.random.default_rng(1)
p=float(a[1]); parade=int(a[2]); closure=int(a[3]); eff=float(a[4]); travel=float(a[5]) if len(a)>5 else 6
N=round(1823779/500); H=rng.integers(-25,26,(N,2)).astype(float)
st=np.zeros(N,int); st[rng.choice(N,20,replace=False)]=2; dead=0
lat,inf,cfr=1.5,3.0,0.02; peak=(0,0)
for day in range(1,200):
    closed = closure>0 and closure<=day<closure+30
    mult=1.0; pos=H.copy()
    if day==parade:
        att=rng.random(N)<0.11
        pos[att,0]=rng.uniform(-1.5,1.5,att.sum()); pos[att,1]=rng.uniform(-10.5,10.5,att.sum())
        rest=~att
    else: rest=np.ones(N,bool)
    tr=travel*(1-eff) if closed else travel
    ang=rng.uniform(0,2*np.pi,N); r=rng.uniform(0,tr,N)
    pos[rest,0]+=(r*np.cos(ang))[rest]; pos[rest,1]+=(r*np.sin(ang))[rest]
    pos=np.clip(pos,-25.49,25.49)
    pp=p*(1-eff) if closed else p
    I=np.where(st==2)[0]; S=np.where(st==0)[0]
    g=defaultdict(list)
    for j in S: g[(int(np.floor(pos[j,0])),int(np.floor(pos[j,1])))].append(j)
    newE=set()
    for i in I:
        cx,cy=int(np.floor(pos[i,0])),int(np.floor(pos[i,1]))
        for dx in (-1,0,1):
            for dy in (-1,0,1):
                for j in g.get((cx+dx,cy+dy),()):
                    if j not in newE and (pos[j,0]-pos[i,0])**2+(pos[j,1]-pos[i,1])**2<=1 and rng.random()<pp: newE.add(j)
    st[list(newE)]=1
    E=st==1; I=st==2
    toI=E&(rng.random(N)<1/lat); toR=I&(rng.random(N)<1/inf)
    st[toI]=2; d=toR&(rng.random(N)<cfr); st[toR]=3; st[d]=4
    ni=(st==2).sum()
    if ni>peak[0]: peak=(ni,day)
    if ((st==1)|(st==2)).sum()==0: break
print(a[1:],'attack',round(((st==3)|(st==4)).mean(),3),'deaths/100k',round((st==4).sum()/N*1e5),'peak',peak,'end',day)
