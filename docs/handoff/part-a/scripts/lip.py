import numpy as np
from servos import assemble_servos
G=37.0; P=[]
for ay in np.linspace(-10,10,9):
  for ax in np.linspace(-10,10,9):
    o,i,t,sf,sr=assemble_servos(ay,ax)
    for m in (o,i,sf,sr):
      p=np.vstack([m.vertices,m.triangles.mean(1)])+[0,0,G]; P.append(p)
P=np.vstack(P); r=np.hypot(P[:,0],P[:,1]); d=np.linalg.norm(P-[0,0,G],axis=1)
for r0,r1 in ((15,19),(15,20),(15,21),(14,22)):
  s=(r>=r0-1)&(r<=r1+1)&(P[:,2]>G)
  print(f'r {r0}-{r1}: part distances from pivot in band: max {d[s].max():.1f}; parts beyond 22: ', np.round(np.sort(d[s][d[s]>22])[:5],1))
# tube (TVC-003) rim: ID 32 / OD 35 at z 51, max distance
print('tube rim dist', np.hypot(17.5,14).round(2), np.hypot(16,14).round(2))
s=(P[:,2]>G)&(r<26); print('highest part z within r<26:', P[s,2].max().round(1))
