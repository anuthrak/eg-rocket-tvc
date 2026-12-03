"""Part A Rev G concept: longer vents, removable covers J (-X window) and K (-Y notch pod), tail skirt + seal ring L.
Cover sizes come from the TVC-002 servo sweep at +/-10 deg on both axes (sweep_env.py)."""
import importlib.util, numpy as np, cadquery as cq
spec = importlib.util.spec_from_file_location('B', 'body.py'); B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
B.VENT_L, B.VENT_Z = 56.0, 138.0                     # 4x 12 x 56, z 110-166
RI, RO = B.RI, B.RO
A = B.tube(B.A_LEN, 0)
for ang in B.STRAKE_ANGLES: A = A.union(B.strake(ang))
for ang in (0, 180): A = A.cut(B.hole(B.GIMBAL_Z, ang))
for ang in (45, 225): A = A.cut(B.hole(B.GIMBAL_Z - 0.5, ang))
for ang in (0, 90, 180, 270): A = A.cut(B.slot(B.VENT_Z, ang, B.VENT_L, B.VENT_W))
A = A.cut(B.radial(B.prism(B.NOTCH_W, -20, B.NOTCH_TOP, B.NOTCH_R), B.NOTCH_ANG))
A = A.cut(B.radial(B.prism(B.WIN_W, B.WIN_Z0, B.WIN_Z1, B.WIN_R), B.WIN_ANG))
A = B.joint_holes(A, [B.Z_AB - B.JOINT_HOLE])
for ang in (350, 60, 130): A = A.cut(B.hole(-6.0 + 6.0, ang, 2.2)) if False else A   # ring screws live in L's skirt (below)

T, FL = 1.6, 5.0                                   # cover wall, flange width
def shell(w, z0, z1, r_in, r_corner, angle, floor=False):
    """Blister: hollow rounded box from the body OD out to r_in + T, cavity w x (z0..z1), flange on the OD."""
    outer = B.annulus(RI + 0.3, r_in + T, z0 - T, z1 + T).intersect(B.prism(w + 2 * T, z0 - T, z1 + T, r_corner + T))
    cav = B.annulus(RI - 5, r_in, z0, z1).intersect(B.prism(w, z0, z1, r_corner))
    flange = B.annulus(RO + 0.05, RO + 1.25, z0 - T - FL, z1 + T + FL).intersect(B.prism(w + 2 * T + 2 * FL, z0 - T - FL, z1 + T + FL, r_corner + T + FL))
    s = outer.union(flange).cut(cav).cut(B.annulus(0, RO - 0.01, -50, 300))    # nothing inside the body OD
    return B.radial(s, angle)

# J: fixed servo leaves the bore at z 52-82, 160-209 deg, out to R45.1 -> cavity R47, window footprint 44 x 48-90
J = shell(44.0, 48.0, 90.0, 47.0, 5.0, B.WIN_ANG)
# K: riding servo leaves the bore at z -8.9..25.5, 245-316 deg, out to R49.6 -> cavity R51.5, chord 62, z -11..33
ZF0, ZF1, RH = -12.6, -11.0, 28.5                   # seal floor / ring L plane, hole R28.5 (TVC-003 tube at +/-10 deg)
Kc = B.annulus(0, 51.5, -11.0, 33.0).intersect(B.prism(62.0, -11.0, 33.0, 6.0))
Ko = B.annulus(RH, 51.5 + T, ZF0, 33.0 + T).intersect(B.prism(62.0 + 2 * T, ZF0, 33.0 + T, 6.0 + T))
Kf = B.annulus(RO + 0.05, RO + 1.25, 0, 33.0 + T + FL).intersect(B.prism(62.0 + 2 * T + 2 * FL, -20, 33.0 + T + FL, 6.0 + T + FL))
K = Ko.union(Kf).cut(Kc).cut(B.annulus(0, RO - 0.01, 0, 300)).cut(B.annulus(0, RH, -30, 0))
K = B.radial(K, B.NOTCH_ANG)
# L: skirt below the tail (z -12.6..0) + inward seal flange with a D57 hole; gap where K's floor takes over
L = B.annulus(RI, RO, ZF0, 0).union(B.annulus(RH, RI, ZF0, ZF1))
L = L.union(B.annulus(RI - 1.6, RI, 0, 8.0))       # spigot up into the bore (clear of K's span)
L = L.cut(B.radial(B.prism(62.0 + 2 * T + 0.4, -30, 40, 6.0 + T), B.NOTCH_ANG).intersect(B.annulus(0, 80, -30, 40)))
for ang in (350, 60, 130): L = L.cut(B.hole(4.0, ang, 2.2))
for ang in (350, 60, 130): A = A.cut(B.hole(4.0, ang, 2.2))

if __name__ == '__main__':
    for n, s in (('A_lower_body_revG', A), ('J_window_cover', J), ('K_notch_cover', K), ('L_tail_skirt_ring', L)):
        cq.exporters.export(s, n + '.stl', tolerance=0.05, angularTolerance=0.1)
        cq.exporters.export(s, n + '.step')
        print(n, 'ok', s.val().isValid(), round(s.val().Volume() / 1000 * 1.24, 1), 'g PLA (solid)')
