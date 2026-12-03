"""Build a simplified STEP of the TVC bay (part A + K-9 mount + servos at neutral) for an airflow study in Fusion.

Body frame: z = rocket axis, 0 at the tail, +X = 0 deg, +Y = 90 deg (as SLDP-ST-008).
Bodies (one solid each, named in the STEP):
  A_lower_body     released part A (batch-003), unchanged: vents, -Y tail notch, -X servo window, open tail
  outer_gimbal / inner_gimbal / motor_tube / fixed_servo / riding_servo   from the TVC-002 meshes (faceted)
  motor_tube       SLDP-TVC-003 item 1: tube to z 51 (its top = the only way into the fan) + open cage z -51.5..-20
  edf_housing      QX 30 EDF casing (D39.6 / D30 duct) in the cage, z -45..-20, exhaust open below (no nozzle)
  fan_face         5 mm disc in the EDF duct top, z -25..-20: assign the Fan here (flow toward -z)
  top_plug         closes the bore at z 175..200 (C1 coupler + avionics bay above are not modelled)
Run: python make_cfd_step.py   (needs cadquery, trimesh, shapely)  -> SLDP-ST-008_cfd-tvc-bay.step
Copied into docs/handoff/part-a/cfd/ from the working copy in cad/SLDP-ST-008_rocket-body/cfd/ (local only); ROOT
below is set for this folder.

Study used (Fusion Electronics Cooling, cloud solve, 2026-12-02): fan 36 CFM (0.017 m3/s) on fan_face blowing -Z
(estimated for 60 % throttle from measured thrust); ABS on all parts; 298 K ambient; gravity -Z; 0.1 W on the EDF
housing (the solver needs a heat load). Peak speed 35.7 m/s in the exhaust (hand estimate ~34 m/s).
Results: cfd-flow-lines.png, cfd-xz-slice.png (-X on the left), cfd-yz-slice.png (-Y on the left); slice colour
scale capped at 5 m/s.
"""
import os, sys
import numpy as np
import cadquery as cq
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace, BRepBuilderAPI_Sewing, BRepBuilderAPI_MakeSolid
from OCP.gp import gp_Pnt
from OCP.TopoDS import TopoDS
from OCP.TopAbs import TopAbs_SHELL
from OCP.TopExp import TopExp_Explorer

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))      # repo root from docs/handoff/part-a/cfd
REL = os.path.join(ROOT, 'releases', 'batch-003_2026-11-23')
sys.path.insert(0, os.path.join(REL, 'SLDP-TVC-002_tvc-mount', 'source'))
os.chdir(os.path.join(REL, 'SLDP-TVC-002_tvc-mount', 'source'))      # asm.py loads its STLs by bare name
from servos import assemble_servos

GIMBAL_Z = 37.0
RI = 76.2 / 2
# QX 30 mm EDF (TVC-003 item 3, ~D40 x 25) in the cage under the tube bottom face (body z -20): inlet up against the tube
EDF_OD, EDF_DUCT, EDF_Z0, EDF_Z1, FAN_T = 39.6, 30.0, -45.0, -20.0, 5.0


def mesh_to_solid(m):
    """Faceted solid from a trimesh (sewn triangles)."""
    m = m.copy(); m.merge_vertices(); m.remove_unreferenced_vertices()
    sew = BRepBuilderAPI_Sewing(1e-3)
    V = m.vertices
    for f in m.faces:
        poly = BRepBuilderAPI_MakePolygon(*[gp_Pnt(*map(float, V[k])) for k in f], True)
        face = BRepBuilderAPI_MakeFace(poly.Wire(), True)
        if face.IsDone(): sew.Add(face.Face())
    sew.Perform()
    shp = sew.SewedShape()
    ex = TopExp_Explorer(shp, TopAbs_SHELL)
    mk = BRepBuilderAPI_MakeSolid()
    while ex.More():
        mk.Add(TopoDS.Shell_s(ex.Current())); ex.Next()
    s = cq.Shape.cast(mk.Solid())
    return s if s.isValid() else cq.Shape.cast(shp)


def one_solid(shape):
    """Fused result as a single Solid (refuse to pass a compound of loose pieces on to the CFD)."""
    sol = shape.clean().Solids()
    assert len(sol) == 1, f'{len(sol)} solids'
    return sol[0]


def tvc003_tube():
    """SLDP-TVC-003 item 1 (rev F), body frame, no nozzle: D35/D32 tube from the cage top (z -20) to its trimmed top
    (14 above the gimbal point), 45 deg flare band, 6X strut open cage (3.5 W x 1.8 at 30 + 60 deg) down to a
    D44.8/D41.2 ring, cage 31.5 below the tube bottom face. Pivot bosses and the servo lug are left out."""
    z_bot, z_top, cage = GIMBAL_Z - 57.0, GIMBAL_Z + 14.0, 31.5
    W = cq.Workplane
    tube = W().workplane(offset=z_bot).circle(17.5).circle(16.0).extrude(z_top - z_bot)
    flare = W().workplane(offset=z_bot - 4.9).circle(22.4).circle(16.0).extrude(4.9)               # face that takes the EDF thrust
    ring = W().workplane(offset=z_bot - cage).circle(22.4).circle(20.6).extrude(7.5)               # J-slot ring
    t = tube.union(flare).union(ring)
    for k in range(6):
        ang = 30 + 60 * k
        st = W().workplane(offset=z_bot - cage + 7.5).center(21.5, 0).rect(1.8, 3.5).extrude(cage - 7.5 - 4.9)
        t = t.union(st.rotate((0, 0, 0), (0, 0, 1), ang))
    return one_solid(t.val())


def build():
    parts = {}
    parts['A_lower_body'] = cq.importers.importStep(os.path.join(REL, 'SLDP-ST-008_rocket-body', 'cad_step', 'SLDP-ST-008_A_lower_body.step')).val()
    names = ['outer_gimbal', 'inner_gimbal', 'motor_tube', 'fixed_servo', 'riding_servo']
    for n, m in zip(names, assemble_servos(0.0, 0.0)):
        m.apply_translation((0, 0, GIMBAL_Z))
        if n == 'motor_tube':          # SLDP-TVC-003 item 1 rebuilt from its drawing (the STL will not sew into a valid solid)
            parts[n] = tvc003_tube()
            continue
        if n == 'outer_gimbal':        # drop 5 stray slivers in the source STL, keep the ring
            m = max(m.split(only_watertight=False), key=lambda b: len(b.faces))
        if n.endswith('servo'):         # the servo envelope is 5 overlapping primitives: sew each, then fuse
            pcs = [mesh_to_solid(b) for b in m.split(only_watertight=False)]
            parts[n] = one_solid(pcs[0].fuse(*pcs[1:]))
        else:
            parts[n] = mesh_to_solid(m)
        print(f'{n:13s} {len(m.faces):6d} tris  valid {parts[n].isValid()}')
    parts['edf_housing'] = cq.Workplane().workplane(offset=EDF_Z0).circle(EDF_OD / 2).circle(EDF_DUCT / 2).extrude(EDF_Z1 - EDF_Z0).val()
    parts['fan_face'] = cq.Workplane().workplane(offset=EDF_Z1 - FAN_T).circle(EDF_DUCT / 2).extrude(FAN_T).val()
    parts['top_plug'] = cq.Workplane().workplane(offset=175.0).circle(RI + 0.6).extrude(25.0).val()
    return parts


if __name__ == '__main__':
    parts = build()
    asm = cq.Assembly(name='SLDP-ST-008_cfd-tvc-bay')
    for n, s in parts.items():
        asm.add(s, name=n)
    out = os.path.join(HERE, 'SLDP-ST-008_cfd-tvc-bay.step')
    asm.save(out)
    print('wrote', out, f'{os.path.getsize(out) / 1e6:.1f} MB')
