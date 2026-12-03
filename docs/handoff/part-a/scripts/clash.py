import numpy as np, trimesh
from servos import assemble_servos
G=37.0
M=trimesh.load('M_intake_duct.stl'); T3=trimesh.load('tube003.stl')
pq=trimesh.proximity.ProximityQuery(M)
worst={}
for ay in (-10,0,10):
  for ax in (-10,0,10):
    o,i,t,sf,sr=assemble_servos(ay,ax)
    tt=T3.copy(); R=trimesh.transformations.rotation_matrix
    # TVC-003 tube: pivots like the V8 tube (axis X then axis Y) about the gimbal point
    tt.apply_translation((0,0,-G)); tt.apply_transform(R(np.radians(ax),(1,0,0))); tt.apply_transform(R(np.radians(ay),(0,1,0))); tt.apply_translation((0,0,G))
    for n,m in (('outer',o),('inner',i),('fixed',sf),('riding',sr),('tube003',tt)):
      mm=m.copy()
      if n!='tube003': mm.apply_translation((0,0,G))
      p=np.vstack([mm.vertices, mm.triangles.mean(1)])
      p=p[(p[:,2]>45)&(p[:,2]<112)&(np.hypot(p[:,0],p[:,1])<40)]; p=p[::max(1,len(p)//3000)]
      if not len(p): continue
      d=pq.signed_distance(p)    # >0 inside M
      worst[n]=max(worst.get(n,-99), d.max())
for n,v in worst.items(): print(f'{n:8s} deepest point {"INSIDE" if v>0 else "clear"}: {"%.2f mm into M" % v if v>0 else "min gap %.2f mm" % -v}')
