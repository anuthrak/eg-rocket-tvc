# SLDP-GS-001 Desk rig (Rev D)

**Rev D (2026-12-02): ball-bearing pivots.** Each of the 4 pivots keeps the Rev C screw-in layout (M3 x 12 threads into the
outer part from outside, its tip is the axle), but the tip now runs in the bore of a **683ZZ bearing (3 x 7 x 3)** pressed
into the inner part, instead of turning in a plain printed hole. The inner race stays still on the screw; the outer race
turns with the moving part, so all the motion is rolling. Expected pivot friction ~10-25x lower than Rev C (estimate:
measure it, see the plan doc).

| What | Rev D change |
|---|---|
| Item 1 collar | 683ZZ pocket Ø7.0 x 3 in the outer face of each post (+ floor relief Ø5.2 x 0.4, Ø3.4 thru) |
| Item 3 middle ring | 683ZZ pocket in each outer boss; ring and bosses 1.5 lower at the bottom (3 mm wall under the bearing) |
| Item 13 (new, purchased) | 4x 683ZZ, metal shields (ZZ). Not 2RS |
| Item 14 (new, printed) | 4x spacer ring Ø4.4 / Ø3.3 x 0.85 between the outer part and the bearing inner race (axial play 0.15 per pivot) |
| Item 0B (new, printed) | pocket-fit coupon: Ø6.9 / 7.0 / 7.1 pockets. Print it first; set `BRG_FIT` from it |
| Items 2, 4, 5, 6 | unchanged (Rev C) |

Clearance (`source/sweep_revd.py`, same method as `sweep_check.py`): rocket + collar to items 4/5/6 6.5 mm minimum through
±29° at pivot 200-270 (as Rev C); rocket to the lowered item 3 10.7 mm; bearing faces 1.0 mm from the opposite part (the
spacer takes 0.85); stops still engage at 29.75° on all 4 pivots.

**Rev D print list:** 0B coupon (~10 min, on its side) → item 1 collar → item 3 middle ring → 6x item 14 (0.15 mm layers
if you can). Reuse items 2, 4, 5, 6 and the 5x M3 x 12.

**Rev D assembly (each pivot the same, inside out):** press item 13 into the inner part on its outer race, flush → a dab of
grease, item 14 on the bearing's inner race → bring the outer part up, holes in line → drive item 7 from outside through
the outer part and item 14 into the bearing bore, head down in the counterbore → swing to both stops: free, no rattle.
Order on the rig: bearings into items 1 and 3 → item 1 on the body (loose) → item 3 over it (inner axis) → item 4 (outer
axis) → item 2. Drawing sheets 4 (details) and 5 (exploded).

New files: `SLDP-GS-001_desk_rig.pdf` (5 sheets), `SLDP-GS-001_desk_rig_revD_assembly.step`,
`SLDP-GS-001_0B-bearing-pocket-coupon*`, `SLDP-GS-001_14-spacer-ring*`, `SLDP-GS-001_revD_exploded_render.png`;
regenerated `SLDP-GS-001_1-collar*` and `SLDP-GS-001_3-middle-ring*`.

---

## Rev C (2026-11-22), still valid except where Rev D says otherwise

A 2-axis gimbal that holds the rocket at its CG on the edge of a desk, so the TVC can be tested with the EDF running.
The rocket can tilt ±30° in any direction (hard stops) but cannot roll.

**Rev C (2026-11-22)** replaces the 2 collar halves + 2 pivot tabs with **one hinged collar that clamps the body and
slides**. The pivot height on the rocket is adjustable with the rocket on the rig, and all 4 pivots are now screws
from outside: no nuts, nothing to reach inside the rocket, nothing that can be over-tightened onto the pivot.

## Files

| File | What it is |
|---|---|
| `SLDP-GS-001_desk_rig.pdf` | Drawing, 3 sheets: 1 elevation + notes + parts list, 2 item 1 collar (views, hinge section), 3 pivot sections, knob, cable features, height scale, balancing |
| `SLDP-GS-001_desk_rig_assembly.step` | All printed parts + simplified screws in place, one file. Rocket coordinates: Z up, 0 at the rocket tail, pivot at Z 247 (nominal) |
| `SLDP-GS-001_desk_rig_with_rocket.step` | The rig on the rocket (body parts, door, 4 grid fins, avionics sled), same coordinates. The TVC mount is not included (mesh only) |
| `SLDP-GS-001_<item>.step` | Each part on its own, for editing in Fusion |
| `SLDP-GS-001_<item>_print.stl` | Each part already laid flat for printing. Load straight into the slicer |
| `source/` | Python that generates the model, the drawing, the STEP files and the clearance sweep (CadQuery) |

Rev B leftovers that are **no longer used**: `SLDP-GS-001_1-collar-half_x2*` and `SLDP-GS-001_2-pivot-tab_x2*`
(Rev B is kept in the `releases/` batch). Items 5 (arm) and 6 (base) are unchanged: keep the ones you have.

## Print list and order (PLA, no supports, 3 walls, 15-20% infill, 0.20 mm)

Times are rough Bambu (P1S/X1C) estimates, so check the slicer; if one goes over 2 h, use the 0.28 mm draft profile.

| Session | Part | Print file | ~Mass | ~Time |
|---|---|---|---|---|
| 0 | Hinge test coupon (checks the print-in-place clearance on your printer) | `0-hinge-test-coupon_print.stl` | 3 g | 10 min |
| 1 | Collar (item 1) + clamp knob (item 2), one plate | `1-collar_print.stl`, `2-clamp-knob_print.stl` | 30 g | 1.3-1.7 h |
| 2 | Middle ring (item 3) | `3-middle-ring_print.stl` | 30 g | 1-1.2 h |
| 3 | Outer ring + arm stub + tether clip + jack saddle (item 4) | `4-outer-ring_print.stl` | 55 g | 1.5-1.9 h |
| – | Arm (5), base (6) | unchanged from Rev B | – | – |

Print the coupon first. When it comes off the bed, flex it a few times: it should swing freely. If it is fused,
print the collar anyway and use the fallback in the collar notes (drill the pin Ø3.0, M3 × 12 as the pin).

## Hardware (all M3, no nuts or washers needed for the new parts)

| Item | Part | Qty | Where |
|---|---|---|---|
| 7 | M3 × 12 screw | 5 | 4 pivot axles + 1 clamp. Each cuts its own thread in a printed Ø2.5 pilot |
| 8 | M3 × 16 screw + nut | 4 | arm flange to outer ring stub (as Rev B) |
| 9 | M3 × 40 screw + nut | 2 | arm to base (as Rev B) |
| 10 | M3 × 8 / × 10 + washers, coins | as needed | side-balance weights |
| 11 | DC barrel-jack pigtail 5.5 × 2.1 female (check: 5.5 × 2.5 looks the same) + ~30 cm silicone pair 16-18 AWG + male XT60 | 1 | power across the pivots |
| 12 | C-clamp, 50 mm+ opening | 2 | base to desk |

The stock M3 × 6 stay in all the rocket joint holes: nothing screws into the rocket any more.

## Assembly

1. Bolt the **arm (5)** onto the **base (6)** and the **outer ring (4)** onto the arm, as Rev B. Clamp the base to
   the desk with 2 C-clamps (arm about 220 mm past the edge).
2. Press the **knob (2)** onto the head of one M3 × 12.
3. Open the **collar (1)** on its hinge, close it round the body below the door (posts at 0°/180°, the TVC
   screw side), and start the clamp screw through the Ø3.4 lug into the pilot. Leave it loose enough to slide.
4. Lower the **middle ring (3)** over the rocket so its inner bosses sit beside the posts (stop pegs in the
   slots). Screw an M3 × 12 into each inner boss **from outside** until the head bottoms in its counterbore: the
   tip goes into the post's Ø3.4 hole and is the axle.
5. Hang the middle ring in the **outer ring (4)** the same way: 2 × M3 × 12 from outside into the outer ring,
   tips into the middle ring's outer bosses.
6. A drop of light oil on each screw tip. Swing each axis to the ±30° stops: no rubbing, no tight spots.

The screws only clamp the part they thread into, so tighten them down fully: they cannot pinch the pivot.

## Balancing (EDF, ESC and wiring in, cable routed as below)

1. **Find the CG.** Hold the rocket, loosen the knob about one turn, slide the rocket through the collar, and
   retighten. Repeat until the rocket stays wherever you leave it on both axes. The pivot is then on the CG.
2. **Read the scale.** The 1 mm ticks on the +x post (+y face) give the pivot height from the tail where the A|B
   seam lines up (200 at the pivot line, long ticks every 10). Note it on the run sheet.
3. **Side lean** (the EDF hangs slightly off-axis): add M3 screws + washers in the post pilots (lean along x) or the
   4 band bosses (lean along y) until it no longer leans. Then repeat step 1.
4. **Nose-heavy trim:** slide another 3-5 mm so the pivot sits just below the CG. Released at 10° it should fall
   away slowly (inverted pendulum). If it swings back to vertical by itself it is tail-heavy and hides the
   controller.
5. The AA ballast is no longer needed: the collar moves the pivot to the CG instead of moving the CG to the pivot.

Usable pivot heights: **200-270 mm from the tail** (the real CG without ballast is about 222). Above about 271 the grid
fins reach the outer ring at ±29° on both axes.

## Cable

The thick 12 V supply cable must not reach the rocket:

supply → barrel-jack pigtail (11) zip-tied in the **jack saddle** on the outer ring → soft silicone pair through
the **tether clip** next to the +y pivot → a **slack loop** → zip-tie in the **+x post slot** (at the inner pivot)
→ taped flat to the body → into the door → XT60. Check it with the Stability test (IT-3): with and without the
cable connected it should give the same result.

## Checks before every power-up

- C-clamps tight, knob tight, nothing loose on the pivots.
- Free swing to ±30° on both axes, no rubbing.
- Floor under the exhaust clear, kill switch in reach.
- The ±30° stops are emergency limits only. Repeated hard hits can snap the printed Ø4 pegs: add a bit of foam tape
  in the slots.

## Numbers (from `source/sweep_check.py`, both TVC builds: long tube, and short tube + TVC-004 nozzle)

- Pivot nominal 247 mm above the tail, usable 200-270. The collar band clamps between z 133 and 221 from the tail.
- Through ±29° on both axes, pivot 200-270: rocket + collar to the outer ring/arm/base 6.5 mm minimum (it drops to 3.8 at 273).
  The only closer contacts are the stop pegs in their slots (0.5 mm running clearance, as Rev B).
- Stops engage at 29.75° on all 4 pivots.
- Rocket to the desk edge at full tilt toward the desk: 66 mm at pivot 247 (long tube), 50 mm with the TVC-004
  nozzle; less at higher pivot settings. This is the same arm and reach as Rev B.
- Pivot friction: screw tip turning in a plain Ø3.4 hole, nothing clamped; expect under 1 N·mm (Rev B 2-4 N·mm).
  Ball bearings (MR63) would need a small redesign of the bosses.
- Load ~7 N at 230 mm out: arm bending stress ~0.5 MPa (PLA ~20-40 MPa), sag ~0.5 mm.
