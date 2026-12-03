"""Full assembly render: SLDP-ST-008 rocket on the SLDP-GS-001 rig, GS-004 cable tower + launch clamps (closed),
GS-005 arm support, desk. Shaded isometric (matplotlib). Usage: python render_assembly.py [out_dir] [pivot_from_tail]"""
import os, sys, importlib.util, numpy as np, cadquery as cq
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
here = os.path.dirname(os.path.abspath(__file__))
def load(name, path):
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
T = load('T', os.path.join(here, 'SLDP-GS-004_cable_tower.py')); G = T.GS1
S5 = load('S5', os.path.join(here, '..', '..', 'SLDP-GS-005_arm-support', 'source', 'SLDP-GS-005_arm_support.py'))
stdir = os.path.join(here, '..', '..', 'SLDP-ST-008_rocket-body', 'source'); cwd = os.getcwd(); os.chdir(stdir)
R8 = load('R8', os.path.join(stdir, 'SLDP-ST-008_rocket_body.py')); parts, _ = R8.build(); os.chdir(cwd)
out = sys.argv[1] if len(sys.argv) > 1 else here
P = float(sys.argv[2]) if len(sys.argv) > 2 else 222.0
mv = lambda w: w.translate((0, 0, -P))
GOLD, BLUE, RED, WHITE, GREEN, DGREEN, GREY = '#c99a4b', '#9fd3dc', '#d3363a', '#eeeeea', '#2f9e75', '#1d6e52', '#3a3a3a'
rocket = [(mv(parts['A_lower_body']), BLUE, 1), (mv(parts['C1_coupler']), BLUE, 1), (mv(parts['B_avionics_bay']), BLUE, 1),
          (mv(parts['G_bay_door']), BLUE, 1), (mv(parts['C2_interstage_coupler']), GOLD, 1), (mv(parts['D_upper_body']), GOLD, 1),
          (mv(parts['E_nose_cone']), GOLD, 1)]
for k in range(4): rocket.append((mv(parts['H_grid_fin'].rotate((0, 0, 0), (0, 0, 1), 90 * k)), GOLD, 1))
rocket.append((cq.Workplane('XY').workplane(offset=R8.EXHAUST_Z - P).circle(17.5).extrude(-R8.EXHAUST_Z + 12), GREY, 1))
ca, cb = G.collar()
rig = [(ca.union(cb), RED, 1), (G.middle_ring(), RED, 1), (G.outer_ring(), RED, 1), (G.arm(), WHITE, 1), (G.base(), WHITE, 1)]
tower = [(T.lower(), GREEN, 1), (T.upper(), GREEN, 1), (T.hook_arm(), DGREEN, 1), (T.carriage(), DGREEN, 1),
         (T.arm(1), DGREEN, 1), (T.arm(-1), DGREEN, 1), (T.servo(1), GREY, 1), (T.servo(-1), GREY, 1)]
blk = [(S5.block().translate((-212, 0, G.ARM_Z[0] - S5.GAP)), '#4a90d9', 1)]
desk = [(cq.Workplane('XY').box(330, 330, 18, centered=False).translate((-550, -170, G.ARM_Z[0] - S5.GAP - 18)), '#d8d2c4', 1)]
items = rocket + rig + tower + blk + desk
def tris(wp, tol):
    v, f = wp.val().tessellate(tol, 0.35); v = np.array([(p.x, p.y, p.z) for p in v]); return v[np.array(f)]
LIGHT = np.array([0.35, -0.45, 0.82]); LIGHT /= np.linalg.norm(LIGHT)
def draw(fn, elev, azim, title, lims):
    fig = plt.figure(figsize=(11, 13), dpi=150); ax = fig.add_subplot(111, projection='3d')
    T_all, C_all = [], []
    for wp, c, a in items:
        t = tris(wp, 0.4 if wp is not desk[0][0] else 5)
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= (np.linalg.norm(n, axis=1)[:, None] + 1e-9)
        sh = 0.45 + 0.55 * np.abs(n @ LIGHT)
        col = np.clip(np.array(matplotlib.colors.to_rgb(c))[None] * sh[:, None], 0, 1)
        T_all.append(t); C_all.append(col)
    T_all = np.concatenate(T_all); C_all = np.concatenate(C_all)
    e, a_ = np.radians(elev), np.radians(azim)
    view = np.array([np.cos(e) * np.cos(a_), np.cos(e) * np.sin(a_), np.sin(e)])
    order = np.argsort(T_all.mean(1) @ view)                      # painter's sort, far first
    ax.add_collection3d(Poly3DCollection(T_all[order], facecolors=C_all[order], edgecolor='none', antialiased=False))
    (x0, x1), (y0, y1), (z0, z1) = lims
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_zlim(z0, z1); ax.set_box_aspect((x1 - x0, y1 - y0, z1 - z0))
    ax.computed_zorder = False
    ax.view_init(elev, azim); ax.set_axis_off(); ax.set_title(title, fontsize=12)
    plt.tight_layout(); plt.savefig(fn, bbox_inches='tight', facecolor='white'); plt.close(fig)
lims = ((-560, 130), (-280, 300), (-280, 440))
draw(os.path.join(out, 'SLDP-45_full_assembly_iso.png'), 22, -58, f'SLDP 45: rocket on the GS-001 rig with the GS-004 cable tower + launch clamps (pivot {P:.0f} from the tail)', lims)
draw(os.path.join(out, 'SLDP-45_full_assembly_iso_back.png'), 24, 128, 'Same assembly from the tower side', lims)
print('done')
