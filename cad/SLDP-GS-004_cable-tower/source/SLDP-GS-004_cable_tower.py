"""
SLDP-GS-004  Cable tower for the SLDP-GS-001 desk rig.

A square lattice mast centred on the GS-001 rig, standing on a saddle that sits on top of the GS-001 base (item 6)
and arm (item 5), and carries the 12 V supply cable from above (like hanging it off the laptop screen, but fixed).
Rev B: the hook arm plugs INTO the mast at the height of the nose band (z 293 at pivot 222, the bottom of the nose
cone) instead of sitting on top, and the heavy cable runs DOWN INSIDE the mast from there: hook arm U-saddle -> along
the arm -> slot in the hook band -> Dia 16 bore -> down the lattice -> hollow joint -> out through the lattice bay just
above the female barrel adapter sleeve. The mast keeps its full height (z 400). From the adapter only the soft 22 AWG
silicone pair goes to the rocket. The launch clamps are a removable module: a two-piece collar (2 screws) carries the
servos and arms, and comes off without taking the mast apart.

Rig frame (same as GS-001): z up the rocket axis, 0 at the pivot; rocket axis at x = y = 0; the arm runs along -x.
The saddle hugs the base and arm: legs in both clamp gaps (on the ledges, down to the desk outside them), pads on
the base shoulders beside the arm, a bridge over the arm with blind pockets for the two protruding arm screws (they
locate it), a back wall against the base end. Fixing: double-sided tape on the ledge and shoulder pads, and/or
4 x M3 x 16 self-tapping through the legs into the base spine (drill Dia 2.5 pilots through the counterbores).
Symmetric: no left/right versions. The tower weight sits on the back of the base (counterweight to the rocket).

Items
  1  Saddle + lower mast (one print): saddle on the GS-001 base and arm, mast to z 195, hollow square spigot on
     top (cable bore), adapter sleeve on the back (-x) face; the cable leaves the mast through the bay above it.
  2  Upper mast: socket over the spigot (2 x M3 x 12 sideways into the spigot pilots), mast to z 400, top slab.
     Hook band at the nose band (z 287-309): solid, with a socket for the hook arm's tongue in the back and both
     side faces, a cable slot above each socket into a Dia 16 bore on the mast axis, 2 flange-screw pilots per face.
  3  Hook arm: tongue into one of the band sockets, flange on the band face (2 x M3 x 12 horizontal, from outside), arm,
     U-saddle at the end for the supply cable. Back or either side, never toward the rocket (+x: no socket there).
  4  Clamp carriage (removable module): 4A front half with the shelf for 2 MG90S (servos drop in from the top,
     shafts up, M2 tab screws), 4B back half; 2 x M3 x 16 + nuts through the side ears clamp them on the mast at
     any height. Undo the 2 screws and the carriage, servos and arms come off as one unit.
  5  Clamp arm +y and 6  clamp arm -y (mirror pair): hub on the MG90S single-arm horn, bar, cradle that wraps the
     body 80-165 deg (1.5 mm foam pad). Closed = holding the rocket upright; open = turned 100 deg outward, clear of
     the rocket's whole swing. Arm servos run from their own Nano + 5 V supply, never from the TVC rail.
"""
import os, sys, importlib.util, numpy as np, cadquery as cq
from functools import reduce

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('GS1', os.path.join(here, '..', '..', 'SLDP-GS-001_desk-rig', 'source', 'SLDP-GS-001_desk_rig.py'))
GS1 = importlib.util.module_from_spec(spec); spec.loader.exec_module(GS1)

# ---------------- GS-001 interfaces (from the rig model) ----------------
BASE_X = GS1.BASE_X                      # (-305, -230)
BASE_W = GS1.BASE_W                      # 70
DESK_Z = -GS1.DESK_H                     # -40: desk top
LEDGE_Z = DESK_Z + 8.0                   # -32: clamp ledge top
BASE_TOP = GS1.ARM_Z[0]                  # -5: base top = arm underside
SPINE_Y = BASE_W / 2 - 14.0              # 21: centre wall face (clamp gap inner face)
ARM_HALF = GS1.ARM_W / 2                 # 12
BASE_MID = (BASE_X[0] + BASE_X[1]) / 2   # -267.5

# ---------------- tower ----------------
CLR = 0.3                 # fit clearance to the printed base
END_CLR = 0.6             # clearance to the base ends (printed base length may vary)
ARM_TOP = GS1.ARM_Z[1]                 # 25: arm top
ARM_SCREW_X = (BASE_X[0] + 18.0, BASE_X[1] - 18.0)   # the 2 arm-to-base screws (-287, -248)
PIN_UP = 38.0             # how far those screws stick up out of the arm top (measured ~1.5 in)
FOOT_X = (BASE_MID - 45.0, BASE_MID + 45.0)     # saddle length 90, symmetric about the base centre
LEG_T = 6.0               # leg wall outside the base side
SAD_Y = BASE_W / 2 + CLR + LEG_T                # 41.3: saddle half width
Z_SADDLE = ARM_TOP + PIN_UP + 3.0 + 5.0         # 71: bridge top = mast start (pockets cover the screws + 5 roof)
SIDE_SCREW_X = (BASE_MID - 7.5, BASE_MID + 7.5) # 4 side screws, clear of the base nut traps (x -287 / -248)
SIDE_SCREW_Z = (LEDGE_Z + BASE_TOP) / 2 - 1.0   # -19.5: middle of the exposed spine side
CBORE_D, CBORE_DEPTH = 6.2, 12.0
MW = 40.0                 # mast square
MX = (BASE_MID - MW / 2, BASE_MID + MW / 2)     # mast x
MY = (-MW / 2, MW / 2)    # mast y: centred on the rig
POST, BAR = 6.0, 4.0      # corner posts, girts and diagonals
Z_JOINT = 195.0           # lower / upper split
PIVOT_REF = 222.0         # pivot height the tower is laid out for (real CG, mm from the tail; collar range 200-270)
NOSE_BAND = 515.0         # SLDP-ST-008: nose cone (part E) starts 515 from the tail (D 375-515, then band + ogive)
Z_TOP = 400.0             # mast top (nose tip is 385 above the pivot)
Z_HOOK = NOSE_BAND - PIVOT_REF   # 293: hook arm underside = bottom of the nose cone
HOOK_H, HOOK_W = 9.0, 14.0       # hook arm bar height and width
BAND = (Z_HOOK - 6.0, Z_HOOK + HOOK_H + 7.0)   # 287-309: solid hook band in the upper mast lattice
TONGUE_W, TONGUE_D = 22.0, 10.0  # hook arm root that slides into a band socket (width, depth into the band)
TONGUE_CLR = 0.2
SLOT_W = 7.0              # cable slot from the band face (above the socket) to the bore; open at the band top
FLANGE_T, FLANGE_W = 4.0, 36.0   # hook arm flange against the band face (from the arm underside to the band top)
FLANGE_SCREW_Y, FLANGE_SCREW_Z, FLANGE_PILOT = 15.0, Z_HOOK + 4.0, 8.0   # 2 x M3 x 12, horizontal into the band
SOCKET_FACES = ('-x', '+y', '-y')   # back and both sides; never +x (toward the rocket)
SPIGOT, SPIGOT_H, SOCKET_CLR = 28.0, 15.0, 0.2
CABLE_D = 16.0            # cable bore: a 5.5 x 2.1 male barrel plug (~10 dia) drops through, plug first, from the band
SPIGOT_BORE = 16.0        # hollow spigot: 16 square inside, 6 walls (the joint screws stay in the wall)
SLAB = 4.0
TOP_SLAB = 6.0
HOLE, PILOT = 3.4, 2.5
ADP = (13.8, 14.8, 28.0)  # adapter sleeve inner (x, y) and height; listing: ~36 x 14 x 13 mm adapter
ADP_Z0, ADP_WALL = Z_SADDLE + 6.0, 2.0
HOOK_LEN = 70.0

def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))

def union_all(parts):
    return reduce(lambda a, b: a.union(b), parts)

def truss(z0, z1):
    """Square lattice between z0 and z1: 4 corner posts, girts at each bay line, one diagonal per bay per face
    (alternating), so every face is a zig-zag. Diagonals are ~50 deg: prints upright without supports."""
    x0, x1 = MX; y0, y1 = MY
    n = max(1, int(round((z1 - z0) / 40.0))); bay = (z1 - z0) / n
    p = []
    for x in (x0, x1 - POST):
        for y in (y0, y1 - POST):
            p.append(box(x, x + POST, y, y + POST, z0, z1))
    span = MW - POST
    L = np.hypot(span, bay); ang = np.degrees(np.arctan2(bay, span))
    for i in range(n + 1):
        z = z0 + i * bay
        zb0, zb1 = (z, z + BAR) if i == 0 else ((z - BAR, z) if i == n else (z - BAR / 2, z + BAR / 2))
        p += [box(x0, x1, y0, y0 + BAR, zb0, zb1), box(x0, x1, y1 - BAR, y1, zb0, zb1),
              box(x0, x0 + BAR, y0, y1, zb0, zb1), box(x1 - BAR, x1, y0, y1, zb0, zb1)]
    for i in range(n):
        zc = z0 + (i + 0.5) * bay; s = 1 if i % 2 == 0 else -1
        for y in (y0 + BAR / 2, y1 - BAR / 2):                       # faces normal to y: diagonal in the xz plane
            d = cq.Workplane('XY').box(L, BAR, BAR).rotate((0, 0, 0), (0, 1, 0), -s * ang).translate(((x0 + x1) / 2, y, zc))
            p.append(d)
        for x in (x0 + BAR / 2, x1 - BAR / 2):                       # faces normal to x: diagonal in the yz plane
            d = cq.Workplane('XY').box(BAR, L, BAR).rotate((0, 0, 0), (1, 0, 0), s * ang).translate((x, (y0 + y1) / 2, zc))
            p.append(d)
    t = union_all(p)
    return t.intersect(box(x0, x1, y0, y1, z0, z1))                 # trim diagonal ends flush

def cable_bore(z0, z1):
    """Vertical Dia CABLE_D hole on the mast axis between z0 and z1 (the supply cable runs down inside the mast)."""
    cx, cy = (MX[0] + MX[1]) / 2, (MY[0] + MY[1]) / 2
    return cq.Workplane('XY').workplane(offset=z0).center(cx, cy).circle(CABLE_D / 2).extrude(z1 - z0)

def adapter_sleeve():
    """Vertical sleeve for the female barrel adapter (socket up, screw terminals out of the bottom), zip-tie windows."""
    ix, iy, h = ADP; w = ADP_WALL; cy = (MY[0] + MY[1]) / 2
    x1 = MX[0] + 1.0; x0 = x1 - 1.0 - ix - 2 * w
    s = box(x0, x1, cy - iy / 2 - w, cy + iy / 2 + w, ADP_Z0, ADP_Z0 + h)
    s = s.cut(box(x0 + w, x0 + w + ix, cy - iy / 2, cy + iy / 2, ADP_Z0 - 1, ADP_Z0 + h + 1))
    zw = ADP_Z0 + h / 2
    s = s.cut(box(x0 + w + 2, x0 + w + ix - 2, cy - iy / 2 - w - 1, cy + iy / 2 + w + 1, zw - 2.5, zw + 2.5))   # tie window
    return s

def saddle():
    """Inverted, stepped U that hugs the GS-001 base + arm (see module docstring)."""
    x0, x1 = FOOT_X
    f = box(x0, x1, -SAD_Y, SAD_Y, DESK_Z, Z_SADDLE).edges('|Z').fillet(4.0)
    bx0, bx1 = BASE_X[0] - END_CLR, BASE_X[1] + END_CLR
    f = f.cut(box(bx0, x1 + 1, -SPINE_Y - CLR, SPINE_Y + CLR, DESK_Z - 1, BASE_TOP + CLR))              # spine (open at the front)
    for sy in (-1, 1):                                                                                   # ledges
        f = f.cut(box(bx0, bx1, min(sy * (SPINE_Y - 1), sy * (BASE_W / 2 + CLR)), max(sy * (SPINE_Y - 1), sy * (BASE_W / 2 + CLR)), DESK_Z - 1, LEDGE_Z + CLR))
    f = f.cut(box(BASE_X[0] - CLR, x1 + 1, -ARM_HALF - CLR, ARM_HALF + CLR, DESK_Z - 1, ARM_TOP + CLR))   # arm
    COL = MW / 2 + 3.0                                                                                   # central column half width
    for sy in (-1, 1):                                                                                   # legs stop at z 30 (lighter)
        f = f.cut(box(x0 - 1, x1 + 1, min(sy * COL, sy * (SAD_Y + 1)), max(sy * COL, sy * (SAD_Y + 1)), ARM_TOP + 5.0, Z_SADDLE + 1))
    f = f.cut(box(ARM_SCREW_X[0] + 8.0, ARM_SCREW_X[1] - 8.0, -COL + 5.0, COL - 5.0, ARM_TOP + 5.0, Z_SADDLE - 5.0))   # hollow core
    for xs in ARM_SCREW_X:                                                                               # screw pockets (pins)
        f = f.cut(box(xs - 5.5, xs + 5.5, -3.5, 3.5, ARM_TOP, ARM_TOP + PIN_UP + 3.0))
    for sy in (-1, 1):                                                                                   # 4 side screws
        for xs in SIDE_SCREW_X:
            y_out = sy * (SAD_Y + 1)
            f = f.cut(cq.Workplane('XZ', origin=(xs, y_out, SIDE_SCREW_Z)).circle(HOLE / 2).extrude(sy * (LEG_T + 14.0 + 2)))
            f = f.cut(cq.Workplane('XZ', origin=(xs, y_out, SIDE_SCREW_Z)).circle(CBORE_D / 2).extrude(sy * (CBORE_DEPTH + 1)))
    return f

def lower():
    t = saddle()
    t = t.union(truss(Z_SADDLE, Z_JOINT - SLAB))
    t = t.union(box(MX[0], MX[1], MY[0], MY[1], Z_JOINT - SLAB, Z_JOINT))
    cx, cy = (MX[0] + MX[1]) / 2, (MY[0] + MY[1]) / 2
    sp = box(cx - SPIGOT / 2, cx + SPIGOT / 2, cy - SPIGOT / 2, cy + SPIGOT / 2, Z_JOINT, Z_JOINT + SPIGOT_H)
    zs = Z_JOINT + SPIGOT_H / 2
    for sgn in (-1, 1):                                                 # pilots for the 2 joint screws (along y)
        y_face = cy + sgn * SPIGOT / 2
        sp = sp.cut(cq.Workplane('XZ', origin=(cx, y_face + sgn * 0.01, zs)).circle(PILOT / 2).extrude(sgn * 8.0))
    t = t.union(sp)
    t = t.cut(box(cx - SPIGOT_BORE / 2, cx + SPIGOT_BORE / 2, cy - SPIGOT_BORE / 2, cy + SPIGOT_BORE / 2,
                  Z_JOINT - SLAB - 1, Z_JOINT + SPIGOT_H + 1))          # hollow spigot + slab: the cable comes down inside
    t = t.union(adapter_sleeve())                                       # the cable leaves through the back bay above it
    return t

def upper():
    cx, cy = (MX[0] + MX[1]) / 2, (MY[0] + MY[1]) / 2
    sock_h = SPIGOT_H + 4.0
    s = box(MX[0], MX[1], MY[0], MY[1], Z_JOINT, Z_JOINT + sock_h)
    pk = SPIGOT + 2 * SOCKET_CLR
    s = s.cut(box(cx - pk / 2, cx + pk / 2, cy - pk / 2, cy + pk / 2, Z_JOINT - 1, Z_JOINT + SPIGOT_H + 0.5))
    zs = Z_JOINT + SPIGOT_H / 2
    s = s.cut(cq.Workplane('XZ', origin=(cx, MY[1] + 1, zs)).circle(HOLE / 2).extrude(MW + 2))   # through both walls
    s = s.cut(cable_bore(Z_JOINT, Z_JOINT + sock_h + 1))               # socket roof: cable bore
    u = s.union(truss(Z_JOINT + sock_h, BAND[0])).union(hook_band()).union(truss(BAND[1], Z_TOP - TOP_SLAB))
    return u.union(box(MX[0], MX[1], MY[0], MY[1], Z_TOP - TOP_SLAB, Z_TOP))

FACE_ROT = {'-x': 0.0, '+y': -90.0, '-y': 90.0}   # turn the -x socket about the mast axis onto each face

def socket_cutter(face='-x'):
    """Tongue socket + cable slot + 2 flange-screw pilots in one face of the hook band (built for -x, turned onto it).
    The pilots are horizontal, so the screws go in from outside the mast (the lattice above blocks a vertical driver)."""
    cx, cy = (MX[0] + MX[1]) / 2, (MY[0] + MY[1]) / 2
    x0, w = MX[0], TONGUE_W / 2 + TONGUE_CLR
    zt = Z_HOOK + HOOK_H + TONGUE_CLR                                  # socket roof underside
    c = box(x0 - 1, x0 + TONGUE_D + TONGUE_CLR, cy - w, cy + w, Z_HOOK - TONGUE_CLR, zt)
    c = c.union(box(x0 - 1, cx, cy - SLOT_W / 2, cy + SLOT_W / 2, zt - 0.5, BAND[1] + 1))      # cable slot, open on top
    for sy in (-1, 1):
        c = c.union(cq.Workplane('YZ', origin=(x0 - 1, cy + sy * FLANGE_SCREW_Y, FLANGE_SCREW_Z)).circle(PILOT / 2).extrude(1 + FLANGE_PILOT))
    return c.rotate((cx, cy, 0), (cx, cy, 1), FACE_ROT[face])

def hook_band():
    """Solid band in the upper mast at the nose band: a socket for the hook arm in each of SOCKET_FACES, the cable slot
    above it running into the Dia 16 bore on the mast axis (the cable goes down inside the mast from here)."""
    b = box(MX[0], MX[1], MY[0], MY[1], BAND[0], BAND[1])
    for f in SOCKET_FACES: b = b.cut(socket_cutter(f))
    return b.cut(cable_bore(BAND[0] - 1, BAND[1] + 1))

def hook_arm():
    """Drawn installed in the -x socket (pointing away from the rocket): tongue in the band socket, flange against the
    band face (2 x M3 x 12 into the band, from outside), arm, U-saddle at the end. The same part fits the +y / -y
    sockets. Everything starts at the arm underside, so it prints flat."""
    cx, cy = (MX[0] + MX[1]) / 2, (MY[0] + MY[1]) / 2
    z0 = Z_HOOK
    tongue = box(MX[0], MX[0] + TONGUE_D, cy - TONGUE_W / 2, cy + TONGUE_W / 2, z0, z0 + HOOK_H)
    fl = box(MX[0] - FLANGE_T, MX[0], cy - FLANGE_W / 2, cy + FLANGE_W / 2, z0, BAND[1])
    fl = fl.cut(box(MX[0] - FLANGE_T - 1, MX[0] + 1, cy - SLOT_W / 2, cy + SLOT_W / 2, z0 + HOOK_H, BAND[1] + 1))   # cable slot
    for sy in (-1, 1):
        fl = fl.cut(cq.Workplane('YZ', origin=(MX[0] - FLANGE_T - 1, cy + sy * FLANGE_SCREW_Y, FLANGE_SCREW_Z)).circle(HOLE / 2).extrude(FLANGE_T + 2))
    tongue = tongue.union(fl)
    xe = MX[0] - HOOK_LEN
    arm = box(xe, MX[0] + 0.01, cy - HOOK_W / 2, cy + HOOK_W / 2, z0, z0 + HOOK_H)
    sad = box(xe - 2, xe + 14, cy - 12, cy + 12, z0, z0 + 22)
    sad = sad.cut(box(xe - 3, xe + 15, cy - 4.5, cy + 4.5, z0 + 9, z0 + 23))            # 9 wide U for the cable
    sad = sad.cut(box(xe + 3, xe + 9, cy - 13, cy + 13, z0 + 14, z0 + 17.5))            # zip-tie slot across the U
    return tongue.union(arm).union(sad)

# ---------------- launch clamps (items 4-6) ----------------
SV = dict(L=22.8, W=12.2, BELOW=15.9, TAB_L=32.5, TAB_T=2.5, SHAFT=5.9, PITCH=27.8, HORN_TOP=32.3)
#   MG90S (typical datasheet): body L x W, BELOW = body bottom to tab underside, SHAFT = shaft axis from the shaft end
#   of the body, PITCH = tab hole pitch, HORN_TOP = body bottom to the top of a fitted single-arm horn. Verify on the part.
Z_CAR = 238.0             # carriage collar top (plate underside), pivot frame; clamps anywhere 214..286 on the upper mast
                          # (below the hook band; grip zone 445-530 from the tail needs the arm hubs at z 223-308)
CAR_H, CAR_T, CAR_CLR = 26.0, 4.0, 0.3
PLATE_T = 4.0
PX, Y_ARM = -225.0, 32.0  # servo shaft axes (x, +/-y): arms symmetric about the rocket axis
PLATE_X1, PLATE_Y0, PLATE_Y1 = -209.0, -50.0, 50.0
R_IN, R_OUT, CRADLE = 39.3 + 1.5, 39.3 + 7.5, (80.0, 165.0)   # 1.5 mm foam pad; cradle wraps 80..165 deg
ARM_W, ARM_T, HUB_R = 10.0, 6.0, 10.0
OPEN_DEG = 100.0

def z_hub():
    return Z_CAR + PLATE_T - SV['BELOW'] + SV['HORN_TOP']          # arm hub underside

SPLIT_GAP = 1.0           # gap between the two collar halves: the 2 screws close it and clamp the mast
EAR_T, EAR_W, EAR_H = 8.0, 9.0, 14.0   # each half's ear: thickness along x (from the split), reach out in y, height
NUT_AC, NUT_T = 6.6, 2.6  # M3 nut trap: across corners (5.5 AF + clearance), depth

def _carriage():
    """Both halves in one solid (before the split): collar, side ears with the screw holes, servo shelf."""
    x0, x1 = MX[0] - CAR_CLR - CAR_T, MX[1] + CAR_CLR + CAR_T
    y0, y1 = MY[0] - CAR_CLR - CAR_T, MY[1] + CAR_CLR + CAR_T
    xs, zp = (MX[0] + MX[1]) / 2, Z_CAR - CAR_H / 2                  # split plane (mast centre), ear height
    c = box(x0, x1, y0, y1, Z_CAR - CAR_H, Z_CAR)
    c = c.cut(box(MX[0] - CAR_CLR, MX[1] + CAR_CLR, MY[0] - CAR_CLR, MY[1] + CAR_CLR, Z_CAR - CAR_H - 1, Z_CAR + 1))
    for sy in (-1, 1):                                                # one ear each side, across the split
        ya, yb = (y1 - 1, y1 + EAR_W) if sy > 0 else (y0 - EAR_W, y0 + 1)
        c = c.union(box(xs - EAR_T, xs + EAR_T, ya, yb, zp - EAR_H / 2, zp + EAR_H / 2))
        ye = sy * ((y1 if sy > 0 else -y0) + EAR_W / 2)
        c = c.cut(cq.Workplane('YZ', origin=(xs - EAR_T - 1, ye, zp)).circle(HOLE / 2).extrude(2 * EAR_T + 2))
        c = c.cut(cq.Workplane('YZ', origin=(xs - EAR_T - 0.01, ye, zp)).polygon(6, NUT_AC).extrude(NUT_T))   # nut trap, back face
    p = box(MX[1], PLATE_X1, PLATE_Y0, PLATE_Y1, Z_CAR, Z_CAR + PLATE_T)
    p = p.union(box(PLATE_X1 - 4, PLATE_X1, PLATE_Y0, PLATE_Y1, Z_CAR - 15, Z_CAR))         # front rib
    p = p.union(box(x1 - 1, PLATE_X1, PLATE_Y0, PLATE_Y0 + 4, Z_CAR - 15, Z_CAR))           # end gussets
    p = p.union(box(x1 - 1, PLATE_X1, PLATE_Y1 - 4, PLATE_Y1, Z_CAR - 15, Z_CAR))
    c = c.union(p)
    for sy in (-1, 1):
        xc = PX + SV['SHAFT'] - SV['L'] / 2; yc = sy * Y_ARM
        c = c.cut(box(xc - SV['L'] / 2 - 0.2, xc + SV['L'] / 2 + 0.2, yc - SV['W'] / 2 - 0.2, yc + SV['W'] / 2 + 0.2, Z_CAR - 16, Z_CAR + PLATE_T + 1))
        for dx in (-SV['PITCH'] / 2, SV['PITCH'] / 2):
            c = c.cut(cq.Workplane('XY').workplane(offset=Z_CAR - 1).center(xc + dx, yc).circle(0.9).extrude(PLATE_T + 2))
    return c

def carriage_front():
    """4A: front half (toward the rocket) with the servo shelf; the screw heads sit on its ears."""
    xs = (MX[0] + MX[1]) / 2
    return _carriage().intersect(box(xs + SPLIT_GAP / 2, 0, -100, 100, Z_CAR - 60, Z_CAR + 60))

def carriage_back():
    """4B: back half with the 2 nut traps."""
    xs = (MX[0] + MX[1]) / 2
    return _carriage().intersect(box(-400, xs - SPLIT_GAP / 2, -100, 100, Z_CAR - 60, Z_CAR + 60))

def carriage():
    """Both halves as installed (for the sweep and the drawing)."""
    return carriage_front().union(carriage_back())

def arm(sy=1, open_=False):
    """Clamp arm for the +y (sy=1) or -y (sy=-1) servo, closed by default."""
    import math
    zh = z_hub(); hx, hy = PX, Y_ARM
    a0, a1 = CRADLE
    ang = [math.radians(a) for a in np.linspace(a0, a1, 24)]
    outer = [(R_OUT * math.cos(t), R_OUT * math.sin(t)) for t in ang]
    inner = [(R_IN * math.cos(t), R_IN * math.sin(t)) for t in ang[::-1]]
    cr = cq.Workplane('XY').workplane(offset=zh - 4).polyline(outer + inner).close().extrude(ARM_T + 8)
    tb = (R_OUT * math.cos(math.radians(150)), R_OUT * math.sin(math.radians(150)))
    vx, vy = tb[0] - hx, tb[1] - hy; n = math.hypot(vx, vy); nx, ny = -vy / n * ARM_W / 2, vx / n * ARM_W / 2
    bar = cq.Workplane('XY').workplane(offset=zh).polyline([(hx + nx, hy + ny), (tb[0] + nx, tb[1] + ny), (tb[0] - nx, tb[1] - ny), (hx - nx, hy - ny)]).close().extrude(ARM_T)
    hub = cq.Workplane('XY').workplane(offset=zh).center(hx, hy).circle(HUB_R).extrude(ARM_T)
    a = hub.union(bar).union(cr)
    a = a.cut(cq.Workplane('XY').workplane(offset=zh - 1).center(hx, hy).circle(3.2).extrude(ARM_T + 2))      # horn screw access
    horn = cq.Workplane('XY').workplane(offset=zh - 0.01).center(hx, hy).slot2D(34.0, 6.4, angle=math.degrees(math.atan2(vy, vx))).extrude(1.8)
    a = a.cut(horn)                                                    # single-arm horn pocket underneath
    if sy < 0: a = a.mirror('XZ')
    if open_: a = a.rotate((PX, sy * Y_ARM, 0), (PX, sy * Y_ARM, 1), sy * OPEN_DEG)
    return a

def servo(sy=1):
    """Phantom MG90S for drawings / clearance (body, tabs, gear top, shaft)."""
    xc = PX + SV['SHAFT'] - SV['L'] / 2; yc = sy * Y_ARM; zb = Z_CAR + PLATE_T - SV['BELOW']
    s = box(xc - SV['L'] / 2, xc + SV['L'] / 2, yc - SV['W'] / 2, yc + SV['W'] / 2, zb, zb + 22.7)
    s = s.union(box(xc - SV['TAB_L'] / 2, xc + SV['TAB_L'] / 2, yc - SV['W'] / 2, yc + SV['W'] / 2, zb + SV['BELOW'], zb + SV['BELOW'] + SV['TAB_T']))
    s = s.union(cq.Workplane('XY').workplane(offset=zb + 22.7).center(PX, yc).circle(5.9).extrude(4.0))
    s = s.union(cq.Workplane('XY').workplane(offset=zb + 26.7).center(PX, yc).circle(2.4).extrude(3.2))
    return s

def parts():
    return {'1_saddle_lower_mast': lower(), '2_upper_mast': upper(), '3_hook_arm': hook_arm(),
            '4a_clamp_carriage_front': carriage_front(), '4b_clamp_carriage_back': carriage_back(), '5_clamp_arm_pos_y': arm(1), '6_clamp_arm_neg_y': arm(-1)}

PRINT = {   # orientation on the bed (rotation about x, deg) and notes
    '1_saddle_lower_mast': (0, 'upright, saddle on the bed; 4 walls, 15-20 % infill; no supports (bridges <= 25 mm)'),
    '2_upper_mast': (180, 'upside down: top slab on the bed, socket up; 4 walls, 15 % infill; no supports'),
    '3_hook_arm': (0, 'as drawn, flat underside on the bed; 4 walls, 40 % infill'),
    '4a_clamp_carriage_front': (180, 'upside down: shelf on the bed; 4 walls, 30 % infill; no supports'),
    '4b_clamp_carriage_back': (0, 'as drawn, collar end on the bed; 4 walls, 30 % infill; no supports'),
    '5_clamp_arm_pos_y': (180, 'upside down: arm top on the bed, horn pocket up; 4 walls, 40 % infill'),
    '6_clamp_arm_neg_y': (180, 'upside down: arm top on the bed, horn pocket up; 4 walls, 40 % infill'),
}

if __name__ == '__main__':
    out = os.path.join(here, '..')
    P = parts()
    for k, s in P.items():
        cq.exporters.export(s, os.path.join(out, f'SLDP-GS-004_{k}.step'))
        rx = PRINT[k][0]
        sp = s.rotate((0, 0, 0), (1, 0, 0), rx) if rx else s
        bb = sp.val().BoundingBox()
        sp = sp.translate((-bb.xmin, -bb.ymin, -bb.zmin))
        cq.exporters.export(sp, os.path.join(out, f'SLDP-GS-004_{k}_print.stl'), tolerance=0.05, angularTolerance=0.2)
        if k == '1_saddle_lower_mast':                                  # fit test: bottom 45 mm of the saddle
            ft = saddle().intersect(box(-400, 0, -60, 60, DESK_Z - 1, DESK_Z + 45.0))
            bf = ft.val().BoundingBox()
            cq.exporters.export(ft.translate((-bf.xmin, -bf.ymin, -bf.zmin)), os.path.join(out, 'SLDP-GS-004_1_saddle_fit_test_print.stl'), tolerance=0.05, angularTolerance=0.2)
        bb = sp.val().BoundingBox()
        print(f'{k}: {bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f} mm on the bed, {sp.val().Volume() / 1000:.0f} cm3 solid')
