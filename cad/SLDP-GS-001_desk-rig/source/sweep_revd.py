"""Rev D clearance check (cloud copy): rocket (ST-008 + TVC-002 servos) + collar + bearings vs middle ring, and the middle
ring (+ its bearings) vs outer ring/arm/base, through +/-29 deg; stop contact angles. Same method as sweep_check.py."""
import sys, os, numpy as np, trimesh
# TVC-002 servo model (servos.py + its STLs) and the ST-008 body STLs in assembly position (A_lower_body.stl, ...)
TVC = os.environ.get('SLDP_TVC002_SRC', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'releases', 'batch-003_2026-11-23', 'SLDP-TVC-002_tvc-mount', 'source'))
sys.path.insert(0, TVC)
from trimesh.collision import CollisionManager
from trimesh.transformations import rotation_matrix as Rm
import importlib.util
here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('LM', os.path.join(here, 'SLDP-GS-001_desk_rig.py')); LM = importlib.util.module_from_spec(spec); spec.loader.exec_module(LM)
cwd = os.getcwd(); os.chdir(TVC); from servos import assemble_servos; tv = assemble_servos(0, 0); os.chdir(cwd)
for m in tv: m.apply_translation((0, 0, 37.0))
ST = os.environ['SLDP_ST008_STL']; L = lambda f: trimesh.load(f)          # export from SLDP-ST-008_rocket_body.py build()
body = [L(f'{ST}/{n}.stl') for n in ('A_lower_body', 'B_avionics_bay', 'C1_coupler', 'C2_interstage_coupler', 'D_upper_body', 'E_nose_cone', 'G_bay_door')]
gf = L(f'{ST}/H_grid_fin.stl')
for k in range(4): g = gf.copy(); g.apply_transform(Rm(np.radians(90 * k), [0, 0, 1])); body.append(g)
collar = trimesh.util.concatenate([L(os.path.join(here, f)) for f in ('gs001_1_collar.stl', 'gs001_hw_rocket.stl')])
middle = trimesh.util.concatenate([L(os.path.join(here, f)) for f in ('gs001_3_middle_ring.stl', 'gs001_hw_middle.stl')])
fixed = trimesh.util.concatenate([L(os.path.join(here, f)) for f in ('gs001_4_outer_ring.stl', 'gs001_5_arm.stl', 'gs001_6_base.stl', 'gs001_hw_outer.stl')])
def dist(a, Ta, b, Tb=np.eye(4)):
    cm = CollisionManager(); cm.add_object('b', b, transform=Tb); return cm.min_distance_single(a, transform=Ta)
rocket0 = trimesh.util.concatenate(body + list(tv))
for P in [float(a) for a in sys.argv[1:]] or [LM.P_USE[0], 222.0, LM.P_Z, LM.P_USE[1]]:
    r = rocket0.copy(); r.apply_translation((0, 0, -P)); RG = trimesh.util.concatenate([r, collar])
    m_in = min(dist(RG, Rm(np.radians(a), [1, 0, 0]), middle) for a in np.arange(-29, 29.1, 2.0))
    m_rig, w = 1e9, None
    for a in np.arange(-29, 29.1, 7.25):
        for b in np.arange(-29, 29.1, 7.25):
            d = dist(RG, Rm(np.radians(b), [0, 1, 0]) @ Rm(np.radians(a), [1, 0, 0]), fixed)
            if d < m_rig: m_rig, w = d, (a, b)
    print(f'pivot {P:.0f}: rocket+collar vs middle ring {m_in:.1f} mm; vs outer ring/arm/base {m_rig:.1f} mm at {w}', flush=True)
print(f'middle ring vs outer ring/arm (+/-29): {min(dist(middle, Rm(np.radians(b), [0, 1, 0]), fixed) for b in np.arange(-29, 29.1, 1.0)):.2f} mm', flush=True)
r = rocket0.copy(); r.apply_translation((0, 0, -LM.P_Z)); RG = trimesh.util.concatenate([r, collar])
for name, A, B, ax in (('inner', RG, middle, [1, 0, 0]), ('outer', middle, fixed, [0, 1, 0])):
    for sgn in (1, -1):
        hit = next((a for a in np.arange(28.0, 36.0, 0.25) if dist(A, Rm(np.radians(sgn * a), ax), B) < 0.05), None)
        print(f'stop {name} {"+" if sgn > 0 else "-"}: contact at {hit} deg', flush=True)
