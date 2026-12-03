"""
SLDP-GS-006  Cable anchor for the SLDP-GS-001 desk rig arm (fully printed, no hardware).

Holds the 12 V power cable and the USB cable a little above the rig arm and clamps them, so the weight and stiffness of
the cable runs from the desk stop here and only a short slack loop goes on to the rocket. Taped on top of the arm,
60-80 mm before the outer ring. Every part is printed: the clamp screws are printed thumbscrews in printed threads.

Frame: x along the rig arm (the cap slides on along +x), y across the arm, z up from the arm top (z 0).

Items
  1  Goal + base (one print): flat 24 x 24 base (double-sided tape on the arm), a stem that flares 45 deg up into a
     goal 34 wide with two windows, power (12) and USB (10), rounded inside corners and rounded window edges where the
     cable leaves, and a ledge with a 45 deg underside on each outer post (the cap hooks under it).
  2  Cap: plate across the goal tops, a skirt with hooks under the ledges each side, an end stop, and one printed
     thread over each window. It slides on along the arm; tightening the screws pulls the hooks up against the ledges.
  3  Thumbscrew x2: knurled knob with a cross slot (flathead or #2 Phillips to break it loose), Dia 8 thread, 2 pitch.
  4  Pad x2 (power, USB): loose block that sits on the cable, held square by the window walls; shallow groove
     underneath to centre the cable, rounded ends, a dimple on top for the screw tip.
  5  Fit test pair: a 8 mm slice of item 1 and of item 2 (with both threads) to check the slide and the threads first.
"""
import os, numpy as np, cadquery as cq
from functools import reduce

here = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(here, '..')

# ---------------- numbers (mm) ----------------
BASE = (24.0, 24.0, 3.0)          # x (along the arm), y (arm width), thickness
STEM = (12.0, 10.0)               # stem x depth, y width at the bottom
Z_FLARE = 6.0                     # stem starts its 45 deg flare to the goal width here
GD = 14.0                         # goal depth along the arm (x)
Z_CB, Z_WIN, Z_TOP = 18.0, 22.0, 34.0   # crossbar bottom, window floor (cable rests here), post top
POST = 4.0
W_PWR, W_USB = 12.0, 10.0         # window widths: 16 AWG power cable, USB cable
Y0 = -(3 * POST + W_PWR + W_USB) / 2                       # -17
WIN = {'power': (Y0 + POST, Y0 + POST + W_PWR), 'usb': (Y0 + 2 * POST + W_PWR, Y0 + 2 * POST + W_PWR + W_USB)}
YC = {k: (a + b) / 2 for k, (a, b) in WIN.items()}         # power -7, usb 8
GW = -Y0                                                    # 17: goal half width
R_WIN = 2.0                       # window inside corner radius
R_EDGE = 1.5                      # window floor edge radius where the cable leaves (both ends)
LEDGE = 2.0                       # ledge reach outside the outer posts
Z_LEDGE = Z_TOP - 3.0             # ledge underside at the post face is Z_LEDGE - LEDGE (45 deg)
CLR = 0.35                        # sliding clearance cap <-> goal (generous: printed fits vary)
CAP_T = 8.0                       # cap plate thickness (holds 4 turns of thread)
Z_CAP = Z_TOP + 0.2               # cap plate underside, resting
SKIRT = 2.0
STOP_T, STOP_GAP = 2.0, 0.4       # end stop wall at the +x end
Z_SKIRT0 = Z_LEDGE - LEDGE - 2.0  # skirt / hook bottom
# thread: Dia 8, pitch 2, 45 deg flanks (prints upright without supports), radial clearance 0.3 in the cap
PITCH, R_MAJ, R_MIN, T_CLR = 2.0, 4.0, 3.1, 0.3
THREAD_L = 16.0                   # screw thread length: tip reaches z 26.2 with the knob down (a 3 mm cable's pad)
KNOB_D, KNOB_H = 14.0, 6.0
SLOT_W, SLOT_L, SLOT_D = 1.6, 10.0, 2.5
PAD_H, PAD_CLR = 3.0, 0.3
GROOVE_R, GROOVE_D = 4.0, 0.8

def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))

def prism_yz(pts, x0, x1):
    """Polygon in the yz plane (points (y, z)) extruded along x from x0 to x1."""
    return cq.Workplane('YZ', origin=(x0, 0, 0)).polyline(pts).close().extrude(x1 - x0)

def prism_xz(pts, y0, y1):
    """Polygon in the xz plane (points (x, z)) extruded along y from y0 to y1."""
    return cq.Workplane('XZ', origin=(0, y1, 0)).polyline(pts).close().extrude(y1 - y0)

# ---------------- threads ----------------
def thread(r_min, r_maj, length, z0=0.0, x=0.0, y=0.0):
    """Right-hand thread solid (core + helical ridge), axis z, from z0 to z0 + length. ~40 deg flanks (prints upright
    without supports), 0.1 flat tip. The ridge root sits 0.3 inside the core for a clean union; its root width stays
    under the pitch so neighbouring turns never touch (a self-touching sweep is not a valid solid)."""
    # The ridge is built from ruled surfaces between 4 helices (root, tip, tip, root) plus 2 end caps. A swept profile
    # looks right but OpenCascade booleans silently fail on it (the fuse leaves 2 solids); the ruled version fuses and
    # cuts cleanly.
    ri, hw, h = r_min - 0.3, PITCH / 2 - 0.03, length + 2 * PITCH
    spec = [(ri, -hw), (r_maj, -0.05), (r_maj, 0.05), (ri, hw)]
    hel = [cq.Wire.makeHelix(PITCH, h, r, center=cq.Vector(0, 0, dz)) for r, dz in spec]
    faces = [cq.Face.makeRuledSurface(hel[i], hel[(i + 1) % 4]) for i in range(4)]
    for end in (0, 1):
        faces.append(cq.Face.makeFromWires(cq.Wire.makePolygon([w.startPoint() if end == 0 else w.endPoint() for w in hel], close=True)))
    ridge = cq.Solid.makeSolid(cq.Shell.makeShell(faces)).fix()
    core = cq.Solid.makeCylinder(r_min, h)
    t = cq.Workplane('XY').add(core.fuse(ridge).clean()).translate((0, 0, -PITCH))
    t = t.intersect(cq.Workplane('XY').circle(r_maj + 1).extrude(length))
    return t.translate((x, y, z0))

# ---------------- item 1: goal + base ----------------
def window_cutter(y0, y1):
    r = R_WIN; c = r * (1 - np.sqrt(0.5))
    w = (cq.Workplane('YZ', origin=(-GD, 0, 0)).moveTo(y0, Z_TOP + 1).lineTo(y0, Z_WIN + r)
         .threePointArc((y0 + c, Z_WIN + c), (y0 + r, Z_WIN)).lineTo(y1 - r, Z_WIN)
         .threePointArc((y1 - c, Z_WIN + c), (y1, Z_WIN + r)).lineTo(y1, Z_TOP + 1).close().extrude(2 * GD))
    return w

def goal_base():
    bx, by, bt = BASE
    b = box(-bx / 2, bx / 2, -by / 2, by / 2, 0, bt).edges('|Z').fillet(2.0)
    sx, sy = STEM
    stem = prism_yz([(-sy / 2, bt - 0.01), (sy / 2, bt - 0.01), (sy / 2, Z_FLARE), (GW, Z_CB), (GW, Z_CB + 0.01),
                     (-GW, Z_CB + 0.01), (-GW, Z_CB), (-sy / 2, Z_FLARE)], -sx / 2, sx / 2)
    for s in (-1, 1):                                                     # gussets along the arm
        stem = stem.union(prism_xz([(s * sx / 2, bt - 0.01), (s * bx / 2 * 0.85, bt - 0.01), (s * sx / 2, bt + 6.0)], -2.0, 2.0))
    g = box(-GD / 2, GD / 2, -GW, GW, Z_CB, Z_TOP)
    for s in (-1, 1):                                                     # ledges, 45 deg underside (no supports)
        y_in, y_out = s * GW, s * (GW + LEDGE)
        g = g.union(prism_yz([(y_in, Z_LEDGE - LEDGE), (y_out, Z_LEDGE), (y_out, Z_TOP), (y_in, Z_TOP)], -GD / 2, GD / 2))
    for y0, y1 in WIN.values(): g = g.cut(window_cutter(y0, y1))
    try:                                                                  # round the window floor where the cable leaves
        g = g.edges(cq.selectors.BoxSelector((-GD, -GW + 0.5, Z_WIN - 0.05), (GD, GW - 0.5, Z_WIN + 0.05))).edges('|Y').fillet(R_EDGE)
    except Exception:
        g = g.edges(cq.selectors.BoxSelector((-GD, -GW + 0.5, Z_WIN - 0.05), (GD, GW - 0.5, Z_WIN + 0.05))).edges('|Y').chamfer(R_EDGE)
    return b.union(stem).union(g)

# ---------------- item 2: cap ----------------
def cap(with_threads=True):
    yo = GW + LEDGE + CLR + SKIRT                                         # outer half width
    # The cap slides on in +x: the lead-in is on its leading (+x) end, the end stop on its trailing (-x) end, where it
    # meets the goal's -x face when the cap is home.
    x0, x1 = -GD / 2 - STOP_GAP - STOP_T, GD / 2
    c = box(x0, x1, -yo, yo, Z_CAP, Z_CAP + CAP_T)
    for s in (-1, 1):
        ys = s * (GW + LEDGE + CLR)                                       # skirt inner face
        c = c.union(box(x0, x1, min(ys, s * yo), max(ys, s * yo), Z_SKIRT0, Z_CAP + 0.01))
        # hook under the ledge: top face parallel to the ledge underside, CLR below it
        yi = s * (GW + CLR)
        dz = CLR * np.sqrt(2)
        c = c.union(prism_yz([(yi, Z_SKIRT0), (ys, Z_SKIRT0), (ys, Z_LEDGE - dz + (abs(ys) - GW - LEDGE)),
                              (yi, Z_LEDGE - LEDGE - dz + CLR)], x0, x1))
    c = c.union(box(x0, -GD / 2 - STOP_GAP, -yo, yo, Z_LEDGE - 1.0, Z_CAP + 0.01))  # end stop wall (above the cable)
    c = c.cut(prism_xz([(x1 + 0.01, Z_LEDGE + 0.5), (x1 - 1.5, Z_LEDGE + 0.5), (x1 + 0.01, Z_LEDGE - 3.0)], -yo - 1, yo + 1))  # lead-in
    if with_threads:
        for yc in YC.values():
            c = c.cut(thread(R_MIN + T_CLR, R_MAJ + T_CLR, CAP_T + 2.0, Z_CAP - 1.0, 0.0, yc))
    return c

# ---------------- item 3: thumbscrew (print orientation: knob on the bed, thread up) ----------------
def thumbscrew():
    k = cq.Workplane('XY').circle(KNOB_D / 2).extrude(KNOB_H).edges('>Z').chamfer(0.6).edges('<Z').chamfer(0.4)
    for i in range(16):                                                    # knurl grooves
        a = 2 * np.pi * i / 16
        k = k.cut(cq.Workplane('XY').center(KNOB_D / 2 * np.cos(a), KNOB_D / 2 * np.sin(a)).circle(0.8).extrude(KNOB_H))
    k = k.cut(box(-SLOT_L / 2, SLOT_L / 2, -SLOT_W / 2, SLOT_W / 2, -0.01, SLOT_D))      # cross slot in the knob face
    k = k.cut(box(-SLOT_W / 2, SLOT_W / 2, -SLOT_L / 2, SLOT_L / 2, -0.01, SLOT_D))
    t = thread(R_MIN, R_MAJ, THREAD_L, KNOB_H - 0.01)
    t = t.cut(cq.Workplane('XY').workplane(offset=KNOB_H + THREAD_L - 1.0).circle(R_MAJ + 1).circle(R_MIN - 0.4).extrude(1.01))  # lead-in
    return k.union(t)

# ---------------- item 4: pad (print orientation: flat top on the bed) ----------------
def pad(width):
    w = width - 2 * PAD_CLR
    p = box(-(GD - 1.0) / 2, (GD - 1.0) / 2, -w / 2, w / 2, 0, PAD_H)
    p = p.edges('|Y').fillet(1.0)
    p = p.cut(cq.Workplane('YZ', origin=(-GD, 0, 0)).center(0, -GROOVE_R + GROOVE_D).circle(GROOVE_R).extrude(2 * GD))   # cable groove
    p = p.cut(cq.Workplane('XY').workplane(offset=PAD_H - 0.6).circle(1.6).extrude(1.0))                                   # screw dimple
    return p

# ---------------- assembly helpers ----------------
def installed_screw(yc, tip_z):
    """Thumbscrew in the cap over window yc, thread tip at tip_z, thread phase matched to the cap's."""
    s = thumbscrew().rotate((0, 0, 0), (1, 0, 0), 180)                     # knob up
    tip0 = -(KNOB_H + THREAD_L)                                            # tip z after flipping
    dz = tip_z - tip0
    return s.translate((0, yc, dz))

def fit_tests():
    sl = box(-4, 4, -40, 40, -10, 80)
    return goal_base().intersect(box(-4, 4, -40, 40, Z_CB, Z_TOP + 1)), cap().intersect(sl)

def parts():
    ftg, ftc = fit_tests()
    return {'1_goal_base': goal_base(), '2_cap': cap(), '3_thumbscrew': thumbscrew(), '4a_pad_power': pad(W_PWR),
            '4b_pad_usb': pad(W_USB), '5a_fit_test_goal': ftg, '5b_fit_test_cap': ftc}

# rotation for printing: (axis, deg); then dropped onto the bed
PRINT = {
    '1_goal_base': (None, 0, 'base on the bed; 4 walls, 40 % infill; no supports (45 deg flare and ledges)'),
    '2_cap': ((1, 0, 0), 180, 'upside down, plate on the bed; 4 walls, 40 % infill; no supports'),
    '3_thumbscrew': (None, 0, 'knob on the bed, thread up; 100 % infill or 6 walls; print 2'),
    '4a_pad_power': ((1, 0, 0), 180, 'flat top on the bed'),
    '4b_pad_usb': ((1, 0, 0), 180, 'flat top on the bed'),
    '5a_fit_test_goal': (None, 0, 'crossbar on the bed; print first with 5b and one thumbscrew'),
    '5b_fit_test_cap': ((1, 0, 0), 180, 'plate on the bed'),
}

if __name__ == '__main__':
    P = parts()
    for k, s in P.items():
        cq.exporters.export(s, os.path.join(out, f'SLDP-GS-006_{k}.step'))
        ax, deg, note = PRINT[k]
        sp = s.rotate((0, 0, 0), ax, deg) if ax else s
        bb = sp.val().BoundingBox()
        sp = sp.translate((-bb.xmin, -bb.ymin, -bb.zmin))
        cq.exporters.export(sp, os.path.join(out, f'SLDP-GS-006_{k}_print.stl'), tolerance=0.02, angularTolerance=0.1)
        bb = sp.val().BoundingBox()
        print(f'{k}: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, {sp.val().Volume() / 1000:.1f} cm3, valid {sp.val().isValid()}  ({note})')
