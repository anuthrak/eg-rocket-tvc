# SLDP-GS-006 Cable anchor (fully printed)

A small clamp taped on top of the SLDP-GS-001 rig arm that holds the 12 V power cable (16 AWG) and the USB cable a
little above the arm and clamps them. The weight and stiffness of the cables from the desk stop here; only a short,
slack loop goes on to the rocket, so the cables stop pulling on it. No screws, nuts or metal: the clamp screws are
printed thumbscrews in printed threads. `source/render.py` draws assembled and exploded previews.

## Parts

| Item | File | Print |
|---|---|---|
| 1 | `SLDP-GS-006_1_goal_base_print.stl` | base on the bed, 4 walls, 40 % infill, no supports |
| 2 | `SLDP-GS-006_2_cap_print.stl` | plate on the bed (upside down), 4 walls, 40 % infill, no supports |
| 3 | `SLDP-GS-006_3_thumbscrew_print.stl` | knob on the bed, thread up, 6 walls or 100 % infill; **print 2** |
| 4A, 4B | `SLDP-GS-006_4a_pad_power_print.stl`, `..._4b_pad_usb_print.stl` | flat top on the bed |
| 5A, 5B | `SLDP-GS-006_5a_fit_test_goal_print.stl`, `..._5b_fit_test_cap_print.stl` | fit test, print first |

Print plates for the Bambu X1E (`source/make_plates.py`):
- `SLDP-GS-006_plate1_fit-test.3mf`: 5A, 5B and one thumbscrew (optional; it becomes a spare).
- `SLDP-GS-006_plate2_anchor.3mf`: the full anchor on its own: items 1, 2, both thumbscrews and both pads.

Each `.3mf` keeps one object per part, and there's a merged `.stl` of each plate too. PLA, 0.20 mm layers.

## Check the fit first

Slide the 5B cap slice onto the 5A goal slice along the arm direction. It should slide on with light friction and
not lift off more than about half a millimetre. Then turn the thumbscrew into both threads of 5B by hand.
- Cap too tight or too loose: change `CLR` (0.35 mm now) in `source/SLDP-GS-006_cable_anchor.py` and re-export.
- Screw too tight or too loose: change `T_CLR` (0.3 mm radial now).

## How it works

- **Goal + base (1).** A flat 24 x 24 mm base (the arm's width) taped to the arm top with double-sided tape. A stem
  flares at 45 deg up to a goal 34 mm wide with two windows: power 12 mm and USB 10 mm wide, 12 mm tall. The window
  corners have 2 mm rounds and the floor edges where the cable leaves are rounded 1.5 mm, so nothing rubs on a sharp
  edge. The cables rest about 22 mm above the arm. Each outer post has a ledge with a 45 deg underside.
- **Cap (2).** Slides on along the arm from one end until its end stop meets the goal. Hooks on its skirts run under
  the ledges, so when the screws push down on the cables the cap is held down by the ledges, not by friction. Two
  printed threads (Dia 8, 2 mm pitch) in the 8 mm thick plate, one over each window. The leading edge of the hooks is
  chamfered so it finds its way on.
- **Thumbscrew (3), x2.** Knurled Dia 14 knob, Dia 8 x 2 mm pitch thread, 16 mm long. A cross slot (1.6 wide, 10
  long, 2.5 deep) in the top of the knob takes a flathead or #2 Phillips to break it loose if it gets too tight for
  fingers. Use the driver only to break it loose, then finish by hand (a driver can strip a printed thread).
- **Pads (4).** Loose blocks that sit on the cables, held square by the window walls. A shallow groove underneath
  centres the cable, the ends are rounded, and a dimple on top locates the screw tip.

## Install

1. Clean the arm top. Tape the base on it, 60-80 mm before the outer ring.
2. Lay the power cable in the 12 mm window and the USB cable in the 10 mm window. Drop the matching pad on each.
3. Turn both thumbscrews into the cap until a couple of threads show underneath (backed off).
4. Slide the cap on along the arm until it stops.
5. Turn each knob until a gentle tug on that cable doesn't move it. No tighter: crushing the cable adds nothing.
6. Leave a slack loop from the anchor to the rocket, entering near pivot height. It should stay loose through the
   rocket's whole +/-30 deg swing.

To change a cable, back the knobs off a turn and slide the cap off; the base stays on the arm. Retighten the knobs
before each session: PLA relaxes a little under constant pressure.

## Checks (in the model)

- The cap slides on from 16 mm out to home without touching the goal; past home the end stop catches it.
- Lifted 0.3 mm the cap is still free; by 0.6 mm the hooks bear on the ledges (they hold it down).
- The thumbscrew thread mates the cap thread (zero overlap at the right phase, solid thread otherwise).
- Fully screwed in, the screw tip reaches z 26.2 mm (a 3 mm cable's pad); the pads clear the window walls.

Regenerate: `python source/SLDP-GS-006_cable_anchor.py` (parts, STEP + print STL), `python source/make_plates.py`
(plates), `python source/render.py` (previews). Needs CadQuery, trimesh, matplotlib.
