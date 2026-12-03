# Part A concept scripts (Dec 2, concept level: not released, not checked against a print)

They were run in one scratch folder, so they expect these files **next to them** (copy them in first):

| File | From |
|---|---|
| `body.py` | `cad/SLDP-ST-008_rocket-body/source/SLDP-ST-008_rocket_body.py` |
| `servos.py`, `asm.py`, `inner.stl`, `outer.stl`, `tube.stl` | `releases/batch-003_2026-11-23/SLDP-TVC-002_tvc-mount/source/` |

Needs `cadquery`, `trimesh`, `numpy`, `scipy`, `shapely`, `rtree`, `python-fcl`; renders need `pyrender` with EGL
(`PYOPENGL_PLATFORM=egl`).

| Script | Makes |
|---|---|
| `sweep_env.py` | radius / z / angle envelope of each servo and gimbal part outside the bore over ±10° on both axes |
| `protrude.py` | the same, split into servo body vs horn (the table in the brief §6); horn-hole variants |
| `free.py`, `lip.py` | free space round the tube mouth (for the duct) |
| `revg.py` | Part A with 12 × 56 vents + box covers J/K + tail skirt/ring L (`render.py`, `compose.py` render it) |
| `conformal.py` | conformal covers J/K from the sweep (0.8 mm skin, domes) + dummy fairings at +X/+Y; Part A with the longer vents (`render_conf.py`) |
| `duct.py` | Part A + internal intake duct M (`clash.py` checks it against the sweep; `render_duct.py`, `section_duct.py`, `compose_duct.py`) |

Mass figures they print are solid PLA (1.24 g/cm³) of the modelled shell.
