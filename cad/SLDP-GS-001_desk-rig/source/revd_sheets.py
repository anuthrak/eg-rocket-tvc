# Rev D sheets 4 and 5 for SLDP-GS-001 (exec'd inside SLDP-GS-001_desk_rig_drawing.py: uses its helpers and R, ITEMS)
from trimesh.transformations import rotation_matrix as _Rm, translation_matrix as _Tm
BRG = LD('gs001_13_bearing_683zz.stl')          # spans x 0..3 (axis +x), centred on the x axis
SPC = LD('gs001_14_spacer.stl')                 # axis z, 0..SP_T
XH, YH = R.x_mb + R.ENGAGE, R.y_mb + R.GAP + R.ENGAGE

def _screw():
    """M3 x 12 socket head along +x: head x 0..3, shank x -12..0."""
    h = trimesh.creation.cylinder(2.75, 3.0, sections=40); h.apply_transform(_Rm(np.pi / 2, (0, 1, 0))); h.apply_translation((1.5, 0, 0))
    hx = trimesh.creation.cylinder(1.25, 2.0, sections=6); hx.apply_transform(_Rm(np.pi / 2, (0, 1, 0))); hx.apply_translation((2.6, 0, 0))
    s = trimesh.creation.cylinder(1.5, R.SCREW_L, sections=28); s.apply_transform(_Rm(np.pi / 2, (0, 1, 0))); s.apply_translation((-R.SCREW_L / 2, 0, 0))
    m = trimesh.util.concatenate([h, s]); return m
SCR = _screw()
_AX = {'x': np.eye(4), 'y': _Rm(np.pi / 2, (0, 0, 1)), '-x': _Rm(np.pi, (0, 0, 1)), '-y': _Rm(-np.pi / 2, (0, 0, 1))}
def _on_axis(m, ax, s0, extra=np.eye(4)):
    """Place a part built along +x at axial position s0 on pivot axis ax ('x', 'y', '-x', '-y')."""
    q = m.copy(); q.apply_transform(extra); q.apply_translation((s0, 0, 0)); q.apply_transform(_AX[ax]); return q
_SPC_X = _Rm(np.pi / 2, (0, 1, 0))               # spacer z axis -> x axis
import cadquery as _cq, tempfile as _tf
_CQ = {}
def _crop(key, lo, hi):
    """Closed crop of an item (CadQuery intersect), as a mesh: open slices confuse the hidden-line pass."""
    if key not in _CQ:
        _CQ[key] = {'1a': lambda: R.collar()[0], '3': R.middle_ring, '4': R.outer_ring}[key]()
    s = _CQ[key].intersect(R.box(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
    f = _tf.NamedTemporaryFile(suffix='.stl', delete=False).name
    _cq.exporters.export(s, f, tolerance=0.03, angularTolerance=0.1); return trimesh.load(f)

def pivot_parts(ax, ex=0.0):
    """Meshes of one pivot (+x inner or +y outer), each exploded by ex * (its offset) along the axis.
    Returns list of (name, mesh, item) in assembly order from the inside out."""
    if ax == 'x':
        f = R.x_post1; head = XH
        inner = _crop('1a', (36, -8, -12), (52, 8, 19)); outer = _crop('3', (49.5, -15, -12), (72, 15, 17))
        tr = lambda m, d: (m.apply_translation((d, 0, 0)), m)[1]
    else:
        f = R.y_mb; head = YH
        inner = _crop('3', (-15, 58, -12), (15, 74.5, 17)); outer = _crop('4', (-22, 74.5, -9), (22, 88, 17))
        tr = lambda m, d: (m.apply_translation((0, d, 0)), m)[1]
    brg = _on_axis(BRG, ax, f - R.BRG_B); spc = _on_axis(SPC, ax, f + (R.GAP - R.SP_T) / 2, _SPC_X); scr = _on_axis(SCR, ax, head)
    off = {'inner': 0, 'brg': 9, 'spc': 16, 'outer': 25, 'scr': 41}
    out = []
    for name, m, it in (('inner', inner, 1 if ax == 'x' else 3), ('brg', brg, 13), ('spc', spc, 14), ('outer', outer, 3 if ax == 'x' else 4), ('scr', scr, 7)):
        out.append((name, tr(m, ex * off[name]), it))
    return out, off

# ======================================================================== SHEET 4: bearing pivot details
def sheet4():
    fig = S.new_sheet()
    sc, cx, cy = 4.5, 112.0, 168.0
    X = pivot_section(cx, cy, sc, 'x', 'DETAIL E: INNER PIVOT (+X), SECTION A-A  4.5:1  (OUTER PIVOT B-B THE SAME)')
    f = R.x_post1; zt = cy + sc * 16
    dim_h(zt + 6, X(f - R.BRG_B), X(f), f'{R.BRG_B:.1f}', e0=cy + sc * R.BRG_D / 2, e1=cy + sc * R.BRG_D / 2, fs=FS - 3)
    dim_h(zt + 14, X(f), X(R.x_mb), f'{R.GAP:.1f} GAP', e0=cy + sc * 14, e1=cy + sc * 12, fs=FS - 3)
    dim_h(zt + 23, X(R.x_mb), X(XH), f'{R.ENGAGE:.1f} THREAD (Ø{R.PILOT:g} PILOT)', e0=cy + sc * 12, e1=cy + sc * 2.75, fs=FS - 3)
    yl = cy - sc * 16 - 14
    leader((X(f - R.BRG_B / 2), cy + sc * R.BRG_D / 2 - 0.6), (18, yl), f'683ZZ POCKET Ø{R.BRG_FIT:.1f} X {R.BRG_B:.1f}, LIGHT PRESS: Ø FROM ITEM 0B (6.9 / 7.0 / 7.1)', ha='left', fs=FS - 3)
    leader((X(f - R.BRG_B - R.RELIEF_T / 2), cy - sc * 2.4), (18, yl - 9), f'FLOOR RELIEF Ø{R.RELIEF_D:g} X {R.RELIEF_T:g}: THE FLOOR TOUCHES THE OUTER RACE ONLY', ha='left', fs=FS - 3)
    leader((X(f - R.BRG_B / 2), cy - sc * 3.2), (18, yl - 18), f'ITEM 13 683ZZ (Ø{R.BRG_d:g} / Ø{R.BRG_D:g} X {R.BRG_B:g}), OUTER FACE FLUSH WITH THE POST FACE', ha='left', fs=FS - 3)
    leader((X(XH - R.SCREW_L + 0.5), cy - sc * 1.5), (18, yl - 27), f'ITEM 7 TIP: {f - R.BRG_B - (XH - R.SCREW_L):.1f} PAST THE BEARING', ha='left', fs=FS - 3)
    leader((X(f + R.GAP / 2), cy + sc * 2.0), (190, cy + 52), f'ITEM 14 SPACER {R.SP_T:g}: AXIAL PLAY\n{(R.GAP - R.SP_T) / 2:.3f} EACH SIDE, {R.GAP - R.SP_T:.2f} PER PIVOT', fs=FS - 3)
    leader((X(XH + 1.5), cy - sc * 2.75), (190, cy - 40), 'ITEM 7 M3 X 12: HEAD IN THE Ø6.2\nC-BORE, TIP RUNS IN THE BEARING BORE', fs=FS - 3)
    txt(X(f - 1.5), cy - sc * 9.5, 'ITEM 1', fs=FS - 3, bbox=dict(fc='white', ec='none', pad=0.5))
    txt(X(R.x_mb + 3.5), cy - sc * 9.5, 'ITEM 3', fs=FS - 3, bbox=dict(fc='white', ec='none', pad=0.5))
    # ---- item 14 spacer 10:1
    SX, SY, s14 = 318.0, 232.0, 10.0
    for r_ in (R.SP_OD / 2, R.SP_ID / 2): S.ax.add_patch(Circle((SX, SY), s14 * r_, fill=False, ec=K, lw=THICK * 0.8, zorder=4))
    L([SX - 28, SX + 28], [SY, SY], THIN, CL); L([SX, SX], [SY - 28, SY + 28], THIN, CL)
    leader((SX + s14 * R.SP_OD / 2 * 0.707, SY + s14 * R.SP_OD / 2 * 0.707), (SX + 26, SY + 28), f'Ø{R.SP_OD:g}', fs=FS - 3)
    leader((SX - s14 * R.SP_ID / 2 * 0.707, SY - s14 * R.SP_ID / 2 * 0.707), (SX - 30, SY - 26), f'Ø{R.SP_ID:g}', ha='right', fs=FS - 3)
    bx = SX + 50
    poly([(bx, SY - s14 * R.SP_OD / 2), (bx + s14 * R.SP_T, SY - s14 * R.SP_OD / 2), (bx + s14 * R.SP_T, SY + s14 * R.SP_OD / 2), (bx, SY + s14 * R.SP_OD / 2)], THICK * 0.8)
    L([bx, bx + s14 * R.SP_T], [SY + s14 * R.SP_ID / 2] * 2, THIN, HD); L([bx, bx + s14 * R.SP_T], [SY - s14 * R.SP_ID / 2] * 2, THIN, HD)
    dim_h(SY + 28, bx, bx + s14 * R.SP_T, f'{R.SP_T:g}', e0=SY + s14 * R.SP_OD / 2, e1=SY + s14 * R.SP_OD / 2, fs=FS - 3)
    caption(SX + 22, SY - 30, 'ITEM 14 SPACER RING  10:1  (PRINT 6, PLA)')
    # ---- item 0B coupon 2:1 (pockets toward the viewer)
    CX, CY, c0 = 330.0, 162.0, 2.0
    poly([(CX - c0 * 21, CY - c0 * 7), (CX + c0 * 21, CY - c0 * 7), (CX + c0 * 21, CY + c0 * 7), (CX - c0 * 21, CY + c0 * 7)], THICK * 0.8)
    for i, d in enumerate((6.9, 7.0, 7.1)):
        x = CX + c0 * (-13 + 13 * i)
        S.ax.add_patch(Circle((x, CY), c0 * d / 2, fill=False, ec=K, lw=THICK * 0.8, zorder=4))
        S.ax.add_patch(Circle((x, CY), c0 * R.HOLE / 2, fill=False, ec=K, lw=THIN, zorder=4))
        L([x, x], [CY - c0 * 6, CY + c0 * 6], THIN, CL)
        txt(x, CY - c0 * 7 - 3, f'Ø{d:.1f}\n({i + 1} DIMPLE{"S" if i else ""})', va='top', fs=FS - 3.5)
    dim_h(CY + c0 * 7 + 7, CX - c0 * 21, CX + c0 * 21, '42', e0=CY + c0 * 7, e1=CY + c0 * 7, fs=FS - 3)
    dim_h(CY + c0 * 7 + 16, CX - c0 * 13, CX, '13', e0=CY + c0 * 3.5, e1=CY + c0 * 3.5, fs=FS - 3)
    dim_v(CX + c0 * 21 + 8, CY - c0 * 7, CY + c0 * 7, '14', e0=CX + c0 * 21, e1=CX + c0 * 21, side='right', fs=FS - 3)
    caption(CX, CY - c0 * 7 - 16, f'ITEM 0B POCKET-FIT COUPON  2:1')
    txt(CX, CY - c0 * 7 - 21.5, f'8 THICK; POCKETS {R.BRG_B:g} DEEP + RELIEF, Ø{R.HOLE:g} THRU', fs=FS - 3.5, va='top')
    tbx, tby, tbw, tbh = frame(4, 'AS SHOWN')
    notes_block(190, 116, ['BEARING PIVOT NOTES:',
        '1. PRINT ITEM 0B FIRST, ON ITS SIDE (POCKETS HORIZONTAL, AS ON ITEMS 1 AND 3). PRESS',
        '   A 683ZZ INTO EACH POCKET BY THUMB. USE THE SMALLEST THAT TAKES IT WITHOUT CRACKING',
        '   AND HOLDS IT WHEN SHAKEN; SET BRG_FIT IN THE SOURCE, REGENERATE ITEMS 1 AND 3.',
        '2. 683ZZ = METAL SHIELDS, NOT 2RS (RUBBER SEALS ADD MORE DRAG THAN THE BEARING).',
        '   WIPE OUT MOST OF THE GREASE, ONE DROP OF LIGHT OIL.',
        '3. PRESS ON THE OUTER RACE ONLY, FLUSH WITH THE FACE. LOOSE: ONE DROP OF CA ON THE',
        '   OUTER RACE, NONE NEAR THE SHIELD.',
        '4. ITEM 14 ON THE INNER RACE (A DAB OF GREASE HOLDS IT) BEFORE THE OUTER PART GOES ON.',
        '5. CHECK: FREE TO THE ±30° STOPS, NO RATTLE. TARGET BREAKAWAY ≤ 30 G·MM PER AXIS.'], fs=FS - 3.5, pitch=4.4)
    return fig

# ======================================================================== SHEET 5: exploded assembly
def _show(meshes, d, up, sc, ref3, ref2):
    return view([m for _, m, _ in meshes], d, up, sc, ref3, ref2)

def sheet5():
    fig = S.new_sheet()
    # ---- overall exploded iso: outer ring (fixed) -> middle ring +60 -> collar +125, pivot hardware exploded on its axes
    sc = 0.5; OX, OY = 118.0, 150.0
    dz_m, dz_c = 70.0, 165.0
    parts = []
    o4 = ITEMS['4_outer_ring'].copy(); parts.append(o4)
    m3 = ITEMS['3_middle_ring'].copy(); m3.apply_translation((0, 0, dz_m)); parts.append(m3)
    c1 = ITEMS['1_collar'].copy(); c1.apply_translation((0, 0, dz_c)); parts.append(c1)
    hw = []
    for ax, z, f, head, e in (('x', dz_c, R.x_post1, XH, 1), ('-x', dz_c, R.x_post1, XH, 1), ('y', dz_m, R.y_mb, YH, 1), ('-y', dz_m, R.y_mb, YH, 1)):
        b = _on_axis(BRG, ax, f - R.BRG_B + 14); b.apply_translation((0, 0, z)); hw.append(b)
        s_ = _on_axis(SPC, ax, f + 0.075 + 24, _SPC_X); s_.apply_translation((0, 0, z)); hw.append(s_)
        zs = dz_m if ax in ('x', '-x') else 0.0                                     # screws thread into the OUTER part
        k = _on_axis(SCR, ax, head + 26); k.apply_translation((0, 0, zs)); hw.append(k)
    d = (-1.0, 1.25, -0.85)
    P = view(parts + hw, d, (0, 0, 1), sc, (0, 0, 60), (OX, OY), lws={k: THIN * 0.9 for k in range(3, 3 + len(hw))})
    for zz in (dz_m, dz_c):                                                         # assembly axis (vertical)
        a, b = P((0, 0, 0)), P((0, 0, zz)); L([a[0], b[0]], [a[1], b[1]], THIN, CL)
    for ax_, v, zz in (((1, 0, 0), 1, dz_c), ((-1, 0, 0), 1, dz_c), ((0, 1, 0), 1, dz_m), ((0, -1, 0), 1, dz_m)):
        a, b = P(np.array(ax_) * 40 + (0, 0, zz)), P(np.array(ax_) * 118 + (0, 0, zz)); L([a[0], b[0]], [a[1], b[1]], THIN, CL)
    for ax_ in ((1, 0, 0), (-1, 0, 0)):                                             # inner-axis screws: in the item 3 bosses
        a, b = P(np.array(ax_) * 52 + (0, 0, dz_m)), P(np.array(ax_) * 98 + (0, 0, dz_m)); L([a[0], b[0]], [a[1], b[1]], THIN, CL)
    pl = lambda a, r, z: (r * np.cos(np.radians(a)), r * np.sin(np.radians(a)), z)
    for n, p3, off in ((4, pl(250, R.OR[1], 0), (-26, -10)), (3, pl(215, R.MR[1], dz_m), (-30, -4)), (1, pl(215, R.r_band, dz_c - 58), (-30, 4)),
                       (13, (R.x_post1 + 15.5, 0, dz_c + R.BRG_D / 2), (4, 18)), (14, (R.x_post1 + 24.5, 0, dz_c + R.SP_OD / 2), (14, 14)),
                       (7, (XH + 28, 0, dz_m + 2.75), (18, 8)), (7, (0, -YH - 28, 2.75), (-6, -18))):
        p = P(p3); balloon(p, p + np.array(off), n)
    caption(OX, 84, 'EXPLODED ASSEMBLY (ISOMETRIC)  1:2   ITEMS 5, 6 NOT SHOWN (AS REV C)')
    # ---- pivot details, exploded along the axle, 2:1
    for ax, (px, py), title in (('x', (300.0, 205.0), 'INNER PIVOT (+X), EXPLODED  2:1'), ('y', (300.0, 118.0), 'OUTER PIVOT (+Y), EXPLODED  2:1')):
        pp, off = pivot_parts(ax, 1.0)
        d = (-0.42, 1.0, -0.62) if ax == 'x' else (-1.0, -0.42, -0.62)
        c3 = (60.0, 0, 0) if ax == 'x' else (0, 78.0, 0)
        Pp = _show(pp, d, (0, 0, 1), 2.0, c3, (px, py))
        u = np.array((1, 0, 0) if ax == 'x' else (0, 1, 0), float); f = R.x_post1 if ax == 'x' else R.y_mb
        a, b = Pp(u * (f - 12)), Pp(u * (f + 52)); L([a[0], b[0]], [a[1], b[1]], THIN, CL)
        spots = {'inner': u * (f - 3.5) + (0, 0, 11) * np.array([1, 1, 1]), 'brg': u * (f - 1.5 + 9) + (0, 0, R.BRG_D / 2),
                 'spc': u * (f + 0.5 + 16) + (0, 0, R.SP_OD / 2), 'outer': u * (f + 6 + 25) + (0, 0, 11), 'scr': u * ((XH if ax == 'x' else YH) + 1.5 + 41) + (0, 0, 2.75)}
        lifts = {'inner': (-6, 18), 'brg': (-4, 20), 'spc': (2, 22), 'outer': (6, 18), 'scr': (8, 16)}
        for name, m, it in pp:
            p = Pp(spots[name]); balloon(p, p + np.array(lifts[name]), it)
        caption(px, py - 38, title)
    tbx, tby, tbw, tbh = frame(5, 'AS SHOWN')
    notes_block(18, 70, ['ASSEMBLY ORDER (EACH PIVOT THE SAME, INSIDE OUT):',
        '1. PRESS ITEM 13 INTO THE INNER PART (ITEM 1 POST / ITEM 3 OUTER BOSS), FLUSH (SHEET 4).',
        '2. DAB OF GREASE, ITEM 14 ON THE BEARING\'S INNER RACE.',
        '3. BRING THE OUTER PART UP (ITEM 3 OVER ITEM 1 / ITEM 4 OVER ITEM 3), HOLES IN LINE.',
        '4. DRIVE ITEM 7 FROM OUTSIDE THROUGH THE OUTER PART AND ITEM 14 INTO THE BEARING BORE;',
        '   HEAD DOWN IN THE C-BORE (2.5 HEX KEY). REPEAT ON THE OPPOSITE PIVOT.',
        '5. SWING THE AXIS TO BOTH STOPS: FREE, NO RATTLE. THEN THE NEXT AXIS OUT.'], fs=FS - 3.5, pitch=4.4)
    return fig
