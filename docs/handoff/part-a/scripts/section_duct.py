import numpy as np, trimesh, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
from render_duct import parts
def sec(ax, m, col, ec='#33363d', lw=0.5, normal=(0, 1, 0)):
    p = m.section(list(normal), [0, 0, 0])
    if p is None: return
    p2, T = p.to_2D(normal=list(normal))
    for poly in p2.polygons_full:
        for ring, c in [(poly.exterior, col)] + [(h, 'white') for h in poly.interiors]:
            xy = np.array(ring.coords); w = trimesh.transform_points(np.c_[xy, np.zeros(len(xy))], T)
            ax.fill(w[:, 0], w[:, 2], color=c, ec=ec, lw=lw)
fig, axs = plt.subplots(1, 2, figsize=(15, 9))
for ax, (ay, ax_), ttl in zip(axs, ((0, 0), (10, 0)), ('Gimbal at neutral', 'Gimbal at 10° (axis Y): gap to the lip stays ~1.6 mm')):
    sec(ax, trimesh.load('A_lower_body_revG_duct.stl'), '#d6d8de')
    sec(ax, trimesh.load('M_intake_duct.stl'), '#f0a04b')
    for m, c in parts(ay, ax_):
        sec(ax, m, {(0.25, 0.26, 0.29): '#5b5f68', (0.55, 0.57, 0.6): '#a9adb5', (0.85, 0.2, 0.2): '#e06666'}[c])
    a = dict(arrowstyle='-|>', mutation_scale=16, lw=2.2, color='#2a6fdb')
    for s in (1, -1):
        ax.add_patch(FancyArrowPatch((s * 70, 138), (s * 30, 138), **a))
        ax.add_patch(FancyArrowPatch((s * 26, 132), (s * 11, 62), **a))
    ax.add_patch(FancyArrowPatch((0, 62), (0, 0), **a))
    ax.text(72, 146, 'vents', color='#2a6fdb', fontsize=10); ax.text(-100, 146, 'vents', color='#2a6fdb', fontsize=10)
    ax.text(-150, 72, 'bay: −X window and\n−Y notch stay open,\nno covers', fontsize=9.5, color='#444')
    ax.annotate('duct M (orange)', xy=(28, 95), xytext=(48, 104), fontsize=10, arrowprops=dict(arrowstyle='-', lw=0.6))
    ax.annotate('spherical lip, R24 about\nthe gimbal point', xy=(-17, 54), xytext=(-150, 22), fontsize=9.5, arrowprops=dict(arrowstyle='-', lw=0.6))
    ax.annotate('tube mouth z 51', xy=(14, 51), xytext=(44, 40), fontsize=9.5, arrowprops=dict(arrowstyle='-', lw=0.6))
    ax.plot(0, 37, '+', color='k', ms=10); ax.annotate('gimbal point', xy=(0, 37), xytext=(-150, 0), fontsize=9.5, arrowprops=dict(arrowstyle='-', lw=0.6))
    ax.set_xlim(-150, 110); ax.set_ylim(-60, 205); ax.set_aspect('equal'); ax.axis('off'); ax.set_title(ttl, fontsize=12)
fig.suptitle('Duct variant, section through the X–Z plane: the fan breathes only through the vents', fontsize=14, fontweight='bold', y=0.97)
plt.savefig('d_section.png', dpi=110, bbox_inches='tight'); print('ok')
