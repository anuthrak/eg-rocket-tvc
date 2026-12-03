"""Preview renders of SLDP-GS-006 (matplotlib, no GUI): assembled on a stub of the rig arm with both cables, and
exploded. python render.py [out_dir]"""
import os, sys, importlib.util, numpy as np, cadquery as cq
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('A', os.path.join(here, 'SLDP-GS-006_cable_anchor.py'))
A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
out = sys.argv[1] if len(sys.argv) > 1 else here

def tri(wp, tol=0.1):
    v, f = wp.val().tessellate(tol, 0.3)
    v = np.array([(p.x, p.y, p.z) for p in v]); return v[np.array(f)]

def draw(fn, items, title, elev=24, azim=-52, lims=None):
    fig = plt.figure(figsize=(8, 7)); ax = fig.add_subplot(111, projection='3d')
    T, C = [], []
    for wp, col in items:
        t = tri(wp); n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
        sh = 0.55 + 0.45 * np.clip(n @ np.array([0.3, -0.5, 0.8]), 0, 1)
        T.append(t); C.append(np.clip(np.array(matplotlib.colors.to_rgb(col))[None] * sh[:, None], 0, 1))
    T, C = np.concatenate(T), np.concatenate(C)
    e, a = np.radians(elev), np.radians(azim); view = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
    o = np.argsort(T.mean(1) @ view)
    ax.add_collection3d(Poly3DCollection(T[o], facecolors=C[o], edgecolors='none'))
    lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0); c = (lo + hi) / 2; r = (hi - lo).max() / 2
    for f, cc in zip((ax.set_xlim, ax.set_ylim, ax.set_zlim), c): f(cc - r, cc + r)
    ax.set_box_aspect((1, 1, 1)); ax.view_init(elev, azim); ax.set_axis_off(); ax.set_title(title, fontsize=11)
    plt.tight_layout(); plt.savefig(fn, dpi=130, bbox_inches='tight', facecolor='white'); plt.close(fig)

TEAL, AMBER, GREY, DARK, USB = '#5DCAA5', '#EF9F27', '#D3D1C7', '#2C2C2A', '#888780'
arm = A.box(-40, 40, -12, 12, -30, 0)
def cable(k, dia, x0=-40, x1=40):
    return cq.Workplane('YZ', origin=(x0, 0, 0)).center(A.YC[k], A.Z_WIN + dia / 2).circle(dia / 2).extrude(x1 - x0)
pads = [(A.pad(A.W_PWR).translate((0, A.YC['power'], A.Z_WIN + 6 - A.GROOVE_D)), AMBER),
        (A.pad(A.W_USB).translate((0, A.YC['usb'], A.Z_WIN + 4 - A.GROOVE_D)), AMBER)]
screws = [(A.installed_screw(A.YC['power'], A.Z_WIN + 6 - A.GROOVE_D + A.PAD_H), AMBER),
          (A.installed_screw(A.YC['usb'], A.Z_WIN + 4 - A.GROOVE_D + A.PAD_H), AMBER)]
draw(os.path.join(out, 'SLDP-GS-006_assembled.png'),
     [(arm, GREY), (A.goal_base(), TEAL), (A.cap(), TEAL), (cable('power', 6.0), DARK), (cable('usb', 4.0), USB)] + pads + screws,
     'SLDP-GS-006 cable anchor on the rig arm (power 6 mm, USB 4 mm)')
up = lambda items, dz: [(w.translate((0, 0, dz)), c) for w, c in items]
draw(os.path.join(out, 'SLDP-GS-006_exploded.png'),
     [(arm, GREY), (A.goal_base(), TEAL), (A.cap().translate((-30, 0, 18)), TEAL)] + up(pads, 9) +
     [(w.translate((-30, 0, 40)), c) for w, c in screws],
     'Exploded: cap slides on along the arm (+x), pads drop in, thumbscrews from the top', elev=20, azim=-60)
print('renders written to', out)
