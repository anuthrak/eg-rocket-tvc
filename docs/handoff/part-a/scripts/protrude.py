import numpy as np, trimesh, servos as S
G=37.0; RI=38.1; RO=39.3
def env(which, horn_only, ays=np.linspace(-10,10,11), axs=np.linspace(-10,10,11)):
    P=[]
    for ay in ays:
      for ax in axs:
        sm=S.servo_local(-S.RATIO*ay if which=='fixed' else S.RATIO*ax)
        # split: horn = last 12 verts? rebuild separately instead
        horn=trimesh.creation.box((S.HORN_L,S.HORN_W,S.HORN_T),trimesh.transformations.translation_matrix((S.HORN_L/2-2,0,S.HUB_TOP-S.HORN_T/2)))
        horn.apply_transform(trimesh.transformations.rotation_matrix(np.radians(-S.RATIO*ay if which=='fixed' else S.RATIO*ax),(0,0,1)))
        horn.apply_translation((S.SHAFT_OFF,0,0))
        m=horn if horn_only else trimesh.util.concatenate(S.servo_local(0).split(only_watertight=False)[:4]) if False else (horn if horn_only else sm)
        if not horn_only:
            # body = servo minus horn: use parts list of servo_local(0) minus horn by rebuilding
            body=trimesh.util.concatenate([trimesh.creation.box((S.L,S.W,S.HB),trimesh.transformations.translation_matrix((0,0,S.HB/2))),
              trimesh.creation.box((S.TAB_L,S.W,S.TAB_T),trimesh.transformations.translation_matrix((0,0,S.TAB_Z+S.TAB_T/2))),
              trimesh.creation.cylinder(S.DOME_R,S.DOME_H-S.HB,transform=trimesh.transformations.translation_matrix((S.SHAFT_OFF,0,(S.HB+S.DOME_H)/2))),
              trimesh.creation.cylinder(S.HUB_R,S.HUB_TOP-S.DOME_H,transform=trimesh.transformations.translation_matrix((S.SHAFT_OFF,0,(S.DOME_H+S.HUB_TOP)/2)))])
            m=body
        m=m.copy(); m.apply_transform(S.FIX if which=='fixed' else S.RIDE)
        Ry=trimesh.transformations.rotation_matrix(np.radians(ay),(0,1,0)); Rx=trimesh.transformations.rotation_matrix(np.radians(ax),(1,0,0))
        if which=='riding': m.apply_transform(Ry)
        p=np.vstack([m.vertices,m.triangles.mean(1)])+[0,0,G]; P.append(p)
    P=np.vstack(P); r=np.hypot(P[:,0],P[:,1]); o=P[r>RI]
    if not len(o): return 'stays inside the bore (r max %.1f)'%r.max()
    a=np.degrees(np.arctan2(o[:,1],o[:,0]))%360; ro=np.hypot(o[:,0],o[:,1])
    return 'outside: r max %.1f (%.1f mm past OD), z %.1f..%.1f, %.0f..%.0f deg'%(ro.max(),ro.max()-RO,o[:,2].min(),o[:,2].max(),a.min(),a.max())
for w in ('fixed','riding'):
    print(w,'BODY :',env(w,False)); print(w,'HORN :',env(w,True))
