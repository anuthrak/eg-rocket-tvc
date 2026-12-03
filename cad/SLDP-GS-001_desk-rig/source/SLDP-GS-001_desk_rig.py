"""
SLDP-GS-001  Desk rig, Rev D: 2-axis gimbal (nested rings) that holds the SLDP-ST-008 rocket by its CG, cantilevered
off the desk edge on an arm, so the TVC can be tested in closed loop with the rocket free in pitch + yaw and roll locked.

RIG FRAME (all coordinates here): origin = pivot point (both gimbal axes cross here), z up along the rocket axis at
neutral, +x = rocket 0 deg (= TVC gimbal axis X), +y = rocket 90 deg (avionics bay door side). Rocket tail z = -P_Z.
Desk top at z = -DESK_H, desk edge at x = -REACH (the arm runs along -x onto the desk).

Rev D (2026-12-02): ball-bearing pivots. A 683ZZ (3 x 7 x 3) is pressed into the INNER part of each pivot (collar posts,
middle-ring outer bosses) and the M3 x 12 tip runs through its bore; the inner race stays still on the screw, the outer race
turns with the inner part. A printed spacer ring (item 14) between the outer part and the inner race sets the axial play.
Middle ring bottom 1.5 lower (3 mm wall under the bearing). New: pocket-fit coupon (item 0B). Everything else as Rev C.

Rev C (2026-11-22) changes the part that holds the rocket and the pivots:
  COLLAR (item 1)       ONE printed part: a clamp band in two halves joined by a print-in-place hinge at 90 deg and
                        closed by one M3 x 12 at 270 deg (self-tapping into a printed pilot; printed knob, item 2).
                        No screws into the rocket: it clamps the body anywhere between z 133 and 238 from the tail
                        (below the door frame), so the PIVOT HEIGHT ON THE ROCKET IS ADJUSTABLE 200..287 mm (P_Z) with
                        the rocket on the rig: loosen one turn, slide, retighten. Two posts at 0/180 deg rise from the
                        band to the pivot. Bore grooves let it pass the strakes and the screw heads at 215 / 232.
                        A 1 mm scale on the +y face of the +x post reads the pivot height against the A|B seam (z 200).
  PIVOTS (all 4)        no nuts, no clamping: an M3 x 12 threads (printed pilot) into the OUTER part of each pivot from
                        outside -- head in a counterbore, reachable with a 2.5 mm hex key with the rocket on the rig --
                        and its tip is the axle, turning in a plain dia 3.4 hole in the INNER part. Tightening the screw
                        only clamps the part it is threaded into, so it cannot pinch the pivot (Rev B: 2-4 N mm).
  MIDDLE RING (item 3)  inner bosses at +/-x take the inner-axis screws; free holes at +/-y for the outer-axis tips.
  OUTER RING (item 4)   outer-axis screws thread in at +/-y; tether clip + barrel-jack saddle next to the +y pivot.
  ARM (5), BASE (6)     unchanged from Rev B.
Stops: a dia 4 peg on the moving part runs in a +/-30 deg arc slot in the fixed part, on every pivot (as Rev B).
Cable: soft silicone pair from the barrel-jack pigtail (saddle on the outer ring) through the tether clip, a slack
loop, the zip-tie slot in the +x post at the inner pivot, then taped to the body up to the door.
"""
import os, numpy as np, cadquery as cq

# ---------------- interface (SLDP-GA-004 / ST-008) ----------------
P_Z     = 247.0          # nominal pivot height above the rocket tail (drawing / STEP position); adjustable P_RANGE
REACH   = 220.0          # desk edge to rocket axis (>= 210)
DESK_H  = 40.0           # pivot above the desk top
RO      = 39.3           # rocket body radius (OD 78.6)
JOINT_Z = 215.0          # B lower joint screws (90/270 deg, heads ~1.7 proud), from the tail
SLED_SCREW_Z = 232.0     # sled screws at 0/180 deg (heads ~1.7 proud)
DOOR_Z0 = 238.0          # door frame bottom (frame 1.2 proud over 44..136 deg): the band stays below
STRAKE_ANG, STRAKE_TOP = (55, 145, 235, 325), 170.0     # part A strakes (1.5 proud) up to z 170
SEAM_Z  = 200.0          # A|B seam, the scale reference

# ---------------- collar (item 1) ----------------
BAND_H, BAND_T, BAND_CLR = 18.0, 3.5, 0.2       # clamp band height, wall, radial clearance on the body (open)
POST_UP = 58.0                                  # pivot above the band centre
SPLIT_GAP = 1.5                                 # clamp gap at 270 deg as printed (closes ~1.3 on the body)
HINGE_GAP = 0.6                                 # band split at the hinge (90 deg)
POST_R, POST_W, POST_TOP = (42.2, 49.0), 14.0, 14.0     # posts at 0/180: radial faces (1.2 off the screw heads), width (y), top above the pin
GROOVES = [(a, 7.0, 41.9) for a in (0, 90, 180, 270)] + [(a, 5.5, 41.6) for a in STRAKE_ANG]   # (deg, width, to r)
HINGE_R, PIN_R, KN_R, KN_CLR, KN_GAP = 46.9, 1.6, 3.5, 0.35, 0.5   # hinge axis r, printed pin, knuckle r, clearances
LUG_T = (4.0, 6.5)                              # clamp lugs: head side (clearance) / threaded side
SCREW_R = 50.0                                  # clamp screw axis distance from the rocket axis (along -y)
LUG_R1 = 55.0                                   # lugs reach out to r
WEIGHT_ANG = (45, 135, 225, 315)                # side-weight bosses on the band (M3 pilots)
TIE_Z = -14.0                                   # zip-tie slot in the +x post for the cable (below the pin)
R_H = 18.0                                      # hinge test coupon height
P_RANGE = (SEAM_Z, 0.0)                         # filled below

# ---------------- rings / arm / base ----------------
GAP     = 1.0                     # axial gap at every pivot (no washers needed)
MR      = (62.0, 68.0, 10.0)      # middle ring r in, r out, height
OR      = (75.0, 83.0, 10.0)      # outer ring r in, r out, height
BOSS_Z  = (-5.0, 12.0)            # pivot bosses z range: flush with the ring bottoms (print flat, no supports)
PEG_D, PEG_L, PEG_R = 4.0, 2.8, 8.0      # stop peg dia, length, offset above the pin axis
SLOT_W, SLOT_D, STOP = 5.0, 2.5, 30.0    # stop slot width, depth, hard stop angle
HOLE    = 3.4                     # free hole (axle tip / clearance)
PILOT   = 2.5                     # printed pilot for an M3 to cut its own thread
CBORE   = 6.2                     # counterbore for an M3 socket head (dia 5.5) + hex key
SCREW_L, ENGAGE = 12.0, 6.5       # all pivot screws M3 x 12: 6.5 thread engagement, 5.5 tip = axle
# ---- Rev D: bearing pivots
BRG_d, BRG_D, BRG_B = 3.0, 7.0, 3.0      # 683ZZ bore, OD, width
BRG_FIT = 7.0                     # printed pocket dia (light press); set from the item 0B coupon (6.9 / 7.0 / 7.1)
RELIEF_D, RELIEF_T = 5.2, 0.4     # pocket floor relief: the floor touches the outer race only
SP_ID, SP_OD, SP_T = 3.3, 4.4, 0.85      # item 14 spacer ring: touches the inner race only (683 inner-race land ~4.4-4.6)
MR_DROP = 1.5                     # middle ring bottom lowered: 3 mm wall under the outer-axis bearings
ARM_W, ARM_Z = 24.0, (-5.0, 25.0) # arm box: width, z range
FL      = (-115.0, 5.0)           # flange joint plane x, flange thickness (each side)
FL_W, FL_Z = 40.0, (-5.0, 30.0)
BASE_X  = (-305.0, -230.0)        # base on the desk (front 10 behind the desk edge)
BASE_W  = 70.0
CLIP_ANG, SADDLE_ANG = 112.0, 140.0      # tether clip / barrel-jack saddle on the outer ring top, next to the +y pivot

r_in = RO + BAND_CLR; r_band = r_in + BAND_T
Z_B0 = -POST_UP - BAND_H / 2; Z_B1 = -POST_UP + BAND_H / 2          # band z in the rig frame (-67 .. -49)
# pivot height range on the rocket: band top <= DOOR_Z0, band bottom >= 133 (well clear of the vents' top 152? no --
# the band only needs a smooth body; the strake grooves let it go below 170)
BAND_MIN_Z0 = 133.0
P_RANGE = (BAND_MIN_Z0 - Z_B0, DOOR_Z0 - Z_B1)                       # (200, 287)
P_USE = (P_RANGE[0], 270.0)   # sweep_check: above ~271 the grid fins reach the outer ring at +/-29 deg on both axes
x_post0, x_post1 = POST_R
x_mb = x_post1 + GAP                                                 # middle-ring inner boss face (x = 50)
y_mb = 74.0                                                          # middle-ring outer boss face (outer ring flat at y_mb + GAP)
zc = lambda zt: zt - P_Z                                             # tail z -> rig z (nominal setting)
pol = lambda deg, r: (r * np.cos(np.radians(deg)), r * np.sin(np.radians(deg)))
def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))

def annulus(r0, r1, z0, z1):
    return cq.Workplane('XY').workplane(offset=z0).circle(r1).circle(r0).extrude(z1 - z0)

def cyl_x(r, x0, x1, y, z):
    return cq.Workplane('YZ').workplane(offset=x0).center(y, z).circle(r).extrude(x1 - x0)

def cyl_y(r, y0, y1, x, z):
    return cq.Workplane('XZ').workplane(offset=-y1).center(x, z).circle(r).extrude(y1 - y0)

def arc_slot_x(face_x, depth, sign=1):
    """Stop slot on a plane x = face_x (going +sign*x into the part): circle-swept arc, radius PEG_R about the
    x axis, centred on +z, the peg (dia PEG_D) stops at +/-STOP."""
    half = STOP - np.degrees((SLOT_W - PEG_D) / 2 / PEG_R)     # slot centreline half-angle so the peg stops at STOP
    s = None
    for a in np.linspace(-half, half, 25):
        y, z = -PEG_R * np.sin(np.radians(a)), PEG_R * np.cos(np.radians(a))
        x0 = face_x if sign > 0 else face_x - depth
        c = cyl_x(SLOT_W / 2, x0 - 0.01, x0 + depth + 0.01, y, z)
        s = c if s is None else s.union(c)
    return s

def arc_slot_y(face_y, depth):
    half = STOP - np.degrees((SLOT_W - PEG_D) / 2 / PEG_R)
    s = None
    for a in np.linspace(-half, half, 25):
        x, z = PEG_R * np.sin(np.radians(a)), PEG_R * np.cos(np.radians(a))
        c = cyl_y(SLOT_W / 2, face_y - 0.01, face_y + depth + 0.01, x, z)
        s = c if s is None else s.union(c)
    return s

def revolve_rz(pts, cx, cy):
    """Solid of revolution about a vertical axis at (cx, cy) from an (r, z) profile."""
    return cq.Workplane('XZ').polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0)).translate((cx, cy, 0))

def sector(r0, r1, a0, a1, z0, z1, n=48):
    pts = [pol(a, r1) for a in np.linspace(a0, a1, n)] + [pol(a, r0) for a in np.linspace(a1, a0, n)]
    return cq.Workplane('XY').workplane(offset=z0).polyline(pts).close().extrude(z1 - z0)

def cyl_r(r, ang, r0, r1, z):
    """Radial cylinder (axis along the direction ang) from radius r0 to r1 at height z."""
    return cq.Workplane('YZ').workplane(offset=r0).center(0, z).circle(r).extrude(r1 - r0).rotate((0, 0, 0), (0, 0, 1), ang)

# ---------------- item 1: collar (one piece: 2 band halves + print-in-place hinge) ----------------
def hinge(z0, z1):
    """3 knuckles about a vertical axis at (0, HINGE_R): half B (-x) owns the bottom + top knuckles and the pin,
    half A (+x) the middle one. Knuckle faces are 45 deg cones (downward faces rise toward the pin) so every layer
    overhangs <= 45 deg: prints without supports."""
    h = (z1 - z0) / 3; za, zb = z0 + h, z0 + 2 * h; c = KN_R - (PIN_R + KN_CLR); g = KN_GAP * np.sqrt(2)
    ri = PIN_R + KN_CLR
    # half A middle knuckle: bottom cone z = za + (KN_R - r), top cone z = zb - g + (KN_R - r)
    A = revolve_rz([(ri, za + c), (KN_R, za), (KN_R, zb - g), (ri, zb - g + c)], 0, HINGE_R)
    # half B: pin through, bottom knuckle (top cone under A), top knuckle (bottom cone over A)
    Bb = revolve_rz([(0, z0), (KN_R, z0), (KN_R, za - g), (ri, za - g + c), (PIN_R, za - g + c), (PIN_R, z1), (0, z1)], 0, HINGE_R)
    Bt = revolve_rz([(PIN_R, zb + c), (ri, zb + c), (KN_R, zb), (KN_R, z1), (PIN_R, z1)], 0, HINGE_R)
    keep = cq.Workplane('XY').workplane(offset=z0 - 1).center(0, HINGE_R).circle(KN_R + KN_CLR + 0.05).extrude(z1 - z0 + 2)
    # necks (full height, kept KN_CLR+ off the other half's knuckles) + a slab joining each knuckle
    nA = box(HINGE_GAP / 2, KN_R + 1.5, r_band - 3, HINGE_R + 1.0, z0, z1).cut(keep)
    nA = nA.union(box(HINGE_GAP / 2, KN_R + 1.5, r_band - 3, HINGE_R + 1.0, za + c + 0.3, zb - g - 0.3)
                  .cut(cq.Workplane('XY').workplane(offset=z0 - 1).center(0, HINGE_R).circle(KN_R - 0.4).extrude(z1 - z0 + 2)))
    nB = box(-KN_R - 1.5, -HINGE_GAP / 2, r_band - 3, HINGE_R + 1.0, z0, z1).cut(keep)
    for (q0, q1) in ((z0, za - g - 0.3), (zb + c + 0.3, z1)):
        nB = nB.union(box(-KN_R - 1.5, -HINGE_GAP / 2, r_band - 3, HINGE_R + 1.0, q0, q1)
                      .cut(cq.Workplane('XY').workplane(offset=z0 - 1).center(0, HINGE_R).circle(KN_R - 0.4).extrude(z1 - z0 + 2)))
    return A.union(nA), Bb.union(Bt).union(nB)

def scale_marks(post):
    """1 mm ticks on the +y face of the +x post: the A|B seam lines up with the tick of the current pivot height."""
    yf = POST_W / 2
    for k in range(0, int(SEAM_Z - Z_B1 + 18) + 1):
        P = SEAM_Z + k                    # pivot height (from the tail) when the seam sits at this tick
        z = -(P - SEAM_Z)
        if z < Z_B0 + 1: break
        ln = 4.0 if k % 10 == 0 else (2.5 if k % 5 == 0 else 1.5)
        post = post.cut(box(x_post0 - 0.01, x_post0 + ln, yf - 0.4, yf + 0.01, z - 0.2, z + 0.2))
    return post

def collar():
    z0, z1 = Z_B0, Z_B1
    band = sector(r_in, r_band, 0, 360, z0, z1, n=180)
    for a, w, rr in GROOVES:                                                        # pass strakes + screw heads
        band = band.cut(box(r_in - 1, rr, -w / 2, w / 2, z0 - 1, z1 + 1).rotate((0, 0, 0), (0, 0, 1), a))
    for a in WEIGHT_ANG:                                                            # side-weight bosses
        band = band.union(cyl_r(3.5, a, r_band - 1, r_band + 4, (z0 + z1) / 2)).cut(cyl_r(PILOT / 2, a, r_in + 1.0, r_band + 5, (z0 + z1) / 2))
    # posts at 0 / 180 deg
    for sx in (1, -1):
        p = box(x_post0, x_post1, -POST_W / 2, POST_W / 2, z0, POST_TOP)
        p = p.cut(cyl_x(HOLE / 2, x_post0 - 1, x_post1 + 1, 0, 0))                 # axle hole (screw tip)
        p = p.cut(cyl_x(BRG_FIT / 2, x_post1 - BRG_B, x_post1 + 1, 0, 0))           # Rev D: 683ZZ pocket, outer face
        p = p.cut(cyl_x(RELIEF_D / 2, x_post1 - BRG_B - RELIEF_T, x_post1 - BRG_B + 0.01, 0, 0))   # floor relief
        p = p.union(cyl_x(PEG_D / 2, x_post1 - 0.01, x_post1 + PEG_L, 0, PEG_R))    # stop peg
        p = p.cut(box(x_post0 + 2.0, x_post0 + 4.2, -POST_W / 2 - 1, POST_W / 2 + 1, TIE_Z - 2.25, TIE_Z + 2.25))  # zip-tie slot
        for sy in (1, -1):                                                          # side-weight pilots at pivot height
            y0, y1 = (POST_W / 2 - 6, POST_W / 2 + 1) if sy > 0 else (-POST_W / 2 - 1, -POST_W / 2 + 6)
            p = p.cut(cq.Workplane('XZ').workplane(offset=-y1).center((x_post0 + x_post1) / 2, -6.0).circle(PILOT / 2).extrude(y1 - y0))
        if sx > 0: p = scale_marks(p)
        band = band.union(p if sx > 0 else p.rotate((0, 0, 0), (0, 0, 1), 180))
    band = band.cut(cq.Workplane('XY').workplane(offset=z0 - 1).circle(r_in).extrude(z1 - z0 + 2))
    # clamp lugs at 270 deg (-y): split the band, lug A on +x (head side), lug B on -x (threaded)
    zm = (z0 + z1) / 2
    lugA = box(SPLIT_GAP / 2, SPLIT_GAP / 2 + LUG_T[0], -LUG_R1, -r_band + 1.5, z0, z1)
    lugB = box(-SPLIT_GAP / 2 - LUG_T[1], -SPLIT_GAP / 2, -LUG_R1, -r_band + 1.5, z0, z1)
    band = band.union(lugA).union(lugB)
    band = band.cut(box(-SPLIT_GAP / 2, SPLIT_GAP / 2, -LUG_R1 - 1, -r_in + 1, z0 - 1, z1 + 1))       # clamp split
    band = band.cut(cyl_x(HOLE / 2, SPLIT_GAP / 2 - 0.1, SPLIT_GAP / 2 + LUG_T[0] + 0.1, -SCREW_R, zm))
    band = band.cut(cyl_x(PILOT / 2, -SPLIT_GAP / 2 - LUG_T[1] - 0.1, -SPLIT_GAP / 2 + 0.1, -SCREW_R, zm))
    # hinge at 90 deg (+y): split, then add the knuckles
    band = band.cut(box(-HINGE_GAP / 2, HINGE_GAP / 2, r_in - 1, HINGE_R + KN_R + 2, z0 - 1, z1 + 1))
    band = band.cut(cq.Workplane('XY').workplane(offset=z0 - 1).center(0, HINGE_R).circle(KN_R + KN_CLR + 0.05).extrude(z1 - z0 + 2))
    hA, hB = hinge(z0, z1)
    halfA = band.intersect(box(0, 80, -80, 80, z0 - 1, POST_TOP + 5)).union(hA)
    halfB = band.intersect(box(-80, 0, -80, 80, z0 - 1, POST_TOP + 5)).union(hB)
    split = box(-SPLIT_GAP / 2, SPLIT_GAP / 2, -LUG_R1 - 1, -r_in + 1, z0 - 1, z1 + 1)       # re-cut after halving
    return halfA.cut(split), halfB.cut(split)

def hinge_test():
    """10-minute coupon: the item 1 hinge with two short tabs, to check the print-in-place clearance on your printer."""
    hA, hB = hinge(0.0, R_H)
    tA = box(HINGE_GAP / 2, 14, r_band - 3, HINGE_R - KN_R - 0.2, 0, R_H)
    tB = box(-14, -HINGE_GAP / 2, r_band - 3, HINGE_R - KN_R - 0.2, 0, R_H)
    return hA.union(tA).union(hB).union(tB)

def knob():
    """Item 2: printed knob pressed onto the M3 x 12 socket head (head dia 5.5 x 3): a thumbscrew without buying one.
    Built in its own frame: axis z, open (head) side at z = 0."""
    k = cq.Workplane('XY').polygon(12, 13.0).extrude(5.5).edges('|Z').fillet(0.8)
    k = k.cut(cq.Workplane('XY').circle(5.75 / 2).extrude(3.2))                    # press-fit pocket for the head
    k = k.cut(cq.Workplane('XY').circle(1.6).extrude(6))                            # 2.5 hex key still reaches the socket
    return k

# ---------------- item 3: middle ring ----------------
def middle_ring():
    r0, r1, h = MR
    zb = BOSS_Z[0] - MR_DROP                                                        # Rev D: bottom 1.5 lower
    m = annulus(r0, r1, -h / 2 - MR_DROP, h / 2)
    for sx in (1, -1):                                                              # inner bosses (axis x)
        x0, x1 = (x_mb, r0 + 1) if sx > 0 else (-r0 - 1, -x_mb)
        m = m.union(box(x0, x1, -8, 8, zb, BOSS_Z[1]))
    for sy in (1, -1):                                                              # outer bosses (axis y)
        y0, y1 = (r1 - 1, y_mb) if sy > 0 else (-y_mb, -r1 + 1)
        m = m.union(box(-8, 8, y0, y1, zb, BOSS_Z[1]))
    xh = x_mb + ENGAGE                                                              # head seat
    for sx in (1, -1):                                                              # inner-axis screws thread in from outside
        a, b = (xh, r1 + 1) if sx > 0 else (-r1 - 1, -xh)
        m = m.cut(cyl_x(CBORE / 2, a, b, 0, 0))
        a, b = (x_mb - 0.1, xh + 0.1) if sx > 0 else (-xh - 0.1, -x_mb + 0.1)
        m = m.cut(cyl_x(PILOT / 2, a, b, 0, 0))
    m = m.cut(cyl_y(HOLE / 2, -y_mb - 1, y_mb + 1, 0, 0))                           # free holes for the outer-axis tips
    for sy in (1, -1):                                                              # Rev D: 683ZZ pockets, outer faces
        a, b = (y_mb - BRG_B, y_mb + 1) if sy > 0 else (-y_mb - 1, -y_mb + BRG_B)
        m = m.cut(cyl_y(BRG_FIT / 2, a, b, 0, 0))
        a, b = (y_mb - BRG_B - RELIEF_T, y_mb - BRG_B + 0.01) if sy > 0 else (-y_mb + BRG_B - 0.01, -y_mb + BRG_B + RELIEF_T)
        m = m.cut(cyl_y(RELIEF_D / 2, a, b, 0, 0))
    m = m.cut(arc_slot_x(x_mb, SLOT_D, 1))                                          # stop slots for the post pegs
    m = m.cut(arc_slot_x(x_mb, SLOT_D, 1).rotate((0, 0, 0), (0, 0, 1), 180))
    for sy in (1, -1):                                                              # pegs for the outer stops
        p = cyl_y(PEG_D / 2, y_mb - 0.01, y_mb + PEG_L, 0, PEG_R)
        m = m.union(p if sy > 0 else p.rotate((0, 0, 0), (0, 0, 1), 180))
    return m

# ---------------- item 4: outer ring + arm stub + cable clip + barrel-jack saddle ----------------
def outer_ring():
    r0, r1, h = OR
    yf = y_mb + GAP                                                                 # flat pivot face
    o = annulus(r0, r1, -h / 2, h / 2)
    for sy in (1, -1):
        y0, y1 = (yf, r1) if sy > 0 else (-r1, -yf)
        o = o.union(box(-18, 18, y0, y1, *BOSS_Z))
        c0, c1 = (yf - 6, yf) if sy > 0 else (-yf, -yf + 6)
        o = o.cut(box(-18, 18, c0, c1, BOSS_Z[0] - 1, BOSS_Z[1] + 1))             # flat for the middle-ring boss sweep
    yh = yf + ENGAGE
    for sy in (1, -1):                                                              # outer-axis screws thread in from outside
        a, b = (yh, r1 + 2) if sy > 0 else (-r1 - 2, -yh)
        o = o.cut(cyl_y(CBORE / 2, a, b, 0, 0))
        a, b = (yf - 0.1, yh + 0.1) if sy > 0 else (-yh - 0.1, -yf + 0.1)
        o = o.cut(cyl_y(PILOT / 2, a, b, 0, 0))
    s = arc_slot_y(yf, SLOT_D); o = o.cut(s).cut(s.rotate((0, 0, 0), (0, 0, 1), 180))
    # arm stub along -x with the flange
    xs = -np.sqrt(r1 ** 2 - (ARM_W / 2) ** 2) + 2
    o = o.union(box(FL[0], xs, -ARM_W / 2, ARM_W / 2, ARM_Z[0], ARM_Z[1]))
    o = o.union(box(FL[0], FL[0] + FL[1], -FL_W / 2, FL_W / 2, FL_Z[0], FL_Z[1]))
    o = o.cut(annulus(0, r0, -h / 2 - 1, ARM_Z[1] + 1))                              # keep the ring bore clear
    for y in (-14, 14):
        for z in (0, 22):
            o = o.cut(cyl_x(HOLE / 2, FL[0] - 1, FL[0] + FL[1] + 1, y, z))
    rm = (r0 + r1) / 2; zt = h / 2
    # tether clip: an upright C (opening up) across the ring top, for the soft power pair (twisted ~5 mm)
    clip = (cq.Workplane('YZ').center(0, zt + 5.2).circle(5.2).circle(3.2).extrude(6.0, both=True)
            .cut(box(-4.0, 4.0, -2.2, 2.2, zt + 8.0, zt + 12.0).rotate((0, 0, 0), (0, 1, 0), 90))
            .union(box(-4.0, 4.0, -3.0, 3.0, zt - 0.5, zt + 1.5)))
    clip = clip.cut(cq.Workplane('XY').workplane(offset=zt + 8.4).rect(30, 4.4).extrude(5))     # opening on top
    clip = clip.translate((rm, 0, 0)).rotate((0, 0, 0), (0, 0, 1), CLIP_ANG)
    o = o.union(clip)
    # barrel-jack saddle: a tangential cradle (dia 11.5) on the ring top with 2 zip-tie slots under it
    sad = box(-12, 12, -4.0, 4.0, zt - 0.5, zt + 7.0)
    sad = sad.cut(cq.Workplane('YZ').workplane(offset=-13).center(0, zt + 7.0 + 2.0).circle(5.75).extrude(26).rotate((0, 0, 0), (0, 0, 1), 90))
    for t in (-7.0, 7.0):
        sad = sad.cut(box(t - 2.2, t + 2.2, -5, 5, zt + 1.0, zt + 2.6))
    sad = sad.rotate((0, 0, 0), (0, 0, 1), 0).translate((0, rm, 0)).rotate((0, 0, 0), (0, 0, 1), SADDLE_ANG - 90)
    o = o.union(sad)
    return o

# ---------------- Rev D: item 13 bearing (purchased, model only), item 14 spacer, item 0B coupon ----------------
def bearing(axis_dir=(1, 0, 0), face=(0, 0, 0)):
    """683ZZ, simplified (outer race, shields, inner race), face = outer side of the bearing, axis_dir points INTO the part."""
    pl = cq.Plane(origin=face, xDir=(0, 0, 1) if abs(axis_dir[2]) < 0.5 else (1, 0, 0), normal=axis_dir)
    W = cq.Workplane(pl)
    outer = W.circle(BRG_D / 2).circle(BRG_D / 2 - 0.6).extrude(BRG_B)
    inner = W.circle(BRG_d / 2 + 0.6).circle(BRG_d / 2).extrude(BRG_B)
    shields = W.workplane(offset=0.15).circle(BRG_D / 2 - 0.6).circle(BRG_d / 2 + 0.8).extrude(BRG_B - 0.3)
    return outer.union(inner).union(shields)

def spacer():
    """Item 14: printed spacer ring, axis z, 0..SP_T."""
    return cq.Workplane('XY').circle(SP_OD / 2).circle(SP_ID / 2).extrude(SP_T)

def coupon():
    """Item 0B: 3 pockets dia 6.9 / 7.0 / 7.1 x 3 (+ relief, dia 3.4 thru) in a 42 x 14 x 8 bar, 1-3 dimples mark them.
    Press a bearing into each by thumb: use the one that holds it without cracking for BRG_FIT."""
    b = cq.Workplane('XY').box(42, 14, 8, centered=(True, True, False))
    for i, d in enumerate((6.9, 7.0, 7.1)):
        x = -13 + 13 * i
        b = b.cut(cq.Workplane('XY').workplane(offset=8 - BRG_B).center(x, 0).circle(d / 2).extrude(BRG_B + 1))
        b = b.cut(cq.Workplane('XY').workplane(offset=8 - BRG_B - RELIEF_T).center(x, 0).circle(RELIEF_D / 2).extrude(RELIEF_T + 0.01))
        b = b.cut(cq.Workplane('XY').workplane(offset=-1).center(x, 0).circle(HOLE / 2).extrude(10))
        for k in range(i + 1):                                                      # 1, 2, 3 dimples on the side
            b = b.cut(cq.Workplane('XZ').workplane(offset=8).center(x - 2.5 * i + 5 * k, 4).circle(0.8).extrude(1.0))
    return b

# ---------------- item 5: arm ----------------
def arm():
    x0, x1 = BASE_X[0], FL[0]
    a = box(x0, x1, -ARM_W / 2, ARM_W / 2, ARM_Z[0], ARM_Z[1])
    a = a.union(box(x1 - FL[1], x1, -FL_W / 2, FL_W / 2, FL_Z[0], FL_Z[1]))
    for y in (-14, 14):
        for z in (0, 22):
            a = a.cut(cyl_x(HOLE / 2, x1 - FL[1] - 1, x1 + 1, y, z))
    for x in (BASE_X[0] + 18, BASE_X[1] - 18):                                      # 2 bolts into the base
        a = a.cut(cq.Workplane('XY').workplane(offset=ARM_Z[0] - 1).center(x, 0).circle(HOLE / 2).extrude(ARM_Z[1] - ARM_Z[0] + 2))
    return a

# ---------------- item 6: base ----------------
def base():
    z0, z1 = -DESK_H, ARM_Z[0]
    b = box(BASE_X[0], BASE_X[1], -BASE_W / 2, BASE_W / 2, z0, z1)
    b = b.cut(box(BASE_X[0] - 1, BASE_X[1] + 1, -BASE_W / 2 - 1, -BASE_W / 2 + 14, z0 + 8, z1 + 1))   # clamp ledges
    b = b.cut(box(BASE_X[0] - 1, BASE_X[1] + 1, BASE_W / 2 - 14, BASE_W / 2 + 1, z0 + 8, z1 + 1))
    for x in (BASE_X[0] + 18, BASE_X[1] - 18):
        b = b.cut(cq.Workplane('XY').workplane(offset=z1 - 15).center(x, 0).circle(HOLE / 2).extrude(16))
        b = b.cut(box(x - 2.9, x + 2.9, -ARM_W / 2 - 1, 2.9, z1 - 8.5, z1 - 5.8))            # nut trap from the side (M3x40 reaches through it)
    return b

def hardware():
    """Simple solids for the clearance check: pivot screws (heads in their counterbores), clamp screw + knob."""
    hw = {}
    rh, hh = 2.75, 3.0
    xh = x_mb + ENGAGE; yh = y_mb + GAP + ENGAGE
    zm = (Z_B0 + Z_B1) / 2
    kn = knob().rotate((0, 0, 0), (0, 1, 0), -90).translate((SPLIT_GAP / 2 + LUG_T[0] + 3.0 + 0.0, -SCREW_R, zm))
    hw['rocket'] = [cyl_x(rh, SPLIT_GAP / 2 + LUG_T[0], SPLIT_GAP / 2 + LUG_T[0] + hh, -SCREW_R, zm), kn]
    hw['middle'] = [cyl_x(rh, xh, xh + hh, 0, 0), cyl_x(rh, -xh - hh, -xh, 0, 0)]
    hw['outer'] = [cyl_y(rh, yh, yh + hh, 0, 0), cyl_y(rh, -yh - hh, -yh, 0, 0)]
    # Rev D: bearings ride with the INNER part (collar posts / middle ring), spacers sit on the screws
    hw['rocket'] += [bearing((-1, 0, 0), (x_post1, 0, 0)), bearing((1, 0, 0), (-x_post1, 0, 0))]
    hw['middle'] += [bearing((0, -1, 0), (0, y_mb, 0)), bearing((0, 1, 0), (0, -y_mb, 0))]
    return hw

def parts():
    a, b = collar()
    return {'1_collar': a.union(b), '1_collar_half_a': a, '1_collar_half_b': b, '2_knob': knob(), '0_hinge_test': hinge_test(),
            '3_middle_ring': middle_ring(), '4_outer_ring': outer_ring(), '5_arm': arm(), '6_base': base(),
            '14_spacer': spacer(), '0B_bearing_coupon': coupon(), '13_bearing_683zz': bearing()}

PRINT = {  # part -> rotation to lay it flat for printing (axis, deg), notes
    '1_collar': (None, 'band on the bed, posts up, hinge prints in place; no supports'),
    '2_knob': (None, 'open side down'),
    '0_hinge_test': (None, 'as is; flex it after printing'),
    '3_middle_ring': (None, 'flat on the bed; bosses need no supports (vertical walls)'),
    '4_outer_ring': (None, 'flat on the bed'),
    '5_arm': (None, 'flat on the bed, 4 walls, 40% infill'),
    '6_base': (None, 'flat on the bed'),
    '14_spacer': (None, 'flat; print 6 (4 + 2 spare), 0.15 layers if you can'),
    '0B_bearing_coupon': (((1, 0, 0), 90), 'on its side: pockets horizontal, the same way they print on items 1 and 3; print it first'),
}

FILE_NAMES = {'0_hinge_test': '0-hinge-test-coupon', '1_collar': '1-collar', '2_knob': '2-clamp-knob', '3_middle_ring': '3-middle-ring',
              '4_outer_ring': '4-outer-ring', '5_arm': '5-arm', '6_base': '6-base', '14_spacer': '14-spacer-ring',
              '0B_bearing_coupon': '0B-bearing-pocket-coupon'}

def clean_stl(path):
    """Re-save through manifold3d (if installed) so the float32 STL stays watertight for the slicer."""
    try:
        import trimesh, manifold3d as m3
    except ImportError:
        return
    q = trimesh.load(path)
    M = m3.Manifold(m3.Mesh(vert_properties=np.asarray(q.vertices, np.float32), tri_verts=np.asarray(q.faces, np.uint32)))
    if M.status() == m3.Error.NoError:
        mm = M.simplify(0.001).to_mesh(); trimesh.Trimesh(mm.vert_properties[:, :3], mm.tri_verts).export(path)

if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    P = parts()
    for k, wp in P.items():
        cq.exporters.export(wp, os.path.join(here, f'gs001_{k}.stl'), tolerance=0.05, angularTolerance=0.1)
    asm = None
    for k in ('1_collar', '3_middle_ring', '4_outer_ring', '5_arm', '6_base'):
        asm = P[k] if asm is None else asm.union(P[k])
    cq.exporters.export(asm, os.path.join(here, 'gs001_asm.stl'), tolerance=0.05, angularTolerance=0.1)
    for k, (rot, note) in PRINT.items():
        wp = P[k]
        if rot: wp = wp.rotate((0, 0, 0), rot[0], rot[1])
        bb = wp.val().BoundingBox(); wp = wp.translate((-bb.center.x, -bb.center.y, -bb.zmin)); bb = wp.val().BoundingBox()
        nm = FILE_NAMES[k]
        cq.exporters.export(P[k], os.path.join(here, f'SLDP-GS-001_{nm}.step'))
        cq.exporters.export(wp, os.path.join(here, f'SLDP-GS-001_{nm}_print.stl'), tolerance=0.03, angularTolerance=0.1)
        clean_stl(os.path.join(here, f'SLDP-GS-001_{nm}_print.stl'))
        print(f'{k}: {bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f} mm, ~{P[k].val().Volume() / 1000 * 1.24:.0f} g solid  ({note})')
    hw = hardware()
    for g, Lst in hw.items():
        u = None
        for s_ in Lst: u = s_ if u is None else u.union(s_)
        cq.exporters.export(u, os.path.join(here, f'gs001_hw_{g}.stl'), tolerance=0.05, angularTolerance=0.1)
    print('pivot nominal', P_Z, 'from the tail; adjustable', [round(v) for v in P_RANGE], '; band z (rig)', Z_B0, Z_B1)
