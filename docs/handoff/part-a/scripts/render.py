import os; os.environ['PYOPENGL_PLATFORM'] = 'egl'
import numpy as np, trimesh, pyrender, cadquery as cq
from PIL import Image, ImageDraw, ImageFont
from servos import assemble_servos
G = 37.0
def tvc003_tube():
    z_bot, z_top, cage = G - 57.0, G + 14.0, 31.5; W = cq.Workplane
    t = W().workplane(offset=z_bot).circle(17.5).circle(16.0).extrude(z_top - z_bot)
    t = t.union(W().workplane(offset=z_bot - 4.9).circle(22.4).circle(16.0).extrude(4.9))
    t = t.union(W().workplane(offset=z_bot - cage).circle(22.4).circle(20.6).extrude(7.5))
    for k in range(6):
        st = W().workplane(offset=z_bot - cage + 7.5).center(21.5, 0).rect(1.8, 3.5).extrude(cage - 7.5 - 4.9)
        t = t.union(st.rotate((0, 0, 0), (0, 0, 1), 30 + 60 * k))
    edf = W().workplane(offset=-45).circle(19.8).circle(15).extrude(25)
    return t.union(edf)
cq.exporters.export(tvc003_tube(), 'tube003.stl', tolerance=0.05, angularTolerance=0.1)
o, i, t, sf, sr = assemble_servos(0, 0)
for m in (o, i, sf, sr): m.apply_translation((0, 0, G))
def mat(rgb, a=1.0, rough=0.55, metal=0.0):
    return pyrender.MetallicRoughnessMaterial(baseColorFactor=list(rgb) + [a], roughnessFactor=rough, metallicFactor=metal, doubleSided=True, alphaMode='BLEND' if a < 1 else 'OPAQUE')
BODY = (0.84, 0.85, 0.88); COVER = (0.16, 0.45, 0.85); RING = (0.95, 0.55, 0.15); DARK = (0.25, 0.26, 0.29); SERVO = (0.12, 0.12, 0.14)
items = [('A_lower_body_revG.stl', BODY), ('J_window_cover.stl', COVER), ('K_notch_cover.stl', COVER), ('L_tail_skirt_ring.stl', RING), ('tube003.stl', DARK)]
def scene():
    s = pyrender.Scene(bg_color=[1, 1, 1, 1], ambient_light=[0.22, 0.22, 0.24])
    for f, c in items:
        m = trimesh.load(f); m.fix_normals()
        s.add(pyrender.Mesh.from_trimesh(m, material=mat(c), smooth=False))
    for m, c in ((o, (0.55, 0.57, 0.6)), (i, (0.55, 0.57, 0.6)), (sf, SERVO), (sr, SERVO)):
        s.add(pyrender.Mesh.from_trimesh(m, material=mat(c), smooth=False))
    return s
def look(eye, target):
    eye, target = np.array(eye, float), np.array(target, float)
    f = target - eye; f /= np.linalg.norm(f); up = np.array([0, 0, 1.0])
    if abs(f @ up) > 0.95: up = np.array([0, 1.0, 0])
    r = np.cross(f, up); r /= np.linalg.norm(r); u = np.cross(r, f)
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = r, u, -f, eye; return M
def shot(eye, target, W=900, H=1100, mag=None):
    s = scene()
    cam = pyrender.OrthographicCamera(xmag=mag, ymag=mag * H / W) if mag else pyrender.PerspectiveCamera(yfov=np.radians(24), aspectRatio=W / H, znear=150.0, zfar=1500.0)
    s.add(cam, pose=look(eye, target))
    for d, inten in (((1, 1, 2), 1.6), ((-1, -0.3, 0.6), 0.9), ((0.2, -1, -0.5), 0.6)):
        s.add(pyrender.DirectionalLight(color=np.ones(3), intensity=inten), pose=look(np.array(target) + np.array(d) * 300, target))
    s.add(pyrender.DirectionalLight(color=np.ones(3), intensity=1.1), pose=look(eye, target))
    r = pyrender.OffscreenRenderer(W, H); img, _ = r.render(s, flags=pyrender.RenderFlags.RGBA); r.delete()
    im = Image.fromarray(img, 'RGBA'); bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im); return bg.convert('RGB')
def az(deg, el, dist, tz):
    a, e = np.radians(deg), np.radians(el)
    return [dist * np.cos(e) * np.cos(a), dist * np.cos(e) * np.sin(a), tz + dist * np.sin(e)]
views = [shot(az(233, 14, 820, 78), [0, 0, 78]),             # -X/-Y side: both covers
         shot(az(53, 14, 820, 78), [0, 0, 78]),              # +X/+Y side: clean, vents
         shot(az(250, -42, 560, 0), [0, 0, 10])]            # from below the tail: ring L + K floor
for k, v in enumerate(views): v.save(f'view{k}.png')

# cutaway: keep the -X/-Y half, look in from +X/+Y so the servos sit inside their covers
def cut(m):
    return trimesh.intersections.slice_mesh_plane(m, plane_normal=-np.array([1, 1, 0]) / np.sqrt(2), plane_origin=[0, 0, 0])
def scene_cut():
    s = pyrender.Scene(bg_color=[1, 1, 1, 0], ambient_light=[0.22, 0.22, 0.24])
    for f, c in items:
        m = trimesh.load(f); m = cut(m) if f != 'tube003.stl' else m
        s.add(pyrender.Mesh.from_trimesh(m, material=mat(c), smooth=False))
    for m, c in ((o, (0.55, 0.57, 0.6)), (i, (0.55, 0.57, 0.6)), (sf, (0.85, 0.2, 0.2)), (sr, (0.85, 0.2, 0.2))):
        s.add(pyrender.Mesh.from_trimesh(m, material=mat(c), smooth=False))
    return s
_scene = scene
scene = scene_cut
shot(az(53, 20, 560, 35), [0, 0, 35]).save('view3.png')
scene = _scene
