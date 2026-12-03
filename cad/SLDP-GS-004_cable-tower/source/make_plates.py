"""SLDP-GS-004: lay the print STLs out on Bambu X1E build plates (256 x 256 x 256 mm) so the tower prints in 2 jobs.

  Plate 1  small parts, print FIRST: clamp arms 5 + 6, carriage halves 4A + 4B, hook arm 3, saddle fit test.
           The fit test tells you whether the saddle fits the GS-001 base before the long plate 2.
  Plate 2  the two masts: item 1 (saddle + lower mast, 250 tall) and item 2 (upper mast).

Run SLDP-GS-004_cable_tower.py first (it writes the *_print.stl files this reads). Writes, next to them:
  SLDP-GS-004_plateN_<name>.3mf   one object per part, already placed (Bambu Studio keeps them as separate objects,
                                  so you can set infill per part)
  SLDP-GS-004_plateN_<name>.stl   the same plate merged into one mesh (any slicer)
  SLDP-GS-004_plateN_<name>.png   top view of the plate for checking
"""
import os, numpy as np, trimesh
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

here = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(here, '..')
BED = 256.0
MARGIN, GAP = 5.0, 6.0

# (part file stem, x, y) = lower-left corner of the part's footprint on the bed, mm
PLATES = {
    'plate1_small-parts': [
        ('5_clamp_arm_pos_y', MARGIN, MARGIN),
        ('6_clamp_arm_neg_y', MARGIN, MARGIN + 36.2 + GAP),
        ('4a_clamp_carriage_front', MARGIN, MARGIN + 2 * (36.2 + GAP)),
        ('1_saddle_fit_test', MARGIN + 58.0 + GAP, MARGIN + 2 * (36.2 + GAP)),
        ('3_hook_arm', MARGIN + 58.0 + 90.0 + 2 * GAP, MARGIN + 2 * (36.2 + GAP)),
        ('4b_clamp_carriage_back', MARGIN + 58.0 + 90.0 + 2 * GAP, MARGIN + 2 * (36.2 + GAP) + 36.0 + GAP),
    ],
    'plate2_masts': [                                     # tall parts: centred, well apart
        ('1_saddle_lower_mast', 50.0, (BED - 82.6) / 2),
        ('2_upper_mast', 50.0 + 90.0 + 30.0, (BED - 40.0) / 2),
    ],
}
SETTINGS = {
    'plate1_small-parts': 'PLA, 0.20 mm, 4 walls, 40 % infill (30 % is enough for 4A / 4B and the fit test), no supports',
    'plate2_masts': 'PLA, 0.20 mm, 4 walls, 15-20 % infill, no supports; brim recommended on item 2 (205 tall on a 40 mm square)',
}

def write_3mf(path, named_meshes):
    """Minimal 3MF (core spec): one object per mesh, already in place (identity transforms), units mm."""
    import zipfile
    objs, items = [], []
    for i, (name, m) in enumerate(named_meshes, 1):
        v = ''.join(f'<vertex x="{a:.4f}" y="{b:.4f}" z="{c:.4f}"/>' for a, b, c in m.vertices)
        t = ''.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
        objs.append(f'<object id="{i}" name="{name}" type="model"><mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh></object>')
        items.append(f'<item objectid="{i}"/>')
    model = ('<?xml version="1.0" encoding="UTF-8"?>'
             '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
             f'<resources>{"".join(objs)}</resources><build>{"".join(items)}</build></model>')
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                   '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                   '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels', '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model', model)

def part(stem):
    m = trimesh.load(os.path.join(out, f'SLDP-GS-004_{stem}_print.stl'))
    m.apply_translation(-m.bounds[0])                     # footprint corner at the origin, sitting on z = 0
    return m

if __name__ == '__main__':
    for name, items in PLATES.items():
        meshes, boxes = [], []
        for stem, x, y in items:
            m = part(stem); m.apply_translation((x, y, 0))
            lo, hi = m.bounds
            assert lo[0] >= MARGIN - 1e-6 and lo[1] >= MARGIN - 1e-6 and hi[0] <= BED - MARGIN and hi[1] <= BED - MARGIN, f'{stem} off the bed: {lo} {hi}'
            assert hi[2] <= BED, f'{stem} too tall: {hi[2]:.1f}'
            meshes.append((stem, m)); boxes.append((stem, lo, hi))
        for i in range(len(boxes)):                           # footprints must not touch (GAP apart at least)
            for j in range(i + 1, len(boxes)):
                (a, la, ha), (b, lb, hb) = boxes[i], boxes[j]
                sep = max(lb[0] - ha[0], la[0] - hb[0], lb[1] - ha[1], la[1] - hb[1])
                assert sep >= GAP - 0.2, f'{a} and {b} only {sep:.1f} mm apart'
        base = os.path.join(out, f'SLDP-GS-004_{name}')
        write_3mf(base + '.3mf', [(f'SLDP-GS-004_{stem}', m) for stem, m in meshes])
        trimesh.util.concatenate([m for _, m in meshes]).export(base + '.stl')
        # top view
        fig, ax = plt.subplots(figsize=(6, 6))
        ax.add_patch(Rectangle((0, 0), BED, BED, fill=False, lw=1.5))
        for stem, m in meshes:
            ax.triplot(m.vertices[:, 0], m.vertices[:, 1], m.faces, lw=0.15, color='0.4')
            lo, hi = m.bounds
            ax.text((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, f'{stem.split("_")[0].upper()}\n{hi[2]:.0f} tall', ha='center', va='center', fontsize=8,
                    bbox=dict(fc='white', ec='none', alpha=0.8))
        ax.set_xlim(-5, BED + 5); ax.set_ylim(-5, BED + 5); ax.set_aspect('equal')
        ax.set_title(f'SLDP-GS-004 {name} (X1E 256 x 256)\n{SETTINGS[name]}', fontsize=8)
        fig.savefig(base + '.png', dpi=130, bbox_inches='tight'); plt.close(fig)
        vol = sum(m.volume for _, m in meshes) / 1000
        print(f'{name}: {len(meshes)} parts, {vol:.0f} cm3 solid, tallest {max(m.bounds[1][2] for _, m in meshes):.0f} mm -> {os.path.basename(base)}.3mf / .stl / .png')
