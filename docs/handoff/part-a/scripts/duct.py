"""Part A Rev G, duct variant: internal intake duct M from the vents straight to the motor-tube mouth.
No covers: the servo openings stay as they are, but the bay is no longer the fan's air path.
Lip = sphere R24 about the gimbal point (tube rim swings on R22.41, nearest gimbal part above the rim R22.8),
so the gap to the rim stays ~1.6 mm at every gimbal angle. Neck outer R20.6 up to z 86 (inner-gimbal tower
R22.1 to z 84, fixed servo R>=21.2), cone to the wall by z 100, rim z 100-108 under the vents (z 110-166)."""
import importlib.util, numpy as np, cadquery as cq
spec = importlib.util.spec_from_file_location('B', 'body.py'); B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
B.VENT_L, B.VENT_Z = 56.0, 138.0
G, RL = B.GIMBAL_Z, 24.0                  # gimbal point, lip sphere radius
SCREW_Z, SCREW_ANGS = 104.0, (20, 140, 260)
A = B.tube(B.A_LEN, 0)
for ang in B.STRAKE_ANGLES: A = A.union(B.strake(ang))
for ang in (0, 180): A = A.cut(B.hole(G, ang))
for ang in (45, 225): A = A.cut(B.hole(G - 0.5, ang))
for ang in (0, 90, 180, 270): A = A.cut(B.slot(B.VENT_Z, ang, B.VENT_L, B.VENT_W))
A = A.cut(B.radial(B.prism(B.NOTCH_W, -20, B.NOTCH_TOP, B.NOTCH_R), B.NOTCH_ANG))
A = A.cut(B.radial(B.prism(B.WIN_W, B.WIN_Z0, B.WIN_Z1, B.WIN_R), B.WIN_ANG))
A = B.joint_holes(A, [B.Z_AB - B.JOINT_HOLE])
for ang in SCREW_ANGS: A = A.cut(B.hole(SCREW_Z, ang))                       # M3 x 6 into the duct rim

sph = [(r, G + np.sqrt(RL ** 2 - r ** 2)) for r in np.linspace(15.0, 19.0, 9)]   # lip underside, exit ID 30
prof = sph + [(19.0, 54.0), (20.6, 55.5), (20.6, 86.0), (38.0, 100.0), (38.0, 108.0), (36.4, 108.0),
              (36.4, 101.3), (19.0, 87.4), (19.0, 62.0), (15.0, 56.6)]
M = B.rev([(float(r), float(z)) for r, z in prof])
M = M.cut(B.radial(B.prism(10.0, 100.5, 108.5, 2.0, x0=30.0, depth=12.0), 320))     # wire pass in the rim (seal with putty)
for ang in SCREW_ANGS: M = M.cut(B.hole(SCREW_Z, ang, B.PILOT_D))

if __name__ == '__main__':
    for n, s in (('A_lower_body_revG_duct', A), ('M_intake_duct', M)):
        cq.exporters.export(s, n + '.stl', tolerance=0.05, angularTolerance=0.1); cq.exporters.export(s, n + '.step')
        print(n, s.val().isValid(), round(s.val().Volume() / 1000 * B.PLA, 1), 'g PLA (solid)')
    A_exit = np.pi * 15 ** 2; print('exit area', round(A_exit), 'mm2; neck ID 38 area', round(np.pi * 19 ** 2), '; vents', round(4 * (12 * 44 + np.pi * 36)))
