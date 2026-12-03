"""SLDP-GS-006: lay the print STLs out on Bambu X1E plates. Run SLDP-GS-006_cable_anchor.py first.

  Plate 1  fit test, print FIRST: the goal and cap slices (5A, 5B) and one thumbscrew. Slide the cap slice on, turn
           the screw in both holes. If it is too tight or loose, change CLR / T_CLR in the model and re-export.
  Plate 2  the full anchor on its own: goal + base (1), cap (2), both thumbscrews (3), both pads (4A, 4B).
           The fit test's thumbscrew is a spare.

Writes SLDP-GS-006_plateN_<name>.3mf (one object per part) and .stl (merged) next to the part STLs.
"""
import os, sys, trimesh
here = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(here, '..')
sys.path.insert(0, os.path.join(here, '..', '..', 'SLDP-GS-004_cable-tower', 'source'))
from make_plates import write_3mf                                          # same minimal 3MF writer as GS-004

GAP = 8.0
PLATES = {
    'plate1_fit-test': ['5a_fit_test_goal', '5b_fit_test_cap', '3_thumbscrew'],
    'plate2_anchor': ['1_goal_base', '2_cap', '3_thumbscrew', '3_thumbscrew', '4a_pad_power', '4b_pad_usb'],
}

if __name__ == '__main__':
    for name, stems in PLATES.items():
        x, meshes = 20.0, []
        for st in stems:                                                   # one row, centred on the 256 bed
            m = trimesh.load(os.path.join(out, f'SLDP-GS-006_{st}_print.stl')); m.apply_translation(-m.bounds[0])
            m.apply_translation((x, 128.0 - m.extents[1] / 2, 0)); x += m.extents[0] + GAP
            meshes.append((f'SLDP-GS-006_{st}', m))
        assert x - GAP <= 236, f'{name} too wide: {x:.0f}'
        base = os.path.join(out, f'SLDP-GS-006_{name}')
        write_3mf(base + '.3mf', meshes)
        trimesh.util.concatenate([m for _, m in meshes]).export(base + '.stl')
        print(f'{name}: {len(meshes)} parts, {sum(m.volume for _, m in meshes) / 1000:.1f} cm3, row {x - GAP - 20:.0f} mm long')
