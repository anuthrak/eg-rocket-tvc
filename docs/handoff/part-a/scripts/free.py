import numpy as np
from servos import assemble_servos
G=37.0
zs=np.arange(44,106,4.0); nb=24
occ=np.full((len(zs),nb),99.0); who=np.empty((len(zs),nb),dtype=object)
# also: parts within 24.5 mm of the pivot above z 46 (spherical cup zone), excluding the tube
cupmin=99
for ay in np.linspace(-10,10,9):
  for ax in np.linspace(-10,10,9):
    o,i,t,sf,sr=assemble_servos(ay,ax)
    for n,m in (('outer',o),('inner',i),('fixed',sf),('riding',sr)):
      p=np.vstack([m.vertices,m.triangles.mean(1)])+[0,0,G]
      r=np.hypot(p[:,0],p[:,1]); a=((np.degrees(np.arctan2(p[:,1],p[:,0]))%360)//(360/nb)).astype(int)
      for k,z in enumerate(zs):
        s=(p[:,2]>=z-2)&(p[:,2]<z+2)
        for b in np.unique(a[s]):
          rr=r[s][a[s]==b].min()
          if rr<occ[k,b]: occ[k,b]=rr; who[k,b]=n
      d=np.linalg.norm(p-[0,0,G],axis=1); s=(p[:,2]>46)
      if s.any(): cupmin=min(cupmin,d[s].min())
print('ang:'+''.join(f'{int(b*360/nb):>6}' for b in range(nb)))
for k,z in enumerate(zs):
  print(f'z{z:5.0f}'+''.join(f'{occ[k,b]:6.1f}' for b in range(nb)), ' min %.1f by %s'%(occ[k].min(), who[k][occ[k].argmin()]))
print('closest non-tube part to pivot above z46: %.1f'%cupmin)
