import os, sys; os.environ['PYOPENGL_PLATFORM'] = 'egl'
import numpy as np, trimesh, pyrender
from PIL import Image, ImageOps, ImageDraw, ImageFont
from servos import assemble_servos
G = 37.0
def mat(rgb): return pyrender.MetallicRoughnessMaterial(baseColorFactor=list(rgb) + [1.0], roughnessFactor=0.55, metallicFactor=0.0, doubleSided=True)
BODY, COVER, DUMMY, DARK, GIM, SERVO = (0.84, 0.85, 0.88), (0.16, 0.45, 0.85), (0.16, 0.45, 0.85), (0.25, 0.26, 0.29), (0.55, 0.57, 0.6), (0.85, 0.2, 0.2)
o, i, t, sf, sr = assemble_servos(0, 0)
for m in (o, i, sf, sr): m.apply_translation((0, 0, G))
def cut(m): return trimesh.intersections.slice_mesh_plane(m, plane_normal=-np.array([1, 1, 0]) / np.sqrt(2), plane_origin=[0, 0, 0])
def scene(dummies, cutaway=False):
    s = pyrender.Scene(bg_color=[1, 1, 1, 0], ambient_light=[0.22, 0.22, 0.24])
    items = [('A_lower_body_revG_conformal.stl', BODY), ('J_window_cover_conformal.stl', COVER), ('K_notch_cover_conformal.stl', COVER), ('tube003.stl', DARK)]
    if dummies: items += [('J_dummy_fairing_+X.stl', DUMMY), ('K_dummy_fairing_+Y.stl', DUMMY)]
    for f, c in items:
        m = trimesh.load(f)
        if cutaway and f != 'tube003.stl':
            m = cut(m)
            if len(m.faces) == 0: continue
        s.add(pyrender.Mesh.from_trimesh(m, material=mat(c), smooth=False))
    for m, c in ((o, GIM), (i, GIM), (sf, SERVO if cutaway else (0.12, 0.12, 0.14)), (sr, SERVO if cutaway else (0.12, 0.12, 0.14))):
        s.add(pyrender.Mesh.from_trimesh(m, material=mat(c), smooth=False))
    return s
def look(eye, target):
    eye, target = np.array(eye, float), np.array(target, float); f = target - eye; f /= np.linalg.norm(f); up = np.array([0, 0, 1.0])
    r = np.cross(f, up); r /= np.linalg.norm(r); u = np.cross(r, f); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = r, u, -f, eye; return M
def az(deg, el, dist, tz):
    a, e = np.radians(deg), np.radians(el); return [dist * np.cos(e) * np.cos(a), dist * np.cos(e) * np.sin(a), tz + dist * np.sin(e)]
def shot(s, eye, target, W=900, H=1100):
    dist = np.linalg.norm(np.subtract(eye, target))
    s.add(pyrender.PerspectiveCamera(yfov=np.radians(24), aspectRatio=W / H, znear=max(20.0, dist - 250), zfar=dist + 400), pose=look(eye, target))
    for d, k in (((1, 1, 2), 1.6), ((-1, -0.3, 0.6), 0.9), ((0.2, -1, -0.5), 0.6)):
        s.add(pyrender.DirectionalLight(color=np.ones(3), intensity=k), pose=look(np.array(target) + np.array(d) * 300, target))
    s.add(pyrender.DirectionalLight(color=np.ones(3), intensity=1.1), pose=look(eye, target))
    r = pyrender.OffscreenRenderer(W, H); img, _ = r.render(s, flags=pyrender.RenderFlags.RGBA); r.delete()
    im = Image.fromarray(img, 'RGBA'); bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im); return bg.convert('RGB')
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def crop(im, pad=40):
    bb = ImageOps.invert(im.convert('L')).point(lambda v: 255 if v > 8 else 0).getbbox()
    return im.crop((max(bb[0] - pad, 0), max(bb[1] - pad, 0), min(bb[2] + pad, im.width), min(bb[3] + pad, im.height)))
def compose(ims, caps, title, sub, out, H=980):
    ims = [crop(x) for x in ims]; ims = [x.resize((int(x.width * H / x.height), H)) for x in ims]
    top, bot, gap = 120, 70, 30; W = sum(x.width for x in ims) + gap * (len(ims) + 1)
    c = Image.new('RGB', (W, H + top + bot), 'white'); d = ImageDraw.Draw(c)
    d.text((gap, 28), title, font=ImageFont.truetype(FB, 34), fill=(25, 25, 30)); d.text((gap, 74), sub, font=ImageFont.truetype(F, 22), fill=(90, 90, 100))
    x = gap
    for im, cap in zip(ims, caps):
        c.paste(im, (x, top)); f = ImageFont.truetype(F, 24); w = d.textlength(cap, font=f)
        d.text((x + (im.width - w) / 2, top + H + 18), cap, font=f, fill=(40, 40, 50)); x += im.width + gap
    c.save(out); print(out, c.size)
for dummies, tag in ((False, 'without'), (True, 'with')):
    ims = [shot(scene(dummies), az(233, 14, 820, 78), [0, 0, 78]), shot(scene(dummies), az(53, 14, 820, 78), [0, 0, 78]),
           shot(scene(dummies, True), az(53, 20, 560, 35), [0, 0, 35]), shot(scene(dummies), az(250, -42, 560, 0), [0, 0, 10])]
    caps = ['−X / −Y side', '+X / +Y side', 'Cutaway: servos inside the covers', 'From below the tail']
    if dummies:
        title = 'Part A Rev G (concept): conformal covers WITH matching fairings on +X and +Y'
        sub = 'Blue: covers J (−X) and K (−Y) + matching dummy fairings at +X (6°) and +Y (100°): four fairings 90° apart, mass balanced   Red: servos'
    else:
        title = 'Part A Rev G (concept): conformal covers, WITHOUT matching fairings'
        sub = 'Blue: cover J (−X window, 2.5 g, ≤ 8.4 mm proud) and K (−Y notch + pocket below the tail, 5.3 g, ≤ 13.0 mm proud), 0.8 mm walls   Red: servos'
    compose(ims, caps, title, sub, f'SLDP-ST-008_partA-revG_conformal_{tag}-fairings.png')
