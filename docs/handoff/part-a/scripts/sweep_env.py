import numpy as np
from servos import assemble_servos
G=37.0; RI=38.1
res={}
for ay in np.linspace(-10,10,9):
  for ax in np.linspace(-10,10,9):
    o,i,t,sf,sr=assemble_servos(ay,ax)
    for n,m in (('fixed',sf),('riding',sr),('tube',t),('inner',i)):
      v=m.vertices.copy(); v[:,2]+=G
      r=np.hypot(v[:,0],v[:,1]); a=np.degrees(np.arctan2(v[:,1],v[:,0]))%360
      out=r>RI
      d=res.setdefault(n,dict(rmax=0,zmin=1e9,zmax=-1e9,amin=[],zmin_in=1e9))
      d['rmax']=max(d['rmax'],r.max())
      if out.any():
        d['zmin']=min(d['zmin'],v[out,2].min()); d['zmax']=max(d['zmax'],v[out,2].max()); d['amin']+=list(a[out])
      inring=r>25.5
      if inring.any(): d['zmin_in']=min(d['zmin_in'],v[inring,2].min())
for n,d in res.items():
  a=np.array(d['amin'])
  print(n, 'rmax %.1f'%d['rmax'], 'outside z %.1f..%.1f'%(d['zmin'],d['zmax']) if len(a) else '', 'ang %.0f..%.0f'%(a.min(),a.max()) if len(a) else '', 'zmin(r>25.5) %.1f'%d['zmin_in'])
