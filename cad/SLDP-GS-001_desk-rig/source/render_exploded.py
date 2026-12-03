"""Rev D colour renders: exploded rig (1, 3, 4 + bearings, spacers, screws) and the two pivots exploded along the axle."""
import os; os.environ['PYOPENGL_PLATFORM'] = 'egl'
import numpy as np, trimesh, pyrender, importlib.util
from PIL import Image, ImageOps, ImageDraw, ImageFont
here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('D', os.path.join(here, 'SLDP-GS-001_desk_rig_drawing.py')); D = importlib.util.module_from_spec(spec)
spec.loader.exec_module(D)                       # needs SLDP_ST008_STL like the drawing
R = D.R
COL = {1: (0.16, 0.42, 0.86), 3: (0.95, 0.55, 0.15), 4: (0.6, 0.62, 0.65), 13: (0.78, 0.8, 0.84), 14: (0.15, 0.7, 0.45), 7: (0.2, 0.2, 0.22)}
def mat(c, metal=0.0): return pyrender.MetallicRoughnessMaterial(baseColorFactor=list(c) + [1], roughnessFactor=0.45, metallicFactor=metal, doubleSided=True)
def look(eye, target):
    eye, target = np.array(eye, float), np.array(target, float); f = target - eye; f /= np.linalg.norm(f); up = np.array([0, 0, 1.0])
    r = np.cross(f, up); r /= np.linalg.norm(r); u = np.cross(r, f); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = r, u, -f, eye; return M
def shot(items, eye, target, W=1400, H=1000, fov=20):
    s = pyrender.Scene(bg_color=[1, 1, 1, 0], ambient_light=[0.25, 0.25, 0.27])
    for m, it in items: s.add(pyrender.Mesh.from_trimesh(m, material=mat(COL[it], 0.6 if it in (13, 7) else 0.0), smooth=False))
    dist = np.linalg.norm(np.subtract(eye, target))
    s.add(pyrender.PerspectiveCamera(yfov=np.radians(fov), aspectRatio=W / H, znear=max(5.0, dist - 400), zfar=dist + 600), pose=look(eye, target))
    for dd, k in (((1, -1, 2), 1.7), ((-1, -0.3, 0.6), 0.9), ((0.2, 1, -0.5), 0.6)):
        s.add(pyrender.DirectionalLight(color=np.ones(3), intensity=k), pose=look(np.array(target) + np.array(dd) * 300, target))
    s.add(pyrender.DirectionalLight(color=np.ones(3), intensity=1.0), pose=look(eye, target))
    r = pyrender.OffscreenRenderer(W, H); img, _ = r.render(s, flags=pyrender.RenderFlags.RGBA); r.delete()
    im = Image.fromarray(img, 'RGBA'); bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im)
    bg = bg.convert('RGB'); bb = ImageOps.invert(bg.convert('L')).point(lambda v: 255 if v > 8 else 0).getbbox()
    return bg.crop((max(bb[0] - 30, 0), max(bb[1] - 30, 0), min(bb[2] + 30, W), min(bb[3] + 30, H)))
# overall exploded
dz_m, dz_c = 70.0, 165.0
items = [(D.ITEMS['4_outer_ring'], 4)]
m3 = D.ITEMS['3_middle_ring'].copy(); m3.apply_translation((0, 0, dz_m)); items.append((m3, 3))
c1 = D.ITEMS['1_collar'].copy(); c1.apply_translation((0, 0, dz_c)); items.append((c1, 1))
for ax, z, f, head in (('x', dz_c, R.x_post1, D.XH), ('-x', dz_c, R.x_post1, D.XH), ('y', dz_m, R.y_mb, D.YH), ('-y', dz_m, R.y_mb, D.YH)):
    b = D._on_axis(D.BRG, ax, f - R.BRG_B + 14); b.apply_translation((0, 0, z)); items.append((b, 13))
    s_ = D._on_axis(D.SPC, ax, f + 0.075 + 24, D._SPC_X); s_.apply_translation((0, 0, z)); items.append((s_, 14))
    k = D._on_axis(D.SCR, ax, head + 26); k.apply_translation((0, 0, dz_m if ax in ('x', '-x') else 0.0)); items.append((k, 7))
A = shot(items, (420, -520, 420), (-10, 0, 85), fov=26)
piv = []
for ax, eye in (('x', (110, -120, 70)), ('y', (-150, 25, 75))):
    pp, off = D.pivot_parts(ax, 1.0)
    c = (62, 0, 2) if ax == 'x' else (0, 80, 2)
    piv.append(shot([(m, it) for _, m, it in pp], np.add(c, eye), c, W=1200, H=800, fov=24))
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
H = 900; A = A.resize((int(A.width * H / A.height), H))
pw = int(max(p.width * (H / 2 - 30) / p.height for p in piv)); piv = [p.resize((int(p.width * (H / 2 - 30) / p.height), int(H / 2 - 30))) for p in piv]
W = A.width + max(p.width for p in piv) + 90
c = Image.new('RGB', (W, H + 190), 'white'); d = ImageDraw.Draw(c)
d.text((30, 24), 'SLDP-GS-001 Rev D: ball-bearing pivots, exploded', font=ImageFont.truetype(FB, 34), fill=(25, 25, 30))
d.text((30, 70), 'Blue 1 collar   Orange 3 middle ring   Grey 4 outer ring   Silver 13 683ZZ bearing   Green 14 spacer ring   Dark 7 M3 x 12 (axle)', font=ImageFont.truetype(F, 21), fill=(90, 90, 100))
c.paste(A, (30, 120)); x = A.width + 60
c.paste(piv[0], (x, 120)); c.paste(piv[1], (x, 120 + H // 2 + 10))
f2 = ImageFont.truetype(F, 22)
d.text((30 + A.width // 2 - 150, H + 135), 'Whole rig: 4 → 3 → 1, hardware on each axle', font=f2, fill=(40, 40, 50))
d.text((x, 120 + H // 2 - 25), 'Inner pivot (+X): 1 post ← 13 ← 14 ← 3 boss ← 7', font=f2, fill=(40, 40, 50))
d.text((x, 120 + H - 15), 'Outer pivot (+Y): 7 → 4 → 14 → 13 → 3 boss', font=f2, fill=(40, 40, 50))
c.save(os.path.join(here, 'SLDP-GS-001_revD_exploded_render.png')); print(c.size)
