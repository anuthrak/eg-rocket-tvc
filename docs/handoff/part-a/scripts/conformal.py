"""Conformal covers from the servo sweep: skin = everything that leaves the body over +/-10 deg on both axes
+ 1.2 mm clearance, 0.8 mm wall, smoothed and tapered; a 0.8 mm plate closes the rest of each opening.
J: -X window (fixed servo). K: -Y notch (riding servo) + a closed pocket below the tail (floor + side plates).
Dummies: J and K turned 180 deg about the rocket axis (+X 6 deg, +Y 100 deg)."""
import numpy as np, trimesh, cadquery as cq, importlib.util
from scipy import ndimage
from servos import assemble_servos
G, RI, RO, WALL, CLR = 37.0, 38.1, 39.3, 0.8, 1.2
spec = importlib.util.spec_from_file_location('B', 'body.py'); B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
# ---- sweep points (body frame)
PF, PR = [], []
for ay in np.linspace(-10, 10, 11):
    for ax in np.linspace(-10, 10, 11):
        o, i, t, sf, sr = assemble_servos(ay, ax)
        for m, L in ((sf, PF), (sr, PR), (i, PR)):
            L.append(np.vstack([m.vertices, m.triangles.mean(1), m.sample(1500)]) + [0, 0, G])
PF, PR = np.vstack(PF), np.vstack(PR)
def heightmap(P, th0, th1, z0, z1, rmin_pts, d=0.5):
    th = np.arange(th0, th1 + 1e-9, d); zz = np.arange(z0, z1 + 1e-9, d)
    r = np.hypot(P[:, 0], P[:, 1]); a = np.degrees(np.arctan2(P[:, 1], P[:, 0])) % 360
    s = r > rmin_pts; e = np.full((len(th), len(zz)), -9.0)
    ia = np.clip(((a[s] - th0) / d).round().astype(int), 0, len(th) - 1); iz = np.clip(((P[s, 2] - z0) / d).round().astype(int), 0, len(zz) - 1)
    ok = (a[s] >= th0) & (a[s] <= th1) & (P[s, 2] >= z0) & (P[s, 2] <= z1)
    np.maximum.at(e, (ia[ok], iz[ok]), r[s][ok] - RO)
    # clearance in all directions: dilate by CLR (theta cells are RO*d*pi/180 mm wide)
    kt = int(np.ceil(CLR / (RO * np.radians(d)))) + 1; kz = int(np.ceil(CLR / d)) + 1
    need = ndimage.maximum_filter(e, size=(2 * kt + 1, 2 * kz + 1))
    need = np.where(need > -9, np.maximum(need, 0) + CLR + WALL, WALL)
    # smooth domes: one per protruding cluster, (1 - rho^2)^0.55 profile, grown until it covers every needed cell
    TH, ZZ = np.meshgrid(th, zz, indexing='ij'); X = np.radians(TH) * RO          # arc length in mm
    lab, nlab = ndimage.label(need > WALL + 0.05)
    h = np.full_like(need, WALL)
    for k in range(1, nlab + 1):
        c = lab == k; xs, zs, hs = X[c], ZZ[c], need[c]
        cx, cz = (xs.min() + xs.max()) / 2, (zs.min() + zs.max()) / 2
        ax, az = (xs.max() - xs.min()) / 2 + 3.0, (zs.max() - zs.min()) / 2 + 3.0
        H = hs.max() + 0.3
        for _ in range(200):
            rho2 = ((X - cx) / ax) ** 2 + ((ZZ - cz) / az) ** 2
            dome = WALL + (H - WALL) * np.clip(1 - rho2, 0, 1) ** 0.55
            bad = c & (dome < need)
            if not bad.any(): break
            ax *= 1.04; az *= 1.04; H += 0.05
        h = np.maximum(h, dome)
    return th, zz, h
def shell_mesh(th, zz, h):
    T, Z = np.meshgrid(np.radians(th), zz, indexing='ij'); Rt = RO + h; Rb = np.maximum(RO + 0.02, Rt - WALL)
    n, m = T.shape
    top = np.c_[(Rt * np.cos(T)).ravel(), (Rt * np.sin(T)).ravel(), Z.ravel()]
    bot = np.c_[(Rb * np.cos(T)).ravel(), (Rb * np.sin(T)).ravel(), Z.ravel()]
    V = np.vstack([top, bot]); off = n * m; F = []
    idx = lambda i, j: i * m + j
    for i in range(n - 1):
        for j in range(m - 1):
            a, b, c, d = idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)
            F += [[a, b, c], [a, c, d], [a + off, c + off, b + off], [a + off, d + off, c + off]]
    ring = [idx(i, 0) for i in range(n)] + [idx(n - 1, j) for j in range(1, m)] + [idx(i, m - 1) for i in range(n - 2, -1, -1)] + [idx(0, j) for j in range(m - 2, 0, -1)]
    for k in range(len(ring)):
        a, b = ring[k], ring[(k + 1) % len(ring)]
        F += [[a, a + off, b], [b, a + off, b + off]]
    mesh = trimesh.Trimesh(V, np.array(F), process=True); mesh.fix_normals(); return mesh
def sector(r0, r1, a0, a1, z0, z1):
    s = cq.Workplane('XY').workplane(offset=z0).circle(r1).circle(r0).extrude(z1 - z0)
    w = cq.Workplane('XY').workplane(offset=z0 - 1).polyline([(0, 0)] + [(200 * np.cos(np.radians(a)), 200 * np.sin(np.radians(a))) for a in np.linspace(a0, a1, 12)]).close().extrude(z1 - z0 + 2)
    return s.intersect(w)
def cq2tm(s):
    v, f = s.val().tessellate(0.05); return trimesh.Trimesh([(p.x, p.y, p.z) for p in v], f)
# J: window 44 x 42 at 186 deg (z 48-90) -> plate over 148-224 deg, z 45-93
thJ, zJ, hJ = heightmap(PF, 148, 224, 45, 93, RO - 0.5)
J = shell_mesh(thJ, zJ, hJ)
# K: notch 239-321 deg, open at the tail; riding parts below the tail at 229-320 deg down to z -9.9
thK, zK, hK = heightmap(PR, 222, 328, -12.0, 35.0, RO - 0.5)
K_skin = shell_mesh(thK, zK, hK)
floor = sector(29.5, RO + 0.5, 222, 328, -12.0, -11.2)                      # bottom of the pocket below the tail
sides = [sector(29.5, RO + 0.3, a, a + 1.2, -12.0, 0.0) for a in (222.0, 326.8)]
inner = sector(29.5, 30.3, 222, 328, -12.0, 0.0)                            # inner wall of the pocket (clear of the tube)
K = trimesh.util.concatenate([K_skin, cq2tm(floor)] + [cq2tm(s) for s in sides] + [cq2tm(inner)])
# body: Rev G part A with the longer vents, no other changes
B.VENT_L, B.VENT_Z = 56.0, 138.0
A = B.tube(B.A_LEN, 0)
for ang in B.STRAKE_ANGLES: A = A.union(B.strake(ang))
for ang in (0, 180): A = A.cut(B.hole(G, ang))
for ang in (45, 225): A = A.cut(B.hole(G - 0.5, ang))
for ang in (0, 90, 180, 270): A = A.cut(B.slot(B.VENT_Z, ang, B.VENT_L, B.VENT_W))
A = A.cut(B.radial(B.prism(B.NOTCH_W, -20, B.NOTCH_TOP, B.NOTCH_R), B.NOTCH_ANG))
A = A.cut(B.radial(B.prism(B.WIN_W, B.WIN_Z0, B.WIN_Z1, B.WIN_R), B.WIN_ANG))
A = B.joint_holes(A, [B.Z_AB - B.JOINT_HOLE])
cq.exporters.export(A, 'A_lower_body_revG_conformal.stl', tolerance=0.05, angularTolerance=0.1)
cq.exporters.export(A, 'A_lower_body_revG_conformal.step')
R180 = trimesh.transformations.rotation_matrix(np.pi, (0, 0, 1))
Jd, Kd = J.copy(), K.copy(); Jd.apply_transform(R180); Kd.apply_transform(R180)
for n, m in (('J_window_cover_conformal', J), ('K_notch_cover_conformal', K), ('J_dummy_fairing_+X', Jd), ('K_dummy_fairing_+Y', Kd)):
    m.export(n + '.stl')
def stats(name, m, th, zz, h):
    vol = abs(m.volume) if m.is_volume else sum(abs(p.volume) for p in m.split(only_watertight=False))
    c = m.center_mass if m.is_volume else m.centroid
    print(f'{name}: max {h.max():.1f} mm proud, {vol * 1.24 / 1000:.1f} g PLA, centroid r {np.hypot(*m.centroid[:2]):.1f} mm, z {zz[0]:.0f}..{zz[-1]:.0f}')
stats('J', J, thJ, zJ, hJ); stats('K', K, thK, zK, hK)
print('horn-bump area of J (>3 mm proud): %.0f mm2' % ((hJ > 3).sum() * 0.25 * RO * np.radians(0.5) / 0.5))
