"""Clearance of the rocket to the GS-004 cable tower over the whole gimbal range.
Rocket envelope (conservative): body r 39.3 from the EDF tube bottom (-20 below the tail) to the ogive base (z 530),
r 62 over the grid fins + ship flaps (z 340..460, full ring), tangent ogive 530..632 (SLDP-ST-008 numbers).
Tilts: T = Ry(b) Rx(a), a, b in -29.75..29.75 (the GS-001 stops), pivot 200..270 from the tail.
Obstacles: the mast prism (centred on the rig, on the GS-004 saddle) and the hook arm in each of the 3 allowed directions (-x, +y, -y)."""
import numpy as np, importlib.util, os
here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('T', os.path.join(here, 'SLDP-GS-004_cable_tower.py'))
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)

RO, NOSE_L, OG0, TOP = 39.3, 1.3 * 78.6, 530.0, 632.2
rho = (RO ** 2 + NOSE_L ** 2) / (2 * RO)
def r_of(z):
    if z < OG0: return 62.0 if 340.0 <= z <= 460.0 else RO
    x = z - OG0
    return max(np.sqrt(max(rho ** 2 - x ** 2, 0)) + RO - rho, 0.5)
zs = np.arange(-20.0, TOP + 0.1, 4.0)
th = np.radians(np.arange(0, 360, 6))
pts0 = np.array([(r_of(z) * np.cos(t), r_of(z) * np.sin(t), z) for z in zs for t in th])

def boxes():
    x0, x1 = T.MX; y0, y1 = T.MY; cx = (x0 + x1) / 2; cy = (y0 + y1) / 2
    out = {}
    for side, s in (('(centred)', 1),):
        def tr(bx):
            (a0, a1), (b0, b1), (c0, c1) = bx
            return bx if s > 0 else ((a0, a1), (-b1, -b0), (c0, c1))
        mast = ((x0 - 18, x1), (y0, y1), (T.Z_SADDLE, T.Z_TOP))          # incl. the adapter sleeve on the back
        hooks = {'-x': ((x0 - T.HOOK_LEN - 2, x1), (cy - 12, cy + 12), (T.Z_HOOK, T.Z_HOOK + 22)),
                 'out': ((cx - 12, cx + 12), (y0, y1 + T.HOOK_LEN + 2), (T.Z_HOOK, T.Z_HOOK + 22)),
                 'in (over the arm)': ((cx - 12, cx + 12), (y0 - T.HOOK_LEN - 2, y1), (T.Z_HOOK, T.Z_HOOK + 22))}
        out[f'mast {side}'] = tr(mast)
        for k, h in hooks.items(): out[f'hook {k}, tower {side}'] = tr(h)
    return out

def dist_box(p, bx):
    d = np.zeros_like(p)
    for i, (lo, hi) in enumerate(bx):
        d[:, i] = np.maximum(np.maximum(lo - p[:, i], p[:, i] - hi), 0)
    return np.sqrt((d ** 2).sum(1))

def R(ax, deg):
    c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg))
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]]) if ax == 'x' else np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])

B = boxes()
angs = np.arange(-29.75, 29.76, 29.75 / 6)
for P in (200.0, 222.0, 247.0, 270.0):
    p = pts0 - (0, 0, P)
    best = {k: (1e9, None) for k in B}
    for a in angs:
        for b in angs:
            q = p @ (R('y', b) @ R('x', a)).T
            for k, bx in B.items():
                d = dist_box(q, bx).min()
                if d < best[k][0]: best[k] = (d, (round(a, 1), round(b, 1)))
    print(f'pivot {P:.0f} from the tail:')
    for k, (d, w) in best.items():
        print(f'   {k:28s} min {d:6.1f} mm at a,b = {w}')

# ---------------- launch clamps: carriage + arms open must clear the whole swing; arms closed hold the upright body ----
import trimesh
from scipy.spatial import cKDTree
def mesh(wp):
    v, f = wp.val().tessellate(0.3, 0.3)
    return trimesh.Trimesh(np.array([(p.x, p.y, p.z) for p in v]), np.array(f))
def cloud(wps, n=60000):
    m = trimesh.util.concatenate([mesh(w) for w in wps]); return trimesh.sample.sample_surface_even(m, n)[0]
OPEN = cKDTree(cloud([T.carriage(), T.arm(1, True), T.arm(-1, True), T.servo(1), T.servo(-1)]))
print('clamps open (carriage at z %.0f, arms turned %.0f deg):' % (T.Z_CAR, T.OPEN_DEG))
for P in (200.0, 222.0, 247.0, 270.0):
    p = pts0 - (0, 0, P); best = (1e9, None)
    for a in angs:
        for b in angs:
            d = OPEN.query(p @ (R('y', b) @ R('x', a)).T)[0].min()
            if d < best[0]: best = (d, (round(a, 1), round(b, 1)))
    print(f'   pivot {P:.0f}: min {best[0]:5.1f} mm at a,b = {best[1]}')
CL = cKDTree(cloud([T.arm(1), T.arm(-1)]))
body = np.array([(39.3 * np.cos(t), 39.3 * np.sin(t), z) for z in np.arange(T.z_hub() - 10, T.z_hub() + 16, 1.0) for t in np.radians(np.arange(0, 360, 1.0))])
print(f'clamps closed, upright body (r 39.3): min gap {CL.query(body)[0].min():.2f} mm (foam pad 1.5)')
