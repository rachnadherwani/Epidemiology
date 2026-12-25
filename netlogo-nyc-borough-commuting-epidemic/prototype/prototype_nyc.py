"""
Python prototype of the NYC borough commuting SEIR rules, used to choose the
NetLogo model's default settings.

Usage: python prototype_nyc.py [seed] [transmission_prob] [commute_share]
Example: python prototype_nyc.py 1 0.01 0.25
"""
import numpy as np, sys
rng=np.random.default_rng(int(sys.argv[1]) if len(sys.argv)>1 else 1)
p=float(sys.argv[2]) if len(sys.argv)>2 else 0.012
commute=float(sys.argv[3]) if len(sys.argv)>3 else 0.25
pop={'Bronx':1472654,'Brooklyn':2736074,'Manhattan':1694251,'Queens':2405464,'Staten Island':495747}
box={'Manhattan':(-5,-1,-4,14),'Bronx':(-5,12,16,25),'Queens':(2,24,-6,14),'Brooklyn':(-6,10,-24,-8),'Staten Island':(-28,-14,-28,-14)}
PPA=2000
names=list(pop); agents=[]
def rp(b):
    x0,x1,y0,y1=box[b]; return rng.integers(x0,x1+1), rng.integers(y0,y1+1)
for bi,b in enumerate(names):
    for _ in range(round(pop[b]/PPA)):
        h=rp(b); w=rp('Manhattan') if (b=='Manhattan' or rng.random()<commute) else rp(b)
        agents.append((bi,h,w))
n=len(agents); bor=np.array([a[0] for a in agents]); H=np.array([a[1] for a in agents],float); W=np.array([a[2] for a in agents],float)
st=np.zeros(n,int) # 0S1E2I3R
seed=rng.choice(np.where(bor==names.index('Queens'))[0],10,replace=False); st[seed]=2
lat,inf=2.0,5.0
peak=(0,0)
for day in range(1,366):
    for loc in (W,H):
        pos=loc+rng.random((n,2))-0.5
        I=np.where(st==2)[0]; S=np.where(st==0)[0]
        if len(I)==0: break
        # brute force distance on susceptibles near infectious via grid
        from collections import defaultdict
        g=defaultdict(list)
        for j in S: g[(int(np.floor(pos[j,0])),int(np.floor(pos[j,1])))].append(j)
        newE=set()
        for i in I:
            cx,cy=int(np.floor(pos[i,0])),int(np.floor(pos[i,1]))
            for dx in (-1,0,1):
                for dy in (-1,0,1):
                    for j in g.get((cx+dx,cy+dy),()):
                        if j in newE: continue
                        if (pos[j,0]-pos[i,0])**2+(pos[j,1]-pos[i,1])**2<=1 and rng.random()<p: newE.add(j)
        st[list(newE)]=1
    E=st==1; I=st==2
    toI=E&(rng.random(n)<1/lat); toR=I&(rng.random(n)<1/inf)
    st[toI]=2; st[toR]=3
    ni=(st==2).sum()
    if ni>peak[0]: peak=(ni,day)
    if ((st==1)|(st==2)).sum()==0: break
print('p',p,'commute',commute,'days',day,'attack',round((st==3).mean(),3),'peak',peak,[round(((st==3)&(bor==k)).sum()/(bor==k).sum(),2) for k in range(5)])
