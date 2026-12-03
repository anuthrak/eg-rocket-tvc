# SLDP-GS-004 Cable tower (Rev B)

A lattice mast centred on the SLDP-GS-001 desk rig that carries the 12 V supply cable from above, so the heavy cable
never touches the rig's moving parts or the rocket.

**Rev B** (2026-11-30):
- The **hook arm plugs into the mast** at the **nose band** (the bottom of the nose cone, 515 mm from the tail =
  z 293 above a 222 pivot) instead of sitting on top. The mast keeps its full height (top slab 440 mm above the desk).
  A solid hook band in the upper mast (z 287-309) has a socket in the back and both side faces: the arm's tongue slides
  into one, and its flange is held to the band face by 2 x M3 x 12 driven from outside.
- The supply cable runs **down inside the mast** instead of over the top and down the back clips: U-saddle on the hook
  (zip tie) -> along the arm -> the slot above the socket -> plug first down the Dia 16 bore in the band -> down the
  lattice and through the hollow joint -> out through the back bay just above the adapter sleeve. The back clips are gone.
- The launch clamps are a **removable module**: the carriage is two halves (4A front with the servo shelf, 4B back)
  clamped on the mast below the hook band by 2 x M3 x 16 + nuts. Undo the 2 screws and the carriage, servos and arms
  come off as one unit, at any time, without taking the mast apart.

From the adapter only a soft 22 AWG silicone pair (slack loop at pivot height) goes to the rocket. 22 AWG is good for
throttle up to 70 %.

Item 1 is a saddle that sits on top of the GS-001 base (item 6) and arm (item 5): legs in both clamp gaps (on the
ledges), pads on the base shoulders beside the arm, a bridge over the arm whose two blind pockets drop over the
protruding arm screws (they locate it), and a back wall against the base end. Fix it with double-sided tape on the
shoulder and ledge pads, and/or 4 x M3 x 16 self-tapping through the leg counterbores into Dia 2.5 x 10 pilots drilled
in the base spine. It is symmetric (no left/right versions), and the tower's weight on the back of the base counters
the rocket's overhang. The GS-001 C-clamps are not used with it (double-sided tape plus the GS-005 arm support held
the prototype). Print `SLDP-GS-004_1_saddle_fit_test_print.stl` (bottom 45 mm) first and check the fit on the base.

## Parts

| Item | File | Print |
|---|---|---|
| 1 | `SLDP-GS-004_1_saddle_lower_mast_print.stl` | upright, saddle on the bed, 15-20 % infill, no supports |
| 2 | `SLDP-GS-004_2_upper_mast_print.stl` | as exported (top slab on the bed, socket up), no supports |
| 3 | `SLDP-GS-004_3_hook_arm_print.stl` | flat, arm underside on the bed, 40 % infill |
| 4A | `SLDP-GS-004_4a_clamp_carriage_front_print.stl` | shelf on the bed, 30 % infill, no supports |
| 4B | `SLDP-GS-004_4b_clamp_carriage_back_print.stl` | collar end on the bed, 30 % infill, no supports |
| 5, 6 | `SLDP-GS-004_5_clamp_arm_pos_y_print.stl`, `..._6_clamp_arm_neg_y_...` | arm top on the bed, 40 % infill |

Drawing: `SLDP-GS-004_cable-tower.pdf` (4 sheets, `source/SLDP-GS-004_cable_tower_drawing.py`).

## Hook arm (item 3)

Slide the tongue (22 x 9, 10 long) into the band socket on the back (or either side), flange flat on the band face,
and drive 2 x M3 x 12 through the flange into the band pilots. There is no socket on the rocket side (+x). Lay the
supply cable in the U-saddle (zip tie through the tie slot), along the arm and into the slot, then feed the plug down
the bore.

## Launch clamps (items 4-6, removable module)

Two MG90S servos in the carriage swing two arms whose cradles wrap the body 80-165 deg (1.5 mm foam pad). Closed:
they hold the rocket upright; open: turned 100 deg outward, clear of the rocket's whole +/-30 deg swing
(>= 16.6 mm, 19 at pivot 222). Grip on a clean body zone, 445-530 mm from the tail: collar top at z 203-286, below
the hook band.

The carriage clamps on anywhere below the band: put 4A and 4B round the mast, drop an M3 nut in each 4B trap, and
tighten the 2 x M3 x 16 through the side ears until the 1 mm split closes. To take the clamps off for a TVC-only run,
undo the 2 screws and lift the module away; give the servo leads an inline plug so they unplug with it. The arm servos
run from their own Nano and their own 5 V USB charger (common ground), never from the ESC's BEC.

Hardware: 4 x M3 x 16 (saddle to base, optional), 2 x M3 x 12 (mast joint, from the sides into the spigot pilots),
2 x M3 x 12 (hook flange), 2 x M3 x 16 + 2 x M3 nut (carriage halves), 4 x M2 x 8 (servo tabs), zip ties.

## Rules

- The hook arm goes in the back or a side socket, **never toward the rocket (+x)**.
- The saddle clears the base by 0.3 mm all round (0.6 at the base ends): check with the fit-test print first.
- The adapter sleeve (13.8 x 14.8 mm inside) is sized from the adapter's listing: check it against the real part.
- The cable bore is Dia 16: check the supply cable's male barrel plug passes before printing item 2.

## Clearance

`source/sweep_check.py` sweeps a conservative rocket envelope (body, grid fins + flaps as a full ring, ogive nose)
through the GS-001 stops (+/-29.75 deg on both axes) at pivot heights 200-270 mm: mast >= 29.5 mm (29.5 at pivot
200, 40.5 at 222, 52.9 at 247, 64.3 at 270, as Rev A); hook arm in any socket >= 31.6 (40.6 at 222); clamps open
>= 16.6 (19.0 at 222); clamps closed 1.5 off the body (foam pad).

Regenerate: `python source/SLDP-GS-004_cable_tower.py` (CadQuery), clearance `python source/sweep_check.py`,
drawing `python source/SLDP-GS-004_cable_tower_drawing.py`, previews `python source/render.py`.
