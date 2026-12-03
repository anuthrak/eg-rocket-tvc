import os; os.environ['PYOPENGL_PLATFORM'] = 'egl'
import numpy as np, trimesh, pyrender
from PIL import Image, ImageOps, ImageDraw, ImageFont
from servos import assemble_servos
G = 37.0; Rm = trimesh.transformations.rotation_matrix
def mat(rgb): return pyrender.MetallicRoughnessMaterial(baseColorFactor=list(rgb) + [1.0], roughnessFactor=0.55, metallicFactor=0.0, doubleSided=True)
BODY, DUCT, DARK, GIM, SERVO = (0.84, 0.85, 0.88), (0.95, 0.55, 0.15), (0.25, 0.26, 0.29), (0.55, 0.57, 0.6), (0.85, 0.2, 0.2)
def cut(m, n=(1, 1, 0)):
    return trimesh.intersections.slice_mesh_plane(m, plane_normal=-np.array(n, float) / np.linalg.norm(n), plane_origin=[0, 0, 0])
def parts(ay, ax):
    o, i, t, sf, sr = assemble_servos(ay, ax)
    for m in (o, i, sf, sr): m.apply_translation((0, 0, G))
    tt = trimesh.load('tube003.stl'); tt.apply_translation((0, 0, -G)); tt.apply_transform(Rm(np.radians(ax), (1, 0, 0))); tt.apply_transform(Rm(np.radians(ay), (0, 1, 0))); tt.apply_translation((0, 0, G))
    return [(o, GIM), (i, GIM), (sf, SERVO), (sr, SERVO), (tt, DARK)]
def scene(cutaway=False, ay=0, ax=0, cutn=(1, 1, 0), cut_tube=False):
    s = pyrender.Scene(bg_color=[1, 1, 1, 0], ambient_light=[0.22, 0.22, 0.24])
    for f, c in (('A_lower_body_revG_duct.stl', BODY), ('M_intake_duct.stl', DUCT)):
        m = trimesh.load(f); s.add(pyrender.Mesh.from_trimesh(cut(m, cutn) if cutaway else m, material=mat(c), smooth=False))
    for m, c in parts(ay, ax):
        if cut_tube: m = cut(m, cutn)
        s.add(pyrender.Mesh.from_trimesh(m, material=mat(c), smooth=False))
    return s
def look(eye, target):
    eye, target = np.array(eye, float), np.array(target, float); f = target - eye; f /= np.linalg.norm(f); up = np.array([0, 0, 1.0])
    r = np.cross(f, up); r /= np.linalg.norm(r); u = np.cross(r, f); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = r, u, -f, eye; return M
def az(deg, el, dist, tz):
    a, e = np.radians(deg), np.radians(el); return [dist * np.cos(e) * np.cos(a), dist * np.cos(e) * np.sin(a), tz + dist * np.sin(e)]
def shot(s, eye, target, W=900, H=1100, fov=24):
    s.add(pyrender.PerspectiveCamera(yfov=np.radians(fov), aspectRatio=W / H, znear=max(20.0, np.linalg.norm(np.subtract(eye, target)) - 250), zfar=2000.0), pose=look(eye, target))
    for d, k in (((1, 1, 2), 1.6), ((-1, -0.3, 0.6), 0.9), ((0.2, -1, -0.5), 0.6)):
        s.add(pyrender.DirectionalLight(color=np.ones(3), intensity=k), pose=look(np.array(target) + np.array(d) * 300, target))
    s.add(pyrender.DirectionalLight(color=np.ones(3), intensity=1.1), pose=look(eye, target))
    r = pyrender.OffscreenRenderer(W, H); img, _ = r.render(s, flags=pyrender.RenderFlags.RGBA); r.delete()
    im = Image.fromarray(img, 'RGBA'); bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im); return bg.convert('RGB')
shot(scene(), az(233, 14, 820, 78), [0, 0, 78]).save('d0.png')                                   # outside, -X/-Y: no bulges
shot(scene(True), az(53, 20, 700, 75), [0, 0, 75]).save('d1.png')                                 # cutaway
shot(scene(True, cutn=(1, 0, 0), cut_tube=True), az(0, 4, 210, 56), [0, 0, 56], 900, 900).save('d2.png')     # lip close-up, neutral
shot(scene(True, 10, 10, cutn=(1, 0, 0), cut_tube=True), az(0, 4, 210, 56), [0, 0, 56], 900, 900).save('d3.png')  # lip at 10/10
