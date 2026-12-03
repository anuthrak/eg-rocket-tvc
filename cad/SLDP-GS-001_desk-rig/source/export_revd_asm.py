"""Rev D rig-only assembly STEP (rig coordinates: pivot at the origin; add P_Z for rocket coordinates), with the 4 bearings,
4 spacers and simplified screws in place."""
import os, importlib.util, cadquery as cq
here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('rig', os.path.join(here, 'SLDP-GS-001_desk_rig.py')); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
C = lambda r, g, b: cq.Color(r, g, b)
P = R.parts(); zm = (R.Z_B0 + R.Z_B1) / 2
a = cq.Assembly(name='SLDP-GS-001 desk rig rev D', loc=cq.Location(cq.Vector(0, 0, R.P_Z)))
for k, nm, col in (('1_collar_half_a', '1 Collar half A', C(.16, .42, .86)), ('1_collar_half_b', '1 Collar half B', C(.16, .42, .86)),
                   ('3_middle_ring', '3 Middle ring rev D', C(.95, .55, .15)), ('4_outer_ring', '4 Outer ring + stub', C(.6, .62, .65)),
                   ('5_arm', '5 Arm', C(.6, .62, .65)), ('6_base', '6 Base', C(.6, .62, .65))):
    a.add(P[k], name=nm, color=col)
a.add(P['2_knob'].rotate((0, 0, 0), (0, 1, 0), -90).translate((R.SPLIT_GAP / 2 + R.LUG_T[0] + 3.0, -R.SCREW_R, zm)), name='2 Clamp knob', color=C(.16, .42, .86))
xh = R.x_mb + R.ENGAGE; yh = R.y_mb + R.GAP + R.ENGAGE; g0 = (R.GAP - R.SP_T) / 2
def screw(p0, d):
    pl = lambda n: cq.Plane(origin=p0, xDir=(0, 0, 1) if abs(d[2]) < 0.5 else (1, 0, 0), normal=n)
    return cq.Workplane(pl(d)).circle(2.75).extrude(3.0).union(cq.Workplane(pl(tuple(-c for c in d))).circle(1.5).extrude(R.SCREW_L))
for nm, d, f, h in (('+X', (1, 0, 0), R.x_post1, xh), ('-X', (-1, 0, 0), R.x_post1, xh), ('+Y', (0, 1, 0), R.y_mb, yh), ('-Y', (0, -1, 0), R.y_mb, yh)):
    face = tuple(c * f for c in d); into = tuple(-c for c in d)
    a.add(R.bearing(into, face), name=f'13 Bearing 683ZZ {nm}', color=C(.78, .8, .84))
    sp = R.spacer().rotate((0, 0, 0), (0, 1, 0), 90) if d[0] else R.spacer().rotate((0, 0, 0), (1, 0, 0), -90)
    if d[0] < 0 or d[1] < 0: sp = sp.rotate((0, 0, 0), (0, 0, 1), 180)
    a.add(sp.translate(tuple(c * (f + g0) for c in d)), name=f'14 Spacer {nm}', color=C(.15, .7, .45))
    a.add(screw(tuple(c * h for c in d), d), name=f'7 Pivot screw M3x12 {nm}', color=C(.2, .2, .22))
a.save(os.path.join(here, 'SLDP-GS-001_desk_rig_revD_assembly.step')); print('ok')
