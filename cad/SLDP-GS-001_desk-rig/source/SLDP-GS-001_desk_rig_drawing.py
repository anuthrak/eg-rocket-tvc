"""
SLDP-GS-001  Desk rig (2-axis gimbal on a desk-edge arm), Rev D -- 5 sheets.
  Rev D: ball-bearing pivots (683ZZ in items 1 and 3), item 3 bottom 1.5 lower, item 14 spacer, item 0B coupon.
  Sheet 4: bearing pivot details 5:1, items 14 and 0B. Sheet 5: exploded assembly of the rig and of both pivots.
  Sheet 1: elevation with the rocket on the rig at the desk edge (1:3, +/-30 deg swing, balloons), notes, parts list.
  Sheet 2: item 1 collar (one piece, hinged, slides on the body): top / front / side views 1:1, isometric,
           section C-C through the hinge 3:1, detail D the height scale 2:1.
  Sheet 3: section A-A inner pivot and B-B outer pivot (2:1, screw threads into the outer part, its tip is the axle),
           item 2 knob, item 4 tether clip + barrel-jack saddle, balancing and cable routing.
Run SLDP-GS-001_desk_rig.py first. The rocket outline needs the ST-008 part STLs in assembly position: looked for in
$SLDP_ST008_STL, ../../SLDP-ST-008_rocket-body/source or ../../st008/source.
"""
import os, importlib.util, numpy as np, trimesh
from matplotlib.collections import LineCollection
from matplotlib.patches import Circle, Polygon, Arc, Rectangle
from matplotlib.backends.backend_pdf import PdfPages
from shapely.geometry import Polygon as SPoly, LineString, box as sbox
import sldp_sheet as S
from sldp_sheet import L, poly, box, txt, arrow, dim_h, dim_v, leader, balloon, notes_block, caption, cg_symbol, THICK, THIN, CL, PH, CP, HD, FS, K
import hlr

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('rig', os.path.join(here, 'SLDP-GS-001_desk_rig.py'))
R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
DWG, TITLE, DATE, REV, NS = 'SLDP-GS-001', 'DESK RIG (2-AXIS GIMBAL)', '2026-12-02', 'D', 5
LD = lambda n: trimesh.load(os.path.join(here, n))
ITEMS = {k: LD(f'gs001_{k}.stl') for k in ('1_collar', '3_middle_ring', '4_outer_ring', '5_arm', '6_base')}
HW = [LD(f'gs001_hw_{g}.stl') for g in ('rocket', 'middle', 'outer')]
RIG = list(ITEMS.values())
COLLAR_A, COLLAR_B = LD('gs001_1_collar_half_a.stl'), LD('gs001_1_collar_half_b.stl')
_cands = [os.environ.get('SLDP_ST008_STL', ''), os.path.join(here, '..', '..', 'SLDP-ST-008_rocket-body', 'source'),
          os.path.join(here, '..', '..', 'st008', 'source'), '/home/claude/work/ga004/source']
_st = next(d for d in _cands if d and os.path.exists(os.path.join(d, 'A_lower_body.stl')))
ROCKET = []
for n in ('A_lower_body', 'B_avionics_bay', 'C2_interstage_coupler', 'D_upper_body', 'E_nose_cone', 'G_bay_door'):
    m = trimesh.load(os.path.join(_st, n + '.stl')); m.apply_translation((0, 0, -R.P_Z)); ROCKET.append(m)
gf = trimesh.load(os.path.join(_st, 'H_grid_fin_x4.stl')); gf.apply_translation((0, 0, -R.P_Z))
for k in range(4):
    g = gf.copy(); g.apply_transform(trimesh.transformations.rotation_matrix(np.radians(90 * k), [0, 0, 1])); ROCKET.append(g)
tube = trimesh.creation.cylinder(radius=17.5, segment=((0, 0, -R.P_Z - 20), (0, 0, -R.P_Z + 12)), sections=64); ROCKET.append(tube)
MASS_PRINT = sum(m.volume for k, m in ITEMS.items()) / 1000 * 1.24 * 0.5
pol = lambda deg, r, z=0.0: np.array([np.cos(np.radians(deg)) * r, np.sin(np.radians(deg)) * r, z])

def view(meshes, d, up, sc, ref3, ref2, lws=None, default=THICK * 0.8):
    lines, _, (r, u) = hlr.view_lines(meshes, d, up)
    r, u = np.asarray(r), np.asarray(u); ref3 = np.asarray(ref3, float)
    O = np.array([ref2[0] - sc * (ref3 @ r), ref2[1] - sc * (ref3 @ u)])
    for k, ls in lines.items():
        lw = (lws or {}).get(k, default)
        S.ax.add_collection(LineCollection([O + sc * l for l in ls], colors=K, linewidths=lw, zorder=3))
    return lambda p: O + sc * np.array([np.asarray(p, float) @ r, np.asarray(p, float) @ u])

def view_clip(meshes, d, up, sc, ref3, ref2, clip, lw=THICK * 0.7):
    lines, _, (r, u) = hlr.view_lines(meshes, d, up)
    r, u = np.asarray(r), np.asarray(u); ref3 = np.asarray(ref3, float)
    O = np.array([ref2[0] - sc * (ref3 @ r), ref2[1] - sc * (ref3 @ u)])
    segs = []
    for ls in lines.values():
        for l in ls:
            g = LineString(O + sc * l).intersection(clip)
            for gg in getattr(g, 'geoms', [g]):
                if not gg.is_empty and gg.geom_type == 'LineString': segs.append(np.array(gg.coords))
    S.ax.add_collection(LineCollection(segs, colors=K, linewidths=lw, zorder=3))
    return lambda p: O + sc * np.array([np.asarray(p, float) @ r, np.asarray(p, float) @ u])

def hatch(pg, angle, pitch, lw=THIN * 0.8):
    x0, y0, x1, y1 = pg.bounds; d = np.hypot(x1 - x0, y1 - y0) + 1; c = np.array([(x0 + x1) / 2, (y0 + y1) / 2])
    a = np.radians(angle); v = np.array([np.cos(a), np.sin(a)]); n = np.array([-v[1], v[0]]); segs = []
    for k in np.arange(-d / 2, d / 2, pitch):
        g = pg.intersection(LineString([c + n * k - v * d, c + n * k + v * d]))
        for gg in getattr(g, 'geoms', [g]):
            if not gg.is_empty and gg.geom_type == 'LineString': segs.append(np.array(gg.coords))
    S.ax.add_collection(LineCollection(segs, colors=K, linewidths=lw, zorder=3))

def section(mesh, normal, origin, to2d, angle, clip=None, pitch=1.2):
    sec = mesh.section(plane_origin=origin, plane_normal=normal)
    if sec is None: return
    region = None
    for loop in sec.discrete:
        pg = SPoly(to2d(loop)).buffer(0)
        region = pg if region is None else region.symmetric_difference(pg)
    if clip is not None: region = region.intersection(clip)
    for pg in getattr(region, 'geoms', [region]):
        if pg.is_empty or pg.geom_type != 'Polygon': continue
        for ring_ in [pg.exterior] + list(pg.interiors):
            c = np.array(ring_.coords); L(c[:, 0], c[:, 1], THICK * 0.8, z=4)
        hatch(pg, angle, pitch)


REVS = (('A', 'INITIAL RELEASE (REPLACES CONCEPT SKETCHES)', '2026-11-09'),
        ('B', 'ITEM 6 NUT TRAPS RAISED 5; ITEM 12 NOW M3 X 16', '2026-11-11'),
        ('C', 'ONE-PIECE SLIDING COLLAR; SCREW-IN PIVOTS', '2026-11-22'),
        ('D', 'BALL-BEARING PIVOTS (683ZZ); ITEM 3 BOTTOM -1.5', DATE))
PARTS = [(1, 1, 'COLLAR, 1 PIECE, PRINTED HINGE, 2X 683ZZ POCKET', 'PLA'),
         (2, 1, 'CLAMP KNOB, PRESSED ON THE ITEM 7 HEAD, SHEET 3', 'PLA'),
         (3, 1, f'MIDDLE RING Ø{2 * R.MR[0]:g}/Ø{2 * R.MR[1]:g}, 2X 683ZZ POCKET (REV D)', 'PLA'),
         (4, 1, 'OUTER RING + ARM STUB + TETHER CLIP + JACK SADDLE', 'PLA'),
         (5, 1, f'ARM {R.FL[0] - R.BASE_X[0]:.0f} X {R.ARM_W:g} X {R.ARM_Z[1] - R.ARM_Z[0]:g} (AS REV B)', 'PLA, 40% INFILL'),
         (6, 1, f'BASE {R.BASE_X[1] - R.BASE_X[0]:.0f} X {R.BASE_W:g} X {R.DESK_H + R.ARM_Z[0]:g} (AS REV B)', 'PLA, 40% INFILL'),
         (7, 5, 'SCREW M3 X 12 (4 PIVOT AXLES + CLAMP), SELF-TAPPING', 'STEEL'),
         (8, 4, 'SCREW M3 X 16 + NUT (ITEM 4 TO ITEM 5 FLANGE)', 'STEEL'),
         (9, 2, 'SCREW M3 X 40 + NUT (ITEM 5 TO ITEM 6)', 'STEEL'),
         (10, 'AR', 'SCREW M3 X 8/10 + WASHERS (SIDE WEIGHT)', 'STEEL'),
         (11, 1, 'DC JACK PIGTAIL 5.5X2.1 F + SILICONE PAIR 16-18 AWG', 'PURCHASED'),
         (12, 2, 'C-CLAMP, 50 MM+ OPENING (ITEM 6 TO THE DESK)', 'PURCHASED'),
         (13, 4, 'BALL BEARING 683ZZ 3 X 7 X 3, METAL SHIELDS (NOT 2RS)', 'PURCHASED'),
         (14, 4, 'SPACER RING Ø4.4/Ø3.3 X 0.85 (SHEET 4)', 'PLA'),
         ('0B', 1, 'BEARING POCKET COUPON, PRINT FIRST (SHEET 4)', 'PLA')]

def frame(n, scale):
    return S.frame(n, NS, DWG, TITLE, rev=REV, date=DATE, scale=scale, mass=f'~{MASS_PRINT:.0f} g', material='SEE LIST',
                   revisions=(n == 1), rev_rows=REVS)

# ======================================================================== SHEET 1
def sheet1():
    fig = S.new_sheet()
    sc, EX, EY = 1 / 3, 162.0, 128.0
    Pe = view(RIG + HW + ROCKET, (0, 1, 0), (0, 0, 1), sc, (0, 0, 0), (EX, EY),
              lws={k: THIN * 0.9 for k in range(len(RIG) + len(HW), len(RIG) + len(HW) + len(ROCKET))})
    X = lambda x: EX + sc * x; Z = lambda z: EY + sc * z
    ztail = -R.P_Z; ztop = 632.2 - R.P_Z; zex = ztail - 20
    L([X(0), X(0)], [Z(zex) - 4, Z(ztop) + 4], THIN, CL)
    L([X(-340), X(95)], [Z(0), Z(0)], THIN, CL)
    cg_symbol((X(0), Z(0)), 2.2)
    dx0 = -420.0; dpg = SPoly([(X(dx0), Z(-R.DESK_H - 25)), (X(-R.REACH), Z(-R.DESK_H - 25)), (X(-R.REACH), Z(-R.DESK_H)), (X(dx0), Z(-R.DESK_H))])
    for a_, b_ in (((-R.REACH, -R.DESK_H - 25), (-R.REACH, -R.DESK_H)), ((dx0, -R.DESK_H), (-R.REACH, -R.DESK_H)), ((dx0, -R.DESK_H - 25), (-R.REACH, -R.DESK_H - 25))):
        L([X(a_[0]), X(b_[0])], [Z(a_[1]), Z(b_[1])], THICK * 0.8)
    hatch(dpg, 45, 1.6)
    zz = np.linspace(-R.DESK_H - 28, -R.DESK_H + 3, 7); xx = X(dx0) + np.array([0, 1.2, -1.2, 1.2, -1.2, 1.2, 0])
    L(xx, Z(zz), THIN)
    txt(X(dx0) + 6, Z(-R.DESK_H - 12.5), 'DESK', ha='left', fs=FS - 3.5, bbox=dict(fc='white', ec='none', pad=0.6))
    for xc in (R.BASE_X[0] + 12, R.BASE_X[1] - 12):                                  # C-clamps (phantom)
        pts = [(xc - 7, -R.DESK_H + 8), (xc - 7, -R.DESK_H + 14), (xc + 7, -R.DESK_H + 14), (xc + 7, -R.DESK_H - 50),
               (xc - 7, -R.DESK_H - 50), (xc - 7, -R.DESK_H - 44), (xc + 1, -R.DESK_H - 44), (xc + 1, -R.DESK_H - 25)]
        L([X(p[0]) for p in pts], [Z(p[1]) for p in pts], THIN, PH)
    leader((X(R.BASE_X[0] + 19), Z(-R.DESK_H - 40)), (X(-400), Z(-R.DESK_H - 70)), '2X C-CLAMP (12)', ha='left', fs=FS - 3.5)
    for sgn in (-1, 1):
        for rr, base in ((ztop, 90), (-zex, -90)):
            a_ = np.radians(np.linspace(base, base + sgn * R.STOP, 40))
            L(X(rr * np.cos(a_)), Z(rr * np.sin(a_)), THIN, PH)
    txt(X(ztop * np.sin(np.radians(R.STOP))) + 2, Z(ztop * np.cos(np.radians(R.STOP))) - 3, '±30° STOPS', ha='left', fs=FS - 3.5)
    # soft power pair (phantom): jack saddle -> tether clip -> slack loop -> post tie at the inner pivot -> body
    c0 = np.array(R.pol(R.SADDLE_ANG, 79.0)); c1 = np.array(R.pol(R.CLIP_ANG, 79.0))
    t = np.linspace(0, 1, 30)
    cx = np.r_[c0[0], c1[0], c1[0] + (R.x_post1 + 2 - c1[0]) * t]; cz = np.r_[13, 13, 13 - 28 * np.sin(np.pi * t) + (R.TIE_Z - 13) * t]
    L(X(cx), Z(cz), THIN, PH)
    leader((X(c1[0]), Z(14)), (X(-410), Z(-150)), 'SOFT POWER PAIR (11): JACK SADDLE → TETHER CLIP →\nSLACK LOOP → POST TIE (INNER PIVOT) → TAPED TO\nTHE BODY → DOOR. SHEET 3.', ha='left', fs=FS - 3.5)
    for n, p3, off in ((1, (R.x_post1 - 1, -8, -30), (26, -14)), (2, (10, -50, -58), (14, -24)), (3, (R.MR[1] - 2, -20, 2), (26, 8)),
                       (4, (R.OR[1] - 2, -20, -2), (28, -4)), (5, (-170, -12, 20), (0, 14))):
        p = Pe(p3); balloon(p, p + np.array(off), n)
    p = Pe((-305, -35, -30)); balloon(p, p + np.array([-14.0, 26.0]), 6)
    yd = Z(zex) - 8
    L([X(-R.REACH)] * 2, [Z(-R.DESK_H - 25) - 1.5, yd - 2], THIN)
    dim_h(yd, X(-R.REACH), X(0), f'{R.REACH:g} (≥210)', fs=FS - 2.5)
    xv = X(-335)
    L([X(dx0) + 2, xv - 2], [Z(-R.DESK_H)] * 2, THIN)
    dim_v(xv, Z(-R.DESK_H), Z(0), f'{R.DESK_H:g}', fs=FS - 2.5)
    xr = X(90)
    L([X(R.RO) + 1.5, xr + 2], [Z(ztail)] * 2, THIN); L([X(95), xr + 2], [Z(0)] * 2, THIN)
    dim_v(xr, Z(ztail), Z(0), f'{R.P_Z:g} NOM.\n({R.P_USE[0]:.0f}-{R.P_USE[1]:.0f} ADJ.)', side='right', fs=FS - 3)
    leader((X(-8), Z(5)), (X(-60), Z(120)), 'PIVOT ON THE MEASURED CG\n(BOTH AXES CROSS HERE)', ha='right', fs=FS - 3.5)
    leader((X(4), Z(zex + 4)), (X(150), Z(zex - 12)), 'EXHAUST DOWN, CLEAR\nOF THE DESK', fs=FS - 3.5)
    caption(EX - 20, yd - 9, 'ELEVATION AT THE DESK EDGE, ROCKET ON THE RIG (FROM -Y), PIVOT AT 247  SCALE 1:3')
    tbx, tby, tbw, tbh = frame(1, 'AS SHOWN')
    S.parts_list(tbx, tby + tbh, PARTS[::-1], rh=4.4)
    notes_block(tbx + 1, 224, ['NOTES:',
        '1. ITEM 1 CLAMPS THE BODY (NO SCREWS INTO THE ROCKET) ANYWHERE FROM',
        f'   Z {R.BAND_MIN_Z0:.0f} TO {R.DOOR_Z0 - R.P_RANGE[1] + R.P_USE[1]:.0f}: PIVOT {R.P_USE[0]:.0f}-{R.P_USE[1]:.0f} FROM THE TAIL (ABOVE {R.P_USE[1]:.0f} THE',
        '   GRID FINS REACH ITEM 4 AT ±29°/±29°). LOOSEN ITEM 2 ONE TURN, SLIDE,',
        '   RETIGHTEN. HEIGHT SCALE: SHEET 3 DETAIL D.',
        '2. 2 AXES, ROLL LOCKED. INNER AXIS = TVC AXIS X (0°/180°), OUTER',
        '   AXIS = TVC AXIS Y (90°/270°). ALL 4 PIVOTS: M3 X 12 FROM OUTSIDE, TIP RUNS',
        '   IN A 683ZZ (13) PRESSED INTO THE MOVING PART (SHEETS 3-5).',
        '3. BALANCE BY SLIDING ITEM 1 TO THE CG, THEN 3-5 MM NOSE-HEAVY. SIDE',
        '   WEIGHTS (10) ON THE POSTS AT PIVOT HEIGHT / BAND BOSSES. SHEET 3.',
        '4. HARD STOPS ±30° ON EVERY PIVOT (PEG IN SLOT). CLEARANCE CHECKED',
        f'   ≥4.5 TO THE RIG THROUGH ±29° AT PIVOT {R.P_USE[0]:.0f}-{R.P_USE[1]:.0f} (SWEEP_CHECK.PY).',
        '5. CLAMP ITEM 6 WITH 2 C-CLAMPS BEFORE POWER-UP; KEEP THE FLOOR',
        '   UNDER THE EXHAUST CLEAR.',
        '6. PRINT FLAT, NO SUPPORTS, 3 WALLS, 15-20% INFILL; ITEMS 5, 6 AS REV B.',
        '7. REV D REPRINTS ITEMS 1 AND 3 ONLY (+ 14, 0B). ITEMS 2, 4, 5, 6 AS REV C.'], fs=FS - 3.5, pitch=4.5)
    return fig

# ======================================================================== SHEET 2: item 1 collar
def sheet2():
    fig = S.new_sheet()
    C = [COLLAR_A, COLLAR_B]; zB0, zB1, zT = R.Z_B0, R.Z_B1, R.POST_TOP
    # ---- top view 1:1 (looking down, +x right, +y up)
    TX, TY = 92.0, 196.0
    view(C, (0, 0, -1), (0, 1, 0), 1.0, (0, 0, 0), (TX, TY))
    L([TX - 62, TX + 62], [TY, TY], THIN, CL); L([TX, TX], [TY - 62, TY + 60], THIN, CL)
    dim_h(TY + 62, TX - R.x_post1, TX + R.x_post1, f'{2 * R.x_post1:.0f}', e0=TY + 8, e1=TY + 8, fs=FS - 2)
    leader((TX + R.r_in * np.cos(np.radians(-20)), TY + R.r_in * np.sin(np.radians(-20))), (TX + 58, TY - 24),
           f'BORE Ø{2 * R.r_in:.1f} (BODY Ø{2 * R.RO:.1f})', fs=FS - 3)
    leader((TX + R.r_band * np.cos(np.radians(20)), TY + R.r_band * np.sin(np.radians(20))), (TX + 58, TY + 26),
           f'BAND Ø{2 * R.r_band:.0f} X {R.BAND_H:g}', fs=FS - 3)
    leader((TX + 41 * np.cos(np.radians(55)), TY + 41 * np.sin(np.radians(55))), (TX + 52, TY + 50),
           '8X RELIEF GROOVE: STRAKES (55/145/\n235/325°), SCREW HEADS (0/90/180/270°)', fs=FS - 3.5)
    leader((TX - 2, TY + R.HINGE_R + 2), (TX - 34, TY + 62), 'HINGE, SECTION C-C', ha='right', fs=FS - 3)
    leader((TX + 6, TY - R.SCREW_R), (TX + 30, TY - 64), 'CLAMP: ITEM 7 + ITEM 2', fs=FS - 3)
    leader((TX + R.r_band * np.cos(np.radians(-45)) + 2, TY + R.r_band * np.sin(np.radians(-45)) - 2), (TX + 58, TY - 44),
           f'4X SIDE-WEIGHT BOSS, Ø{R.PILOT:g} PILOT', fs=FS - 3.5)
    caption(TX, TY - 68, 'TOP VIEW  1:1')
    # ---- front view 1:1 (from -Y), pivot at (FX, FY)
    FX, FY = TX, 103.0
    view(C + [HW[0]], (0, 1, 0), (0, 0, 1), 1.0, (0, 0, 0), (FX, FY))
    L([FX - 60, FX + 60], [FY, FY], THIN, CL); L([FX, FX], [FY + zB0 - 4, FY + zT + 4], THIN, CL)
    dim_v(FX - 60, FY + zB0, FY + zT, f'{zT - zB0:.0f}', e0=FX - 49, e1=FX - 49, fs=FS - 2)
    dim_v(FX - 70, FY + zB0, FY, f'{-zB0:.0f}', e0=FX - 60, e1=FX - 60, fs=FS - 2)
    dim_v(FX + 60, FY + zB0, FY + zB1, f'{R.BAND_H:g}', e0=FX + 44, e1=FX + 44, side='left', fs=FS - 2)
    dim_v(FX + 62, FY, FY + R.PEG_R, f'{R.PEG_R:g}', e0=FX + 52, e1=FX + 52, side='right', fs=FS - 2.5)
    leader((FX + R.x_post1, FY), (FX + 70, FY + 22), f'2X 683ZZ POCKET Ø{R.BRG_FIT:g} X {R.BRG_B:g},\nØ{R.HOLE:g} THRU (SHEET 4)', fs=FS - 3)
    leader((FX + R.x_post1 + R.PEG_L, FY + R.PEG_R), (FX + 70, FY + 36), f'2X STOP PEG Ø{R.PEG_D:g} X {R.PEG_L:g}', fs=FS - 3)
    leader((FX + 4, FY + (zB0 + zB1) / 2), (FX + 30, FY + zB0 - 12),
           f'CLAMP: Ø{R.HOLE:g} / Ø{R.PILOT:g} PILOT, GAP {R.SPLIT_GAP:g}', fs=FS - 3)
    caption(FX, FY + zB0 - 20, 'FRONT VIEW (FROM -Y)  1:1')
    # ---- right side view 1:1 (from +X)
    SX = 214.0
    Ps = view(C, (-1, 0, 0), (0, 0, 1), 1.0, (0, 0, 0), (SX, FY))
    L([SX - 60, SX + 60], [FY, FY], THIN, CL); L([SX, SX], [FY + zB0 - 4, FY + zT + 4], THIN, CL)
    p0, p1 = Ps((R.x_post1, -R.POST_W / 2, 0)), Ps((R.x_post1, R.POST_W / 2, 0))
    dim_h(FY + zT + 8, min(p0[0], p1[0]), max(p0[0], p1[0]), f'{R.POST_W:g}', e0=FY + zT, e1=FY + zT, fs=FS - 2.5)
    leader(Ps((R.x_post1, 0, R.TIE_Z)), (SX + 38, FY - 4), 'ZIP-TIE SLOT 2.2 X 4.5 (CABLE\nAT THE INNER PIVOT)', fs=FS - 3.5)
    leader(Ps((R.x_post1, R.POST_W / 2, -6)), (SX + 38, FY + 12), f'SIDE-WEIGHT PILOTS Ø{R.PILOT:g} X 6,\nBOTH SIDES, 6 BELOW THE PIN', fs=FS - 3.5)
    dz = Ps((R.x_post1, R.POST_W / 2 + 0.5, -20))
    leader(dz, (SX + 38, FY - 20), 'HEIGHT SCALE, SHEET 3 DETAIL D', fs=FS - 3.5)
    caption(SX, FY + zB0 - 20, 'RIGHT SIDE VIEW (FROM +X)  1:1')
    # ---- section C-C through the hinge axis (plane y = HINGE_R), 3:1
    HX, HY, hs = 205.0, 205.0, 3.0
    for m in C:
        sec = m.section(plane_origin=(0, R.HINGE_R, 0), plane_normal=(0, 1, 0))
        if sec is None: continue
        region = None
        for loop in sec.discrete:
            pg = SPoly([(HX + hs * q[0], HY + hs * (q[2] - (zB0 + zB1) / 2)) for q in loop]).buffer(0)
            region = pg if region is None else region.symmetric_difference(pg)
        region = region.intersection(sbox(HX - hs * 7, HY - hs * 10, HX + hs * 7, HY + hs * 10))
        for pg in getattr(region, 'geoms', [region]):
            if pg.is_empty or pg.geom_type != 'Polygon': continue
            for ring_ in [pg.exterior] + list(pg.interiors):
                c = np.array(ring_.coords); L(c[:, 0], c[:, 1], THICK * 0.8, z=4)
            hatch(pg, 45 if m is COLLAR_A else 135, 1.3)
    L([HX, HX], [HY - hs * 10.5, HY + hs * 10.5], THIN, CL)
    leader((HX + hs * 2.4, HY), (HX + 30, HY + 12), 'HALF A KNUCKLE', fs=FS - 3.5)
    leader((HX - hs * 0.8, HY - hs * 7), (HX + 30, HY - 38), f'HALF B: 2 KNUCKLES + PIN Ø{2 * R.PIN_R:g}', fs=FS - 3.5)
    leader((HX + hs * 2.0, HY - hs * 3.2), (HX + 30, HY - 20), f'45° FACES, GAP {R.KN_GAP:g};\nPIN CLEARANCE {R.KN_CLR:g}', fs=FS - 3.5)
    caption(HX, HY - hs * 10.5 - 4, 'SECTION C-C (HINGE)  3:1')
    # ---- isometric (ref)
    view(C + [HW[0]], (-1, -1, -0.8), (0, 0, 1), 0.75, (0, 0, -25), (355, 222))
    caption(355, 172, 'ISOMETRIC (REF)  1:1.33')
    tbx, tby, tbw, tbh = frame(2, '1:1')
    notes_block(tbx - 8, 162, ['ITEM 1 NOTES:',
        '1. ONE PRINT: BAND ON THE BED, POSTS UP, NO SUPPORTS. THE HINGE PRINTS',
        '   IN PLACE; FLEX IT A FEW TIMES TO BREAK IT FREE. FUSED? DRILL THE PIN',
        '   Ø3.0 AND USE AN M3 X 12 AS THE PIN (IT CUTS ITS OWN THREAD).',
        '2. CLAMP = ITEM 7 THROUGH THE Ø3.4 LUG INTO THE Ø2.5 PILOT, ITEM 2 ON',
        '   THE HEAD. FINGER-TIGHT HOLDS >10X THE ROCKET WEIGHT.',
        '3. FIT THE BAND BELOW Z 238 (DOOR FRAME), GROOVES OVER THE STRAKES AND',
        '   SCREW HEADS; THE POSTS AT 0°/180° (TVC AXIS X).'], fs=FS - 3.5, pitch=4.4)
    return fig

# ======================================================================== SHEET 3: pivots, knob, cable, balancing
def pivot_section(cx, cy, sc, axis, title):
    """Section through one pivot, 2:1. axis 'x': inner pivot at +x (plane y=0, from -Y); 'y': outer pivot at +y
    (plane x=0, from +X). Draws the cut parts hatched and the M3 x 12 (not sectioned)."""
    if axis == 'x':
        parts = [(COLLAR_A, 45), (ITEMS['3_middle_ring'], 135)]; normal = (0, 1, 0)
        to2 = lambda q: (cx + sc * (q[0] - 58.0), cy + sc * q[2]); x_head = R.x_mb + R.ENGAGE
        win = sbox(cx - sc * 18, cy - sc * 16, cx + sc * 14, cy + sc * 16)
    else:
        parts = [(ITEMS['3_middle_ring'], 45), (ITEMS['4_outer_ring'], 135)]; normal = (1, 0, 0)
        to2 = lambda q: (cx + sc * (q[1] - 76.0), cy + sc * q[2]); x_head = R.y_mb + R.GAP + R.ENGAGE
        win = sbox(cx - sc * 14, cy - sc * 16, cx + sc * 12, cy + sc * 16)
    for m, ang in parts:
        sec = m.section(plane_origin=(0, 0, 0), plane_normal=normal)
        region = None
        for loop in sec.discrete:
            pg = SPoly([to2(q) for q in loop]).buffer(0)
            region = pg if region is None else region.symmetric_difference(pg)
        region = region.intersection(win)
        for pg in getattr(region, 'geoms', [region]):
            if pg.is_empty or pg.geom_type != 'Polygon': continue
            for ring_ in [pg.exterior] + list(pg.interiors):
                c = np.array(ring_.coords); L(c[:, 0], c[:, 1], THICK * 0.8, z=4)
            hatch(pg, ang, 1.4)
    # screw: head (5.5 x 3) outboard of x_head, shank 12 inward (not sectioned, drawn on top in white)
    o = 58.0 if axis == 'x' else 76.0
    X = lambda v: cx + sc * (v - o)
    hx0, hx1 = X(x_head), X(x_head + 3.0); tip = X(x_head - R.SCREW_L)
    S.ax.add_patch(Rectangle((min(hx0, hx1), cy - sc * 2.75), abs(hx1 - hx0), sc * 5.5, fc='white', ec=K, lw=THICK * 0.8, zorder=5))
    S.ax.add_patch(Rectangle((tip, cy - sc * 1.5), hx0 - tip, sc * 3.0, fc='white', ec=K, lw=THICK * 0.8, zorder=5))
    for v in np.arange(x_head - R.SCREW_L + 0.5, x_head, 0.5):
        L([X(v), X(v + 0.25)], [cy - sc * 1.5, cy + sc * 1.5], THIN * 0.6, z=6)
    # Rev D: bearing (item 13) in the inner part, spacer (item 14) on the screw in the gap
    f = R.x_post1 if axis == 'x' else R.y_mb                                       # inner part face (bearing outer side)
    for sgn in (1, -1):
        for r0, r1 in ((R.BRG_D / 2 - 0.6, R.BRG_D / 2), (R.BRG_d / 2, R.BRG_d / 2 + 0.6)):     # races, solid
            S.ax.add_patch(Rectangle((X(f - R.BRG_B), cy + sgn * sc * r0 if sgn > 0 else cy - sc * r1), sc * R.BRG_B, sc * (r1 - r0), fc=K, ec=K, lw=THIN, zorder=6))
        S.ax.add_patch(Circle((X(f - R.BRG_B / 2), cy + sgn * sc * (R.BRG_D + R.BRG_d) / 4), sc * 0.6, fc='white', ec=K, lw=THIN, zorder=7))
        g0 = f + (R.GAP - R.SP_T) / 2
        S.ax.add_patch(Rectangle((X(g0), cy + sgn * sc * R.SP_ID / 2 if sgn > 0 else cy - sc * R.SP_OD / 2), sc * R.SP_T, sc * (R.SP_OD - R.SP_ID) / 2, fc=K, ec=K, lw=THIN, zorder=6))
    L([X(o - 20), X(o + 14)], [cy, cy], THIN, CL)
    caption(cx, cy - sc * 16 - 3, title)
    return X

def sheet3():
    fig = S.new_sheet()
    sc = 2.0
    # ---- A-A inner pivot
    AX, AY = 85.0, 205.0
    X = pivot_section(AX, AY, sc, 'x', 'SECTION A-A: INNER PIVOT (+X)  2:1')
    leader((X(R.x_post0 + 3), AY + sc * 10), (AX - 70, AY + 44), 'ITEM 1 POST (MOVES WITH THE\nROCKET): 683ZZ (13) PRESSED IN', ha='left', fs=FS - 3.5)
    leader((X(R.x_post1 + 0.5), AY - sc * 2.0), (AX + 20, AY - 34), 'ITEM 14 SPACER: ON THE INNER RACE ONLY', fs=FS - 3.5)
    leader((X(R.x_mb + 3), AY + sc * 6), (AX + 10, AY + 48), f'ITEM 3: Ø{R.PILOT:g} PILOT, {R.ENGAGE:g} THREAD\nENGAGEMENT, Ø{R.CBORE:g} COUNTERBORE', fs=FS - 3.5)
    leader((X(R.x_mb + R.ENGAGE + 1.5), AY + sc * 2.75), (AX + 42, AY + 30), 'ITEM 7 M3 X 12 FROM OUTSIDE\n(2.5 HEX KEY, ROCKET ON THE RIG)', fs=FS - 3.5)
    leader((X(R.x_post0 + 2.0), AY - sc * 1.0), (AX - 70, AY - 30), 'TIP = AXLE THROUGH THE BEARING BORE', ha='left', fs=FS - 3.5)
    dim_h(AY - sc * 13, X(R.x_post1), X(R.x_mb), f'{R.GAP:g} GAP', e0=AY - sc * 8, e1=AY - sc * 8, fs=FS - 3.5)
    # ---- B-B outer pivot
    BX, BY = 235.0, 205.0
    Xb = pivot_section(BX, BY, sc, 'y', 'SECTION B-B: OUTER PIVOT (+Y)  2:1')
    leader((Xb(R.y_mb - 3), BY + sc * 9), (BX - 64, BY + 44), 'ITEM 3 BOSS: 683ZZ (13) PRESSED IN', ha='left', fs=FS - 3.5)
    leader((Xb(R.y_mb + 0.5), BY - sc * 2.0), (BX + 14, BY - 34), 'ITEM 14 SPACER', fs=FS - 3.5)
    leader((Xb(R.y_mb + R.GAP + 3), BY + sc * 6), (BX + 6, BY + 48), f'ITEM 4: Ø{R.PILOT:g} PILOT + Ø{R.CBORE:g} C-BORE', fs=FS - 3.5)
    leader((Xb(R.y_mb - 4.0), BY - sc * 1.0), (BX - 64, BY - 30), 'ITEM 7 TIP = AXLE (BEARING BORE)', ha='left', fs=FS - 3.5)
    # ---- item 2 knob, 2:1
    KX, KY = 345.0, 222.0
    knob = trimesh.load(os.path.join(here, 'gs001_2_knob.stl'))
    view([knob], (0, 0, -1), (0, 1, 0), 2.0, (0, 0, 0), (KX - 20, KY))
    view([knob], (0, 1, 0), (0, 0, 1), 2.0, (0, 0, 2.75), (KX + 22, KY))
    txt(KX, KY - 22, 'ITEM 2 KNOB  2:1\nPRESS ONTO THE ITEM 7 HEAD (POCKET Ø5.75 X 3.2);\nØ3.2 HOLE LETS THE HEX KEY REACH THE SOCKET', fs=FS - 3.5)
    # ---- item 4 cable features (iso of the outer-ring corner)
    o4 = ITEMS['4_outer_ring']
    corner = o4.slice_plane((0, 40, 0), (0, 1, 0), cap=True).slice_plane((-5, 0, 0), (-1, 0, 0), cap=True)
    Po = view([corner], (-0.6, 0.9, -0.9), (0, 0, 1), 1.0, (-40, 70, 0), (120, 105))
    leader(Po(np.r_[R.pol(R.CLIP_ANG, 79.0), 13.0]), (60, 140), 'TETHER CLIP (C, Ø6.4 OPEN AT THE TOP)\nFOR THE SOFT POWER PAIR', ha='left', fs=FS - 3.5)
    leader(Po(np.r_[R.pol(R.SADDLE_ANG, 79.0), 12.0]), (40, 72), 'JACK SADDLE Ø11.5 + 2 ZIP-TIE SLOTS:\nITEM 11 PIGTAIL; THE SUPPLY CABLE\nPLUGS IN HERE (ITS WEIGHT ON THE RIG)', ha='left', fs=FS - 3.5)
    leader(Po((0, 83, 0)), (172, 152), 'OUTER PIVOT (+Y)', ha='right', fs=FS - 3.5)
    caption(120, 58, 'ITEM 4, CABLE FEATURES BY THE +Y PIVOT (ISOMETRIC)  1:1')
    # ---- detail D: the height scale on the +y face of the +x post, 2:1 (seen from +Y)
    DX, DY, ds = 345.0, 140.0, 2.0
    zt0, zt1 = -26.0, 1.5
    xc = (R.x_post0 + R.x_post1) / 2
    Pd = view_clip([COLLAR_A], (0, -1, 0), (0, 0, 1), ds, (xc, 0, 0), (DX, DY), sbox(DX - 16, DY + ds * zt0, DX + 16, DY + ds * zt1))
    xi = Pd((R.x_post0, 0, 0))[0]
    for k in range(0, 21, 10):
        txt(xi + 5 * np.sign(xi - DX), DY - ds * k, f'{R.SEAM_Z + k:.0f}', ha='left' if xi > DX else 'right', fs=FS - 4)
    L([DX - 18, DX + 18], [DY, DY], THIN, CL)
    caption(DX, DY + ds * zt0 - 4, 'DETAIL D: SCALE, +X POST  2:1')
    notes_block(DX + 22, DY + 4, ['READ THE PIVOT HEIGHT:', 'THE A|B SEAM OF THE BODY', 'LINES UP WITH THE TICK =', 'PIVOT FROM THE TAIL.',
                                 '1 MM TICKS, LONG EVERY 10.', f'SCALE {R.SEAM_Z:.0f}-{R.SEAM_Z - R.Z_B1:.0f}; ABOVE THAT,', 'MEASURE TO THE BAND.', f'USE {R.P_USE[0]:.0f}-{R.P_USE[1]:.0f} ONLY.'],
                fs=FS - 3.5, pitch=4.4)
    tbx, tby, tbw, tbh = frame(3, 'AS SHOWN')
    notes_block(190, 146, ['PIVOTS (ALL 4, BALL BEARINGS, NO NUTS):',
        '1. EACH ITEM 7 CUTS ITS THREAD IN THE OUTER PART; ITS TIP RUNS IN THE BORE OF A',
        '   683ZZ (13) PRESSED INTO THE INNER PART. TIGHTEN THE HEAD DOWN: IT ONLY CLAMPS',
        '   THE OUTER PART. ITEM 14 TOUCHES THE INNER RACE ONLY. SHEETS 4-5.',
        '2. ASSEMBLE: BEARINGS INTO ITEMS 1 AND 3 → ITEM 1 ON THE BODY (LOOSE) → ITEM 3',
        '   OVER IT, SPACERS, 2 SCREWS → ITEM 4, SPACERS, 2 SCREWS → ITEM 2 → 5, 6.',
        'BALANCING (EDF, ESC, WIRING IN; CABLE ROUTED AS BELOW):',
        '3. SLIDE ITEM 1 UNTIL THE ROCKET STAYS WHERE IT IS LEFT ON BOTH AXES (CG ON THE',
        '   PIVOT). NOTE THE SCALE READING.',
        '4. SIDE LEAN (EDF OFF-AXIS): M3 X 8/10 + WASHERS (10) IN THE POST PILOTS (LEAN',
        '   ALONG X) OR THE BAND BOSSES (LEAN ALONG Y), THEN RE-CHECK STEP 3.',
        '5. SLIDE 3-5 MM SO THE PIVOT IS BELOW THE CG: RELEASED AT 10° IT FALLS AWAY',
        '   SLOWLY (INVERTED PENDULUM). RECORD THE READING ON THE RUN SHEET.',
        'CABLE: SUPPLY → JACK SADDLE (ITEM 4) → SOFT PAIR (11) THROUGH THE TETHER CLIP →',
        'SLACK LOOP → ZIP-TIE IN THE +X POST (INNER PIVOT) → TAPED TO THE BODY → DOOR.',
        'CHECK: STABILITY TEST (IT-3) WITH AND WITHOUT THE CABLE GIVES THE SAME RESULT.'], fs=FS - 3.5, pitch=4.4)
    return fig

exec(open(os.path.join(here, 'revd_sheets.py')).read())

if __name__ == '__main__':
    figs = [sheet1(), sheet2(), sheet3(), sheet4(), sheet5()]
    base = os.path.join(here, 'SLDP-GS-001_desk_rig')
    with PdfPages(base + '.pdf') as pdf:
        for f in figs: pdf.savefig(f)
    for n, f in enumerate(figs, 1): f.savefig(f'{base}_sheet{n}.png', dpi=170)
    print('ok')
