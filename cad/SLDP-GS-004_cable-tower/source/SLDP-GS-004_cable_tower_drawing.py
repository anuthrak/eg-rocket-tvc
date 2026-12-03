"""
SLDP-GS-004  Cable tower + launch clamps -- 4 sheets (house standard, ANSI B, third angle).
  Sheet 1: general arrangement on the GS-001 rig (1:4 elevation, rocket and rig phantom), isometric, parts list.
  Sheet 2: item 1 saddle + lower mast (1:2): front / top / right, isometric.
  Sheet 3: item 2 upper mast (1:2) and item 3 hook arm (1:1).
  Sheet 4: launch clamps: plan 1:3 (closed / open, clearance), items 4A/4B carriage 1:2, item 5/6 arm 1:2, wiring notes.
All dimensions are read from SLDP-GS-004_cable_tower.py. Line work is hidden-line-removed from the CAD (GS-001 hlr.py).
"""
import os, sys, importlib.util, numpy as np, trimesh, cadquery as cq
from matplotlib.collections import LineCollection
from matplotlib.patches import Arc, Polygon
from matplotlib.backends.backend_pdf import PdfPages

here = os.path.dirname(os.path.abspath(__file__))
RIGSRC = os.path.join(here, '..', '..', 'SLDP-GS-001_desk-rig', 'source')
sys.path.insert(0, RIGSRC)
import sldp_sheet as S
from sldp_sheet import L, poly, box, txt, arrow, dim_h, dim_v, leader, balloon, notes_block, caption, cg_symbol, THICK, THIN, CL, PH, HD, FS, K
import hlr
spec = importlib.util.spec_from_file_location('T', os.path.join(here, 'SLDP-GS-004_cable_tower.py'))
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
G = T.GS1

DWG, DATE, REV, NS = 'SLDP-GS-004', '2026-11-30', 'B', 4
TITLE = 'CABLE TOWER + LAUNCH CLAMPS\nDESK RIG SLDP-GS-001'
REVS = (('A', 'INITIAL RELEASE', '2026-11-30'),
        ('B', 'HOOK IN THE MAST; CABLE INSIDE; SPLIT CARRIAGE', DATE))
P_DEMO = 222.0                                  # pivot height on the rocket used for the arrangement (real CG ~222)

def tm(wp, tol=0.08):
    v, f = wp.val().tessellate(tol, 0.2)
    return trimesh.Trimesh(np.array([(p.x, p.y, p.z) for p in v]), np.array(f))

PART = {'1': T.lower(), '2': T.upper(), '3': T.hook_arm(), '4': T.carriage(), '5': T.arm(1), '6': T.arm(-1)}
MESH = {k: tm(v) for k, v in PART.items()}
SERVO = [tm(T.servo(1)), tm(T.servo(-1))]
OPEN = [tm(T.arm(1, True)), tm(T.arm(-1, True))]
VOL = {k: v.val().Volume() / 1000 for k, v in PART.items()}
MASS = sum(VOL.values()) * 1.24 * 0.5

def rocket_mesh(P):
    RO, NL = 39.3, 1.3 * 78.6; rho = (RO ** 2 + NL ** 2) / (2 * RO)
    prof = [(RO, -20 - P), (RO, 530 - P)] + [(np.sqrt(max(rho ** 2 - x ** 2, 0)) + RO - rho, 530 - P + x) for x in np.linspace(0, NL - 2, 14)[1:]] + [(0.5, 632.2 - P)]
    w = cq.Workplane('XZ').polyline([(0, prof[0][1])] + prof + [(0, prof[-1][1])]).close().revolve(360, (0, 0, 0), (0, 1, 0))
    return tm(w, 0.3)

FRONT, TOPV, RIGHT = ((0, -1, 0), (0, 0, 1)), ((0, 0, -1), (0, -1, 0)), ((1, 0, 0), (0, 0, 1))
ISO = ((-0.55, -0.75, -0.42), (0, 0, 1))

def view(meshes, dirup, sc, ref3, ref2, styles=None, res=0.08):
    """Hidden-line view; styles: {mesh index: (lw, linestyle)}. Returns the 3D -> sheet projector."""
    d, up = dirup
    hlr.RES, hlr.STEP, hlr.EPS = res, max(0.12, res * 1.5), max(0.45, res * 4)
    lines, _, (r, u) = hlr.view_lines(meshes, d, up)
    r, u = np.asarray(r), np.asarray(u); ref3 = np.asarray(ref3, float)
    O = np.array([ref2[0] - sc * (ref3 @ r), ref2[1] - sc * (ref3 @ u)])
    for k, ls in lines.items():
        lw, sty = (styles or {}).get(k, (THICK * 0.8, '-'))
        if ls: S.ax.add_collection(LineCollection([O + sc * l for l in ls], colors=K, linewidths=lw, linestyles=[sty], zorder=3))
    return lambda p: O + sc * np.array([np.asarray(p, float) @ r, np.asarray(p, float) @ u])

def hidden_rect(Pj, p0, p1):
    """Dashed rectangle between two 3D corners that lie in a plane facing the view."""
    a, b = Pj(p0), Pj(p1); box(min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]), lw=THIN, ls=HD)

def center_cross(c, r):
    L([c[0] - r, c[0] + r], [c[1], c[1]], THIN * 0.8, CL); L([c[0], c[0]], [c[1] - r, c[1] + r], THIN * 0.8, CL)

def datum(p, q, letter, frame_at):
    """Datum feature symbol: filled triangle at p (on the feature), leader to the frame at frame_at."""
    p, q = np.asarray(p, float), np.asarray(q, float); v = (q - p) / np.linalg.norm(q - p); n = np.array([-v[1], v[0]])
    S.ax.add_patch(Polygon([p + n * 1.8, p - n * 1.8, p + v * 3.1], closed=True, fc=K, ec=K, lw=THIN, zorder=6))
    L([p[0] + v[0] * 3.1, frame_at[0]], [p[1] + v[1] * 3.1, frame_at[1]], THIN)
    fx, fy = frame_at; box(fx - 3.5, fy, fx + 3.5, fy + 7, lw=THIN); txt(fx, fy + 3.5, letter, fontweight='bold')

def fcf(x, y, sym, tol, refs=''):
    """Feature control frame (flatness 'flat' or perpendicularity 'perp')."""
    w1, w2 = 7.5, 4 + 2.2 * len(tol); w3 = 7 if refs else 0
    box(x, y, x + w1 + w2 + w3, y + 6.5, lw=THIN); L([x + w1] * 2, [y, y + 6.5], THIN)
    if w3: L([x + w1 + w2] * 2, [y, y + 6.5], THIN); txt(x + w1 + w2 + w3 / 2, y + 3.25, refs, fs=FS - 1)
    cx, cy = x + w1 / 2, y + 3.25
    if sym == 'flat': poly([(cx - 2.6, cy - 1.2), (cx + 1.4, cy - 1.2), (cx + 2.6, cy + 1.2), (cx - 1.4, cy + 1.2)], THIN)
    else: L([cx - 2.4, cx + 2.4], [cy - 2, cy - 2], THIN); L([cx, cx], [cy - 2, cy + 2.4], THIN)
    txt(x + w1 + w2 / 2, cy, tol, fs=FS - 1)

def frame(n, scale):
    return S.frame(n, NS, DWG, TITLE, rev=REV, date=DATE, scale=scale, mass=f'~{MASS:.0f} g', material='PLA',
                   revisions=(n == 1), rev_rows=REVS)

PARTS = [(1, 1, 'SADDLE + LOWER MAST (ON GS-001 BASE + ARM), SHEET 2', 'PLA, 15-20% INFILL'),
         (2, 1, 'UPPER MAST, SHEET 3', 'PLA, 15% INFILL'),
         (3, 1, 'HOOK ARM (12 V SUPPLY CABLE), SHEET 3', 'PLA, 40% INFILL'),
         (4, 1, 'CLAMP CARRIAGE 4A (SERVOS) + 4B, SHEET 4', 'PLA, 30% INFILL'),
         (5, 1, 'CLAMP ARM +Y, SHEET 4', 'PLA, 40% INFILL'),
         (6, 1, 'CLAMP ARM -Y (MIRROR OF ITEM 5), SHEET 4', 'PLA, 40% INFILL'),
         (7, 2, 'SERVO MG90S + SINGLE-ARM HORN', 'PURCHASED'),
         (8, 4, 'SCREW M3 X 12 SELF-TAPPING (2 JOINT, 2 HOOK FLANGE)', 'STEEL'),
         (9, 2, 'SCREW M3 X 16 + NUT (ITEM 4A TO 4B)', 'STEEL'),
         (10, 4, 'SCREW M2 X 8 SELF-TAPPING (SERVO TABS)', 'STEEL'),
         (11, 2, 'FOAM PAD 1.5 THK, SELF-ADHESIVE (CRADLES)', 'PURCHASED'),
         (12, 1, 'DC JACK 5.5X2.1 F, SCREW TERMINALS (IN SLEEVE)', 'PURCHASED'),
         (13, 'AR', 'DOUBLE-SIDED TAPE, ZIP TIES', 'PURCHASED'),
         (14, 4, 'SCREW M3 X 16 SELF-TAPPING (ITEM 1 TO GS-001 BASE)', 'STEEL')]

CX, CY = (T.MX[0] + T.MX[1]) / 2, (T.MY[0] + T.MY[1]) / 2

# ======================================================================== SHEET 1
def sheet1():
    fig = S.new_sheet()
    sc, EX, EY = 0.25, 92.0, 150.0
    rig = [tm(G.base()), tm(G.arm()), tm(G.outer_ring()), tm(G.middle_ring())]
    roc = rocket_mesh(P_DEMO)
    from importlib import util as _u
    sp = _u.spec_from_file_location('S5', os.path.join(here, '..', '..', 'SLDP-GS-005_arm-support', 'source', 'SLDP-GS-005_arm_support.py'))
    S5 = _u.module_from_spec(sp); sp.loader.exec_module(S5)
    blk = tm(S5.block().translate((-212, 0, G.ARM_Z[0] - S5.GAP)))
    tower = [MESH[k] for k in '123456']
    meshes = tower + SERVO + rig + [blk, roc]
    sty = {i: (THIN * 0.9, PH) for i in range(len(tower), len(meshes))}
    Pf = view(meshes, FRONT, sc, (0, 0, 0), (EX, EY), sty, res=0.35)
    # desk (phantom) and centre lines
    d0, d1 = Pf((-430, 0, G.ARM_Z[0] - 35)), Pf((-G.REACH, 0, G.ARM_Z[0] - 35))
    L([d0[0], d1[0], d1[0]], [d0[1], d0[1], d0[1] - 6], THIN, PH)
    txt(d0[0] - 1, d0[1] - 3, 'DESK', ha='right', va='top', fs=FS - 3.5, fontstyle='italic')
    a, b = Pf((0, 0, -20 - P_DEMO)), Pf((0, 0, 632.2 - P_DEMO)); L([a[0]] * 2, [a[1] - 4, b[1] + 4], THIN, CL)
    pv = Pf((0, 0, 0)); L([pv[0] - 14, Pf((-300, 0, 0))[0]], [pv[1]] * 2, THIN, CL); cg_symbol(pv, 2.0)
    m0, m1 = Pf((CX, CY, T.Z_SADDLE)), Pf((CX, CY, T.Z_TOP)); L([m0[0]] * 2, [m0[1] - 3, m1[1] + 9], THIN, CL)
    txt(Pf((0, 0, 560 - P_DEMO))[0] - 9, Pf((0, 0, 560 - P_DEMO))[1], 'ROCKET\n(PHANTOM)', ha='right', fs=FS - 3.5, fontstyle='italic')
    txt(Pf((-150, 0, -60))[0], Pf((-150, 0, -60))[1], 'GS-001 RIG + GS-005\nSUPPORT (PHANTOM)', fs=FS - 3.5, fontstyle='italic', va='top')
    # dimensions (reference)
    top = Pf((CX, CY, T.Z_TOP)); desk = Pf((CX, CY, T.DESK_Z))
    xr = top[0] + 22
    dim_v(xr, desk[1], top[1], f'({T.Z_TOP - T.DESK_Z:.0f})', e0=desk[0] + 6, e1=top[0] + 6, side='right')
    gz = T.z_hub() + 3
    g = Pf((0, 0, gz)); xg = pv[0] - 16
    dim_v(xg, pv[1], g[1], f'({gz:.0f})\nGRIP', e0=pv[0] - 10, e1=g[0] - 10)
    yh = Pf((0, 0, 632.2 - P_DEMO))[1] + 8
    dim_h(yh, pv[0], top[0], f'({-CX:.1f})', e0=Pf((0, 0, 632.2 - P_DEMO))[1] + 2, e1=top[1] + 10)
    dim_v(pv[0] - 30, Pf((0, 0, T.DESK_Z))[1], pv[1], f'({-T.DESK_Z:.0f})', e0=Pf((-200, 0, T.DESK_Z))[0], e1=pv[0] - 14)
    # balloons
    for n, p3, c in ((1, (CX, T.SAD_Y, 10), (60, -45)), (2, (CX, T.MY[1], T.Z_TOP - 30), (-34, 4)), (3, (T.MX[0] - 50, CY, T.Z_HOOK + 5), (16, 14)),
                     (4, (T.MX[1] + 10, CY, T.Z_CAR - 10), (-30, -22)), (5, (-120, 30, T.z_hub() + 3), (-24, 16)), (7, (-230, 32, T.Z_CAR - 5), (-14, -36))):
        p = Pf(p3); balloon(p, (p[0] + c[0] * 0.6, p[1] + c[1] * 0.6), n)
    # isometric of the tower alone
    Pi = view(tower + SERVO, ISO, 1 / 6, (CX, CY, 180), (372, 200), {6: (THIN, PH), 7: (THIN, PH)}, res=0.3)
    caption(300, 184, 'ISOMETRIC VIEW (REF)\nSCALE 1:6')
    for n, p3, c in ((6, (-150, -30, T.z_hub() + 3), (-14, -10)), (4, (T.PLATE_X1, -40, T.Z_CAR), (-12, -14))):
        p = Pi(p3); balloon(p, (p[0] + c[0], p[1] + c[1]), n)
    tbx, tby, _, _ = frame(1, '1:4')
    S.parts_list(tbx, tby + 52 + 4, PARTS[::-1], cols=((0, 12, 'ITEM'), (12, 10, 'QTY'), (22, 92, 'DESCRIPTION'), (114, 36, 'MATERIAL')))
    notes_block(22, 78, ['NOTES:',
        '1. ARRANGEMENT AT PIVOT 222 FROM THE ROCKET TAIL (REAL CG); HOOK ARM IN THE ITEM 2 BAND AT THE NOSE BAND (515 FROM',
        '   THE TAIL). ITEM 4 CLAMPS ON BELOW IT; 2X ITEM 9 TAKE OFF THE WHOLE CLAMP MODULE (4A, 4B, 5, 6, 7).',
        '2. ITEM 1 SADDLES THE GS-001 BASE AND ARM ON THE RIG CENTRELINE (TAPE PADS + 4X ITEM 14,',
        '   LOCATED BY THE 2 ARM SCREWS); TOWER WEIGHT COUNTERS THE ROCKET. GS-005 REPLACES THE POUCH.',
        '3. 12 V SUPPLY: HOOK (ITEM 3) > BAND SLOT + Ø16 BORE > DOWN INSIDE > BACK BAY > ITEM 12 IN THE SLEEVE; 22 AWG',
        '   SILICONE PAIR TO THE ROCKET (SLACK LOOP AT PIVOT HEIGHT VIA THE GS-001 TETHER CLIP), <= 70 % THROTTLE.',
        '4. CLEARANCE (SWEEP, BOTH AXES +/-30 DEG, PIVOT 200-270): MAST >= 29, HOOK >= 31, CLAMPS OPEN >= 16;',
        '   AT PIVOT 222: MAST 40, HOOK 40, CLAMPS OPEN 19. HOOK ARM NEVER POINTS AT THE ROCKET (+X).',
        '5. DIMENSIONS ON THIS SHEET ARE REFERENCE; PARTS ON SHEETS 2-4.'], pitch=5.6)
    return fig

# ======================================================================== SHEET 2 (item 1)
def sheet2():
    fig = S.new_sheet()
    sc = 0.5; XF, YF = 178.0, 52.0
    m = [MESH['1']]
    ref = (T.BASE_MID, 0, T.DESK_Z)
    Pf = view(m, FRONT, sc, ref, (XF, YF))
    Pt = view(m, TOPV, sc, ref, (XF, 226.0))
    Pl = view(m, ((-1, 0, 0), (0, 0, 1)), sc, ref, (78.0, YF))            # left view (from +x, rocket side)
    zt = lambda z: Pf((T.BASE_MID, 0, z))[1]
    # hidden: base + arm envelope and the 2 screw pockets (front view)
    bx0, bx1 = T.BASE_X[0] - T.END_CLR, T.BASE_X[1] + T.END_CLR
    hidden_rect(Pf, (bx0, 0, T.DESK_Z), (bx1, 0, T.BASE_TOP + T.CLR))
    hidden_rect(Pf, (T.BASE_X[0] - T.CLR, 0, T.BASE_TOP), (T.FOOT_X[1], 0, T.ARM_TOP + T.CLR))
    for xs in T.ARM_SCREW_X: hidden_rect(Pf, (xs - 5.5, 0, T.ARM_TOP), (xs + 5.5, 0, T.ARM_TOP + T.PIN_UP + 3))
    a, b = Pf((CX, 0, T.DESK_Z)), Pf((CX, 0, T.Z_JOINT + T.SPIGOT_H)); L([a[0]] * 2, [a[1] - 3, b[1] + 4], THIN, CL)
    f0, f1 = Pf((T.FOOT_X[1], 0, 0))[0], Pf((T.FOOT_X[0], 0, 0))[0]          # screen left / right ends of the saddle
    # ---- front view: heights on the left
    dim_v(f0 - 33, zt(T.DESK_Z), zt(T.Z_JOINT + T.SPIGOT_H), f'{T.Z_JOINT + T.SPIGOT_H - T.DESK_Z:.0f}', e0=f0, e1=Pf((T.MX[1], 0, 0))[0] - 4)
    dim_v(f0 - 22, zt(T.DESK_Z), zt(T.Z_SADDLE), f'{T.Z_SADDLE - T.DESK_Z:.0f}', e0=f0, e1=Pf((CX + 23, 0, 0))[0] - 2)
    dim_v(f0 - 11, zt(T.DESK_Z), zt(T.ARM_TOP + 5), f'{T.ARM_TOP + 5 - T.DESK_Z:.0f}', e0=f0, e1=f0)
    # heights on the right (from the saddle top)
    xr = f1 + 8
    dim_v(xr, zt(T.Z_SADDLE), zt(T.ADP_Z0), f'{T.ADP_Z0 - T.Z_SADDLE:.0f}', e0=Pf((CX - 23, 0, 0))[0], e1=Pf((T.MX[0] - 18, 0, 0))[0], side='right')
    dim_v(xr + 36, zt(T.Z_SADDLE), zt(T.Z_JOINT), f'{T.Z_JOINT - T.Z_SADDLE:.0f}', e0=Pf((CX - 23, 0, 0))[0], e1=Pf((T.MX[0], 0, 0))[0], side='right')
    s0, s1 = Pf((CX + T.SPIGOT / 2, 0, 0)), Pf((CX - T.SPIGOT / 2, 0, 0))
    dim_h(zt(T.Z_JOINT + T.SPIGOT_H) + 8, s0[0], s1[0], f'{T.SPIGOT:g} SQ', e0=zt(T.Z_JOINT + T.SPIGOT_H), e1=zt(T.Z_JOINT + T.SPIGOT_H))
    dim_v(s0[0] - 12, zt(T.Z_JOINT), zt(T.Z_JOINT + T.SPIGOT_H), f'{T.SPIGOT_H:g}', e0=s0[0], e1=s0[0])
    pp = Pf((CX, 0, T.Z_JOINT + T.SPIGOT_H / 2)); center_cross(pp, 3)
    leader(pp + np.array([0.8, 0.8]), (xr + 40, pp[1] + 6), f'2X Ø{T.PILOT:g} ↧ 8\n(OPPOSITE FACES)', fs=FS - 2.5)
    sl = Pf((T.MX[0] - 10, 0, T.ADP_Z0 + T.ADP[2]))
    leader(sl, (xr + 40, sl[1] + 8), f'SLEEVE {T.ADP[0]:g} X {T.ADP[1]:g} THRU,\n{T.ADP[2]:g} HIGH (ITEM 12)', fs=FS - 2.5)
    hidden_rect(Pf, (CX + T.SPIGOT_BORE / 2, 0, T.Z_JOINT - T.SLAB), (CX - T.SPIGOT_BORE / 2, 0, T.Z_JOINT + T.SPIGOT_H))
    cb = Pf((CX - T.SPIGOT_BORE / 2, 0, T.Z_JOINT + T.SPIGOT_H - 3))
    leader(cb, (xr + 40, cb[1] + 16), f'{T.SPIGOT_BORE:g} SQ THRU SPIGOT + SLAB\n(SUPPLY CABLE INSIDE; EXITS\nTHE BACK BAY ABOVE THE SLEEVE)', fs=FS - 2.5)
    # side screws (visible on the +y face) and the pockets
    for xs in T.SIDE_SCREW_X: center_cross(Pf((xs, 0, T.SIDE_SCREW_Z)), 4)
    c1 = Pf((T.SIDE_SCREW_X[0], 0, T.SIDE_SCREW_Z))
    c2 = Pf((T.SIDE_SCREW_X[0], 0, T.SIDE_SCREW_Z))
    leader(c2 + np.array([-1.6, -1.6]), (f0 - 4, YF - 20), f'4X Ø{T.HOLE:g} THRU, CBORE Ø{T.CBORE_D:g} ↧ {T.CBORE_DEPTH:g}\n(2 EACH SIDE, ITEM 14)', ha='right', fs=FS - 2.5)
    ca, cb = Pf((T.SIDE_SCREW_X[1], 0, 0))[0], Pf((T.SIDE_SCREW_X[0], 0, 0))[0]
    dim_h(YF - 9, ca, cb, f'{T.SIDE_SCREW_X[1] - T.SIDE_SCREW_X[0]:g}', e0=zt(T.SIDE_SCREW_Z) - 3, e1=zt(T.SIDE_SCREW_Z) - 3)
    dim_v(cb + 9, YF, zt(T.SIDE_SCREW_Z), f'{T.SIDE_SCREW_Z - T.DESK_Z:.1f}', e0=cb + 3, e1=cb + 3, side='right')
    pk = Pf((T.ARM_SCREW_X[0] + 5.5, 0, T.ARM_TOP + T.PIN_UP + 3))
    leader(pk, (xr + 40, zt(T.Z_SADDLE) - 12), f'2X POCKET 11 X 7 ↧ {T.PIN_UP + 3:g}\nOVER THE 2 GS-001\nARM SCREWS ({T.ARM_SCREW_X[1] - T.ARM_SCREW_X[0]:g} APART)', fs=FS - 2.5)
    # ---- top view
    t0, t1 = Pt((T.FOOT_X[1], -T.SAD_Y, 0)), Pt((T.FOOT_X[0], T.SAD_Y, 0))      # screen top-left, bottom-right
    dim_h(t0[1] + 8, t0[0], t1[0], f'{T.FOOT_X[1] - T.FOOT_X[0]:.0f}', e0=t0[1], e1=t0[1])
    dim_v(t1[0] + 9, t1[1], t0[1], f'{2 * T.SAD_Y:.1f}', e0=t1[0], e1=t1[0], side='right')
    c0, c1_ = Pt((T.FOOT_X[1], -T.MW / 2 - 3, 0)), Pt((T.FOOT_X[1], T.MW / 2 + 3, 0))
    dim_v(t0[0] - 9, c1_[1], c0[1], f'{T.MW + 6:g}', e0=t0[0], e1=t0[0])
    mm0, mm1 = Pt((T.MX[1], 0, 0)), Pt((T.MX[0], 0, 0))
    dim_h(t1[1] - 8, mm0[0], mm1[0], f'{T.MW:g} SQ (CENTRED)', e0=Pt((0, T.MW / 2, 0))[1], e1=Pt((0, T.MW / 2, 0))[1])
    center_cross(Pt((CX, 0, 0)), 26)
    leader(Pt((T.FOOT_X[1] - 1.2, -T.SAD_Y + 1.2, 0)), (t0[0] - 14, t0[1] + 4), '4X R4', ha='right', fs=FS - 2.5)
    # ---- left view (profile that hugs the base + arm)
    yl = lambda y: Pl((0, y, 0))[0]; zl = lambda z: Pl((0, 0, z))[1]
    dim_h(YF - 9, yl(-T.ARM_HALF - T.CLR), yl(T.ARM_HALF + T.CLR), f'{2 * (T.ARM_HALF + T.CLR):.1f}', e0=YF, e1=YF)
    dim_h(YF - 19, yl(-T.SPINE_Y - T.CLR), yl(T.SPINE_Y + T.CLR), f'{2 * (T.SPINE_Y + T.CLR):.1f}', e0=YF, e1=YF)
    dim_h(YF - 29, yl(-T.BASE_W / 2 - T.CLR), yl(T.BASE_W / 2 + T.CLR), f'{T.BASE_W + 2 * T.CLR:.1f}', e0=YF, e1=YF)
    yo = yl(-T.SAD_Y)
    dim_v(yo - 10, YF, zl(T.LEDGE_Z + T.CLR), f'{T.LEDGE_Z + T.CLR - T.DESK_Z:.1f}', e0=yl(-T.BASE_W / 2), e1=yl(-T.BASE_W / 2))
    dim_v(yo - 22, YF, zl(T.BASE_TOP + T.CLR), f'{T.BASE_TOP + T.CLR - T.DESK_Z:.1f}', e0=yl(-T.SPINE_Y), e1=yl(-T.SPINE_Y))
    dim_v(yo - 34, YF, zl(T.ARM_TOP + T.CLR), f'{T.ARM_TOP + T.CLR - T.DESK_Z:.1f}', e0=yl(-T.ARM_HALF), e1=yl(-T.ARM_HALF))
    datum(Pl((0, T.SPINE_Y - 4, T.BASE_TOP + T.CLR)), Pl((0, T.SPINE_Y + 12, T.ARM_TOP + 30)), 'A', (yl(T.SPINE_Y + 12), zl(T.ARM_TOP + 30)))
    caption(yl(0), zl(T.Z_JOINT + T.SPIGOT_H) + 14, 'VIEW FROM THE ROCKET (+X)')
    # isometric
    view(m, ISO, 0.3, (CX, 0, 80), (360, 200), res=0.15)
    caption(360, 152, 'ISOMETRIC VIEW (REF)\nSCALE 1:3')
    frame(2, '1:2')
    notes_block(300, 140, ['NOTES:',
        '1. PLA, FDM. 4 WALLS, 15-20 % INFILL.',
        '2. PRINT UPRIGHT, SADDLE ON THE BED; NO SUPPORTS',
        '   (ARM CHANNEL AND POCKETS BRIDGE <= 25).',
        '3. FIT FIRST: PRINT THE FIT-TEST FILE (BOTTOM 45 MM)',
        f'   AND CHECK IT ON THE BASE. {T.CLR:g} CLEAR ALL ROUND.',
        '4. POCKETS DROP OVER THE 2 ARM SCREWS (LOCATE).',
        '   TAPE ON THE SHOULDER (A) AND LEDGE PADS; FOR A',
        '   SCREWED FIT, DRILL Ø2.5 X 10 INTO THE BASE SPINE',
        '   THROUGH THE 4 COUNTERBORES, THEN 4X ITEM 14.',
        '5. GS-001 C-CLAMPS ARE NOT USED WITH THIS SADDLE.',
        '6. ITEM 2 JOINS ON THE SPIGOT WITH 2X ITEM 8.'], pitch=5.4)
    return fig

# ======================================================================== SHEET 3 (items 2, 3)
def sheet3():
    fig = S.new_sheet()
    sc = 0.5; XF, YF = 95.0, 40.0
    m = [MESH['2']]
    ref = (CX, CY, T.Z_JOINT)
    Pf = view(m, FRONT, sc, ref, (XF, YF))
    sec = tm(T.upper().intersect(T.box(T.MX[0] - 1, T.MX[1] + 1, T.MY[0] - 1, T.MY[1] + 1, T.Z_JOINT - 1, T.BAND[1] - 0.5)))
    Pt = view([sec], TOPV, 1.0, ref, (168.0, 190.0), res=0.06)            # section through the hook band, 1:1
    Pr = view(m, RIGHT, sc, ref, (165.0, YF))
    zt = lambda z: Pf((CX, 0, z))[1]
    pk = T.SPIGOT + 2 * T.SOCKET_CLR
    hidden_rect(Pf, (CX + pk / 2, 0, T.Z_JOINT), (CX - pk / 2, 0, T.Z_JOINT + T.SPIGOT_H + 0.5))
    a, b = Pf((CX, 0, T.Z_JOINT)), Pf((CX, 0, T.Z_TOP)); L([a[0]] * 2, [a[1] - 3, b[1] + 4], THIN, CL)
    xl, xr = Pf((T.MX[1], 0, 0))[0], Pf((T.MX[0], 0, 0))[0]
    dim_v(xl - 22, zt(T.Z_JOINT), zt(T.Z_TOP), f'{T.Z_TOP - T.Z_JOINT:.0f}', e0=xl, e1=xl)
    dim_v(xl - 10, zt(T.Z_JOINT), zt(T.Z_JOINT + T.SPIGOT_H + 4), f'{T.SPIGOT_H + 4:g}', e0=xl, e1=xl)
    dim_v(xl - 10, zt(T.Z_TOP - T.TOP_SLAB), zt(T.Z_TOP), f'{T.TOP_SLAB:g}', e0=xl, e1=xl)
    hc = Pf((CX, T.MY[1], T.Z_JOINT + T.SPIGOT_H / 2)); center_cross(hc, 3.5)
    leader(hc + np.array([0.9, 0.9]), (hc[0] + 30, hc[1] - 6), f'Ø{T.HOLE:g} THRU, {T.SPIGOT_H / 2:g} UP\n(2X ITEM 8)', fs=FS - 2)
    leader(Pf((CX + pk / 2, 0, T.Z_JOINT + 4)), (xl - 38, zt(T.Z_JOINT) + 26), f'SOCKET {pk:g} SQ\n↧ {T.SPIGOT_H + 0.5:g}', ha='right', fs=FS - 2)
    # hook band on the front view: height from the joint, band height, the +y face socket and flange-screw pilots
    dim_v(xl - 34, zt(T.Z_JOINT), zt(T.BAND[0]), f'{T.BAND[0] - T.Z_JOINT:.0f}', e0=xl, e1=xl)
    dim_v(xl - 10, zt(T.BAND[0]), zt(T.BAND[1]), f'{T.BAND[1] - T.BAND[0]:.0f}', e0=xl, e1=xl)
    pp = Pf((CX - T.FLANGE_SCREW_Y, T.MY[1], T.FLANGE_SCREW_Z))
    leader(pp + np.array([0.6, -0.6]), (xr + 10, zt(T.BAND[0]) - 12), 'HOOK BAND\n(NOTE 6)', fs=FS - 2.5)
    # section through the hook band, 1:1
    tc = Pt((CX, CY, 0)); center_cross(tc, 26)
    p0, p1 = Pt((T.MX[1], T.MY[0], 0)), Pt((T.MX[0], T.MY[1], 0))
    dim_h(p0[1] + 9, p0[0], p1[0], f'{T.MW:g} SQ', e0=p0[1], e1=p0[1])
    bo = Pt((CX + T.CABLE_D / 2 * 0.71, CY - T.CABLE_D / 2 * 0.71, 0))
    leader(bo, (p0[0] - 10, p1[1] - 10), f'Ø{T.CABLE_D:g} THRU\n(CABLE)', ha='right', fs=FS - 2)
    sl = Pt((T.MX[0] + 4, CY + T.SLOT_W / 2, 0))
    leader(sl, (p1[0] + 10, p1[1] - 10), f'3X SLOT {T.SLOT_W:g}, OPEN ON TOP\n(CABLE TO THE BORE)', fs=FS - 2)
    caption((p0[0] + p1[0]) / 2, p0[1] + 24, 'SECTION AT THE HOOK BAND\nTOP, SCALE 1:1')
    # ---- item 3 hook arm, 1:1, installed orientation (in the -x socket)
    sc3, XH, YH = 1.0, 222.0, 118.0
    m3 = [MESH['3']]
    ref3 = (T.MX[0] + T.TONGUE_D, CY, T.Z_HOOK)
    Qf = view(m3, FRONT, sc3, ref3, (XH, YH), res=0.05)
    Qt = view(m3, TOPV, sc3, ref3, (XH, YH + 72), res=0.05)
    xe = T.MX[0] - T.HOOK_LEN
    q1 = Qf((xe - 2, 0, T.Z_HOOK + 22))
    xt, xf0 = Qf((T.MX[0] + T.TONGUE_D, 0, 0))[0], Qf((T.MX[0], 0, 0))[0]
    dim_h(YH - 12, xf0, Qf((xe, 0, 0))[0], f'{T.HOOK_LEN:g}', e0=YH, e1=YH)
    dim_h(YH - 21, xt, xf0, f'{T.TONGUE_D:g}', e0=YH, e1=YH)
    dim_v(q1[0] + 10, YH, q1[1], '22', e0=q1[0], e1=q1[0], side='right')
    dim_v(Qf((T.MX[0] - 30, 0, 0))[0], YH, Qf((0, 0, T.Z_HOOK + 9))[1], '9', e0=None, e1=None)
    dim_v(xt - 8, YH, Qf((0, 0, T.BAND[1]))[1], f'{T.BAND[1] - T.Z_HOOK:g}', e0=xf0 + 1, e1=xf0 + 1)
    fl = Qf((T.MX[0] - T.FLANGE_T / 2, 0, T.BAND[1] - 1))
    fl = Qf((T.MX[0] - T.FLANGE_T / 2, 0, T.Z_HOOK + 1))
    leader(fl, (fl[0] - 6, YH - 36), f'FLANGE {T.FLANGE_T:g} THK,\n2X Ø{T.HOLE:g} THRU ON {2 * T.FLANGE_SCREW_Y:g}\n(ITEM 8); SLOT {T.SLOT_W:g}', ha='right', fs=FS - 2)
    tsl = Qf((xe + 6, 0, T.Z_HOOK + 17.5))
    leader(tsl, (tsl[0] - 6, tsl[1] + 18), 'TIE SLOT 6 X 3.5', ha='right', fs=FS - 2)
    u0, u1 = Qt((xe + 14, CY - 4.5, 0)), Qt((xe + 14, CY + 4.5, 0))
    dim_v(Qt((xe - 2, 0, 0))[0] + 10, u0[1], u1[1], '9 U', e0=u0[0], e1=u1[0], side='right')
    t0, t1 = Qt((T.MX[0] + T.TONGUE_D, -T.TONGUE_W / 2, 0)), Qt((T.MX[0] + T.TONGUE_D, T.TONGUE_W / 2, 0))
    dim_v(t0[0] - 8, t0[1], t1[1], f'{T.TONGUE_W:g}', e0=t0[0], e1=t1[0])
    f0, f1 = Qt((T.MX[0] - T.FLANGE_T, -T.FLANGE_W / 2, 0)), Qt((T.MX[0] - T.FLANGE_T, T.FLANGE_W / 2, 0))
    dim_v(t0[0] - 18, f0[1], f1[1], f'{T.FLANGE_W:g}', e0=f0[0], e1=f1[0])
    s0, s1 = Qt((xe, CY - 12, 0)), Qt((xe, CY + 12, 0))
    a0, a1 = Qt((xe + 30, CY - 7, 0)), Qt((xe + 30, CY + 7, 0))
    dim_v(a0[0] - 0.01, a0[1], a1[1], '14', e0=None, e1=None)
    dim_v(Qt((xe - 2, 0, 0))[0] + 24, s0[1], s1[1], '24', e0=s0[0] + 2, e1=s1[0] + 2, side='right')
    caption((xt + Qf((xe - 2, 0, 0))[0]) / 2, YH - 24, 'ITEM 3 HOOK ARM, SCALE 1:1\n(INSTALLED IN THE BACK SOCKET)')
    caption(XF, YF - 16, 'ITEM 2 UPPER MAST, SCALE 1:2')
    frame(3, 'AS SHOWN')
    notes_block(22, 260, ['NOTES:',
        '1. PLA, FDM, 4 WALLS. ITEM 2 15 % INFILL, ITEM 3 40 %.',
        '2. ITEM 2: PRINT TOP SLAB DOWN, SOCKET UP, NO SUPPORTS.',
        '   ITEM 3: FLAT, ARM UNDERSIDE ON THE BED.',
        '3. ITEM 3 TONGUE IN ANY BAND SOCKET (BACK OR SIDES),',
        '   2X ITEM 8 THROUGH THE FLANGE. NO SOCKET ON +X.',
        '4. CABLE: U (TIE) > ALONG THE ARM > SLOT > PLUG FIRST',
        '   DOWN THE Ø16 BORE > OUT THE BAY ABOVE THE SLEEVE.',
        '5. ITEM 4 (2 HALVES) CLAMPS ON BELOW THE BAND.',
        f'6. HOOK BAND: 3X SOCKET {T.TONGUE_W + 2 * T.TONGUE_CLR:g} X {T.HOOK_H + 2 * T.TONGUE_CLR:g} ↧ {T.TONGUE_D + T.TONGUE_CLR:g} (BACK + SIDES),',
        f'   6X Ø{T.PILOT:g} ↧ {T.FLANGE_PILOT:g} FOR THE FLANGE SCREWS (ITEM 8).'], pitch=5.6)
    return fig

# ======================================================================== SHEET 4 (clamps)
def sheet4():
    fig = S.new_sheet()
    # ---- clamp plan 1:3, closed (solid) + open (phantom) + body and mast (phantom)
    sc, XP, YP = 1 / 3, 50.0, 150.0
    zc = T.z_hub() + 3
    body = trimesh.creation.cylinder(radius=39.3, segment=((0, 0, zc - 30), (0, 0, zc + 30)), sections=96)
    mast = trimesh.creation.box(extents=(T.MW, T.MW, 120)); mast.apply_translation((CX, CY, T.Z_CAR - 20))
    meshes = [MESH['4'], MESH['5'], MESH['6']] + SERVO + OPEN + [body, mast]
    sty = {k: (THIN, PH) for k in range(3, 9)}
    Pp = view(meshes, TOPV, sc, (0, 0, zc), (XP, YP), sty, res=0.25)
    o = Pp((0, 0, 0)); center_cross(o, 18)
    hp = Pp((T.PX, T.Y_ARM, 0)); hn = Pp((T.PX, -T.Y_ARM, 0)); center_cross(hp, 5); center_cross(hn, 5)
    dim_h(Pp((0, 62, 0))[1], o[0], hp[0], f'({-T.PX:g})', e0=o[1] - 16, e1=hp[1] - 6)
    dim_v(Pp((T.MX[0] - 6, 0, 0))[0] + 8, hn[1], hp[1], f'({2 * T.Y_ARM:g})', e0=hn[0] + 6, e1=hp[0] + 6, side='right')
    leader(Pp((T.R_IN * np.cos(np.radians(140)), T.R_IN * np.sin(np.radians(140)), 0)), (o[0] + 10, o[1] - 34),
           f'R{T.R_IN:.1f}\n(BODY R39.3 + 1.5 PAD)', fs=FS - 2.5)
    op = Pp(np.array([T.PX, T.Y_ARM, 0]) + 150 * np.array([np.cos(np.radians(-3 + T.OPEN_DEG)), np.sin(np.radians(-3 + T.OPEN_DEG)), 0]))
    txt(op[0] - 6, op[1], f'OPEN: TURNED {T.OPEN_DEG:.0f}°\n(PHANTOM)', ha='right', fs=FS - 2.5)
    txt(o[0], Pp((0, -62, 0))[1], 'BODY AT GRIP\n(PHANTOM)', fs=FS - 3.5, fontstyle='italic')
    caption(XP + 38, 34, 'LAUNCH CLAMPS, PLAN AT THE GRIP\nCLOSED / OPEN, SCALE 1:3')
    # ---- item 4 carriage 1:2: top view + front view below
    X4, s4 = 215.0, 0.5
    m4 = [MESH['4']]; ref4 = (T.MX[1], 0, T.Z_CAR)
    Ct = view(m4, TOPV, s4, ref4, (X4, 200.0), res=0.06)
    Cf = view(m4, FRONT, s4, ref4, (X4, 125.0), res=0.06)
    for sy in (1, -1): center_cross(Ct((T.PX, sy * T.Y_ARM, 0)), 3)
    xc = T.PX + T.SV['SHAFT'] - T.SV['L'] / 2
    top_y = Ct((0, T.PLATE_Y0, 0))[1]
    xin = Ct((T.MX[1] + T.CAR_CLR, 0, 0))[0]; xpx = Ct((T.PX, 0, 0))[0]
    dim_h(top_y + 8, xpx, xin, f'{T.PX - T.MX[1] - T.CAR_CLR:.1f}', e0=Ct((0, -T.Y_ARM, 0))[1] + 2, e1=Ct((0, T.MY[0], 0))[1])
    xl4 = Ct((T.PLATE_X1, 0, 0))[0]
    ya, yb = Ct((0, T.Y_ARM, 0))[1], Ct((0, -T.Y_ARM, 0))[1]
    dim_v(xl4 - 9, ya, yb, f'{2 * T.Y_ARM:g}', e0=xpx - 3, e1=xpx - 3)
    yin = Ct((0, T.MY[1] + T.CAR_CLR, 0))[1]
    dim_v(xl4 - 19, yin, ya, f'{T.Y_ARM - T.MY[1] - T.CAR_CLR:.1f}', e0=xin - 1, e1=xpx - 3)
    xo = Ct((T.MX[0] - T.CAR_CLR, 0, 0))[0]
    ybot = Ct((0, T.MY[1] + T.CAR_CLR + T.CAR_T + 9, 0))[1]
    dim_h(ybot - 7, xin, xo, f'{T.MW + 2 * T.CAR_CLR:.1f} SQ', e0=Ct((0, T.MY[1] + T.CAR_CLR, 0))[1], e1=Ct((0, T.MY[1] + T.CAR_CLR, 0))[1])
    xback = Ct((T.MX[0] - T.CAR_CLR - T.CAR_T, 0, 0))[0]
    leader(Ct((xc + T.SV['L'] / 2 + 0.2, -T.Y_ARM + 3, 0)), (xback + 14, top_y - 22),
           f"2X POCKET {T.SV['L'] + 0.4:.1f} X {T.SV['W'] + 0.4:.1f}\nTHRU (ITEM 7)", fs=FS - 3)
    tp = Ct((xc - T.SV['PITCH'] / 2, T.Y_ARM, 0))
    leader(tp + np.array([-0.4, -0.4]), (xback + 14, ya - 4), f"4X Ø1.8 THRU,\n{T.SV['PITCH']:g} PITCH (ITEM 10)", fs=FS - 3)
    lg = Ct((CX, T.MY[1] + T.CAR_CLR + T.CAR_T + 9, 0))
    leader(lg, (xback + 14, ybot - 14), f'SPLIT {T.SPLIT_GAP:g}; 2X EAR Ø{T.HOLE:g} THRU,\nM3 NUT TRAP IN 4B (ITEM 9)', fs=FS - 3)
    fz0, fzc, fz1 = (Cf((0, 0, z))[1] for z in (T.Z_CAR - T.CAR_H, T.Z_CAR, T.Z_CAR + T.PLATE_T))
    xf = Cf((T.MX[0] - T.CAR_CLR - T.CAR_T, 0, 0))[0]
    dim_v(xf + 8, fz0, fzc, f'{T.CAR_H:g}', e0=xf, e1=xf, side='right')
    dim_v(xf + 8, fzc, fz1, f'{T.PLATE_T:g}', e0=xf, e1=xf, side='right')
    caption(X4 + 2, fz0 - 5, 'ITEM 4A + 4B CLAMP CARRIAGE, SCALE 1:2')
    # ---- item 5 arm 1:2 (top + front), item 6 = mirror
    X5, Y5 = 286.0, 252.0
    m5 = [MESH['5']]
    At = view(m5, TOPV, 0.5, (0, 0, 0), (X5, Y5), res=0.1)
    Af = view(m5, FRONT, 0.5, (0, 0, T.z_hub()), (X5, Y5 - 34), res=0.1)
    oc = At((0, 0, 0)); center_cross(oc, 3); hc = At((T.PX, T.Y_ARM, 0)); center_cross(hc, 6)
    L([oc[0] - 4, hc[0] + 7], [oc[1], oc[1]], THIN, CL)
    dim_h(oc[1] + 6, oc[0], hc[0], f'{-T.PX:g}', e0=oc[1], e1=hc[1] + 6)
    dim_v(hc[0] + 12, hc[1], oc[1], f'{T.Y_ARM:g}', e0=hc[0] + 6, e1=hc[0] + 6, side='right')
    leader(At((T.R_OUT * np.cos(np.radians(100)), T.R_OUT * np.sin(np.radians(100)), 0)), (oc[0] + 6, Y5 - 52),
           f'CRADLE R{T.R_IN:.1f} / R{T.R_OUT:.1f},\n{T.CRADLE[0]:.0f}°-{T.CRADLE[1]:.0f}° FROM +X', fs=FS - 3)
    leader(hc + np.array([-1.5, -1.5]), (hc[0] - 4, Y5 - 64), 'Ø6.4 THRU; HORN SLOT\n34 X 6.4 ↧ 1.8 UNDER', ha='right', fs=FS - 3)
    z0, z1 = Af((0, 0, T.z_hub() - 4))[1], Af((0, 0, T.z_hub() + 10))[1]
    xcr = Af((T.R_OUT * np.cos(np.radians(80)), 0, 0))[0]
    dim_v(xcr - 6, z0, z1, '14', e0=xcr, e1=xcr)
    ha_, hb_ = Af((0, 0, T.z_hub()))[1], Af((0, 0, T.z_hub() + T.ARM_T))[1]
    dim_v(hc[0] + 10, ha_, hb_, f'{T.ARM_T:g}', e0=hc[0] + 4, e1=hc[0] + 4, side='right')
    caption(352, Y5 - 76, 'ITEM 5 CLAMP ARM +Y, SCALE 1:2\n(ITEM 6 = MIRROR IMAGE)')
    frame(4, 'AS SHOWN')
    notes_block(158, 98, ['NOTES:',
        '1. PLA, FDM, 4 WALLS, NO SUPPORTS. 4A/4B 30 % INFILL (4A',
        '   SHELF ON THE BED); ITEMS 5, 6 40 %, TOP ON THE BED.',
        '2. ITEM 7 DROPS IN FROM ABOVE, SHAFT UP (ITEM 10 IN THE',
        '   TABS); ARM HUB ON THE SUPPLIED SINGLE-ARM HORN.',
        '3. MG90S SIZES ARE TYPICAL: CHECK THE POCKETS FIRST.',
        f'4. CLOSED: 1.5 FOAM (ITEM 11). OPEN: {T.OPEN_DEG:.0f}° OUT, CLEAR',
        '   OF THE ±30° SWING (>= 16; 19 AT PIVOT 222).',
        '5. GRIP 445-530 FROM THE TAIL (NOT FLAPS, FINS, DOOR).',
        '6. ITEM 7 ON THEIR OWN NANO (D5/D6) + OWN 5 V USB',
        '   CHARGER, COMMON GROUND; NEVER THE ESC BEC.',
        '7. CLAMP NANO OPENS THE ARMS IF THE LINK DROPS.',
        '8. MODULE: UNDO 2X ITEM 9 AND 4A + 4B, SERVOS AND ARMS',
        '   COME OFF AS ONE UNIT; PLUG THE SERVO LEADS.'], pitch=5.2)
    return fig

if __name__ == '__main__':
    out = os.path.join(here, '..')
    base = os.path.join(out, 'SLDP-GS-004_cable-tower')
    figs = []
    with PdfPages(base + '.pdf') as pdf:
        for i, f in enumerate((sheet1, sheet2, sheet3, sheet4), 1):
            fig = f(); pdf.savefig(fig); fig.savefig(f'{base}_sheet{i}.png', dpi=170); figs.append(fig)
            print('sheet', i, 'done', flush=True)
    print(f'mass ~{MASS:.0f} g (solid x 0.5); volumes cm3:', {k: round(v) for k, v in VOL.items()})
