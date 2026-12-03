# SLDP 45 · Part A redesign brief (weak −X / −Y sides on the TVC desk rig)

Handoff for a fresh Claude session. Written 2026-12-02 (late night). Everything an analysis needs is in this file or in
the repo paths it points to; nothing here depends on an earlier chat.

---

## 0. Instructions for the Claude reading this

**Your job is analysis only. Do not change CAD, firmware or releases.** Produce a written recommendation for how to
fix the weak −X / −Y sides of the rocket on the desk rig, with Part A (the lower body tube, `SLDP-ST-008` item A) as
the main lever, and say plainly where Part A is *not* the lever.

1. **Read first** (on branch `part-a-redesign-handoff`, which is the user's `working` branch + this handoff):
   - `CLAUDE.md` (repo rules: public repo, no team names or private notes in tracked files, file naming, axes).
   - `docs/PROJECT_SUMMARY.md` §5 (key numbers), §6 (axes), §11–13 (test log; the Dec 1–2 entries matter most).
   - `cad/SLDP-ST-008_rocket-body/source/SLDP-ST-008_rocket_body.py` (Part A geometry: `VENT_*`, `NOTCH_*`, `WIN_*`,
     `STRAKE_*`, `GIMBAL_Z`).
   - `releases/batch-003_2026-11-23/SLDP-TVC-002_tvc-mount/source/servos.py` (servo + horn model and the sweep).
   - This folder: `docs/handoff/part-a/` (concept CAD, scripts, renders, CFD pictures; index in §9).
2. **Answer the questions in §8**, in the format in §8.
3. **Save your report** as `docs/handoff/part-a/ANALYSIS.md` on the same branch, commit, and push the branch. Do not
   merge to `main` or `working`; the user merges. If you add calculations or scripts, put them in
   `docs/handoff/part-a/analysis/`.
4. **Ground rules:** label every number as *measured* (with its date/test) or *estimate* (with the assumption). Cite repo
   paths for geometry. Don't put people's names in tracked files. If you can't run something (CadQuery, CFD), say so
   instead of guessing its output.

---

## 1. Project snapshot

- **Rocket (SLDP 45, EG1004 at NYU):** 3D-printed PLA body, OD 78.6 / bore 76.2 / wall 1.2 mm, ~632 mm long, 648 g
  measured (Dec 1, with ballast). A QX 30 mm EDF in a K-9-style 2-axis gimbal (TVC) steers the thrust. Arduino Nano +
  MPU-6050 on an avionics sled in Part B; 2× MG90S servos drive the gimbal through 1.2 mm Z-pushrods.
- **Desk rig (`SLDP-GS-001` Rev C):** 2-axis ring gimbal (collar → middle ring → outer ring) on a desk-edge arm; the
  pivot is set at the rocket's CG with a sliding collar, so the TVC has to balance the rocket like a broom. ±30° stops.
- **Goal:** a reliable live TVC demo: the rocket held upright, pushed by hand toward any side, and recovering.
- **Dates (2026):** Commissioning **Dec 4**, final submission **Dec 11**. Anything that needs a reprint is for Dec 11.
- **Resources:** Bambu X1E printer (PLA, ≤ 254 mm parts; Part A is 200 mm tall). Budget: $93.39 of $100 spent.
- **Axes (one convention everywhere):** z = rocket axis up, 0 at the tail. **+X = toward the 2× M3 TVC mount screws
  (body 0°)**, +Y = 90°. Firmware/visualizer name servos by the direction they tilt the nozzle (X servo D6, Y servo D7).
- **Current settings (Dec 2):** 60 % throttle; gains Kp 3.0 / Kd 1.2 / Ki 0.6 (custom, beat the defaults 14/22 vs 6/24
  Showcase pushes); servo centres XC 123 / YC 120 (set to cancel the side force with the openings open); IMU level
  TX 1.86° / TY −6.99°; nose ballast at the "controllable limit" (one more coin and X can't recover) + side coins
  at +X and 315°.

## 2. The problem

With the motor on, the rocket recovers well toward +X/+Y but weakly or not at all toward −X/−Y.

| Observation (Dec 2, 60 %) | +X / +Y | −X / −Y |
|---|---|---|
| Showcase pushes | +Y back from 27–31° in ~1 s | −X 21.6° / 27.3°, −Y 23.9° / 27.9°: not back |
| Gimbal during the failed push | — | pinned at its 10° limit |
| Calm hold, centres 100 / 95 | — | gimbal sat at about −5° on both axes (servos ~123 / 121) |
| Motor off | neutral (tap test: doesn't creep) | neutral |

So something pushes the rocket toward −X/−Y **only with the motor on**, and the TVC spends ~5° of its 10° just
cancelling it. 80 % throttle looked no better than 60 %.

**Ruled out (Dec 2):** PID gains (gimbal already pinned), IMU level (re-level made −X worse; restored), servo travel
(`GIM 0 -10` = `GIM 0 10`), pivot friction/binding (smooth by hand), exhaust path (clear), tail shroud (nozzle exits
below it), EDF crooked (straight), the 12 V cable (held off on the tower, no change), avionics door on −Y (taped, no
change), hidden side lean (motor-off tap test neutral).

## 3. The leading explanation so far: intake air through the servo openings

The fan's **only inlet is the motor-tube mouth at z 51, inside Part A** (TVC-003 tube trimmed to 14 mm above the
gimbal point; the EDF hangs below the tail at z −45…−20). So the whole lower body is the fan's intake plenum. Air
can enter it through:

| Opening | Side | z (mm) | Open area | Below the rig pivot |
|---|---|---|---|---|
| Tube mouth (fan inlet) | centre | 51 | Ø32 bore, 804 mm² | ~180–190 |
| 4 vents, 12 × 32 obround | 0/90/180/270°, even | 120–152 | ~1,410 mm² total | ~100 |
| Fixed-servo window, 44 × 42 | −X (186°) | 48–90 | ~1,830 mm², ~750 beside the servo | ~150–165 |
| Riding-servo notch, 52 wide, open at the tail edge | −Y (280°) | 0–32 | ~1,650 mm² | ~215 |
| Tail ring round the tube | all round | 0 | ~3,600 mm² | ~235 |

The vents are the farthest path from the mouth; the only big one-sided openings are on −X and −Y, the two weak sides.

**Physics (intake momentum / ram drag):** air entering an opening sideways at speed v must have that sideways
momentum removed by the vehicle, so it pushes the body the way it was travelling. At the −X window that push is toward
+X, low on the rocket, below the pivot → the nose tips toward −X. F ≈ ṁ·v_in, τ ≈ ṁ·v_in·d, while the TVC gives
τ ≈ ṁ·v_e·sin δ·L. ṁ cancels in the ratio, so more throttle doesn't help (matches the 80 % result).

**Evidence:**
- **CT-5 thrust-vector test** (8° gimbal pointed to lift the rocket off a rig stop, throttle ramp 4 %/s to 60 %,
  torque = spec thrust × sin 8° × 190 mm; spec thrust reads ~40 % high, so absolute torques are high but comparable):

  | −X, A/B/A | rest lean | lifts off at | torque to lift |
  |---|---|---|---|
  | taped | 17.2° | 35.8 % | 153 g·mm |
  | **open** | 15.1° | **49.8 %** | **531 g·mm** |
  | taped again | 16.1° | 39.0 % | 219 g·mm |

  −Y never lifts by 60 % in any run. Side slot taped: ~2.2° / ~1.2° off the stop by 60 %. Tape removed: ~0°, pressed
  into the stop the whole ramp. The notch is also open **from underneath** beside the tube, which side tape can't close.
  For contrast, +Y lifts at 19 %.
- **CFD** (Fusion Electronics Cooling, Dec 2, simplified STEP of Part A + K-9 gimbal + servo envelopes + TVC-003 tube,
  36 CFM fan at the EDF inlet ≈ 60 %; peak 35.7 m/s vs ~34 m/s hand estimate): sideways inflow appears **only**
  through the −X window (a jet above the fixed servo straight into the tube mouth) and the −Y notch (round the riding
  servo). The vents draw evenly; air also rises axially from the open tail. Pictures: `docs/handoff/part-a/cfd/`.
- **Size check:** a 3–5 m/s jet through ~750 mm² beside the fixed servo gives F ≈ ρv²A ≈ 1.5 g, ×150–165 mm ≈
  125–380 g·mm, against the 312–378 g·mm CT-5 difference. Order-of-magnitude agreement only (speeds read by eye).

## 4. ⚠ Latest result (Dec 2, ~21:00): taping didn't fix it

With the −X and −Y openings **taped tightly**, the user saw **very little improvement** (on the rig, motor on). So the
openings are at most part of the cause. The checks below had **not** been run when this was written; their results
decide how much Part A can do. Ask the user for them if they're not in `PROJECT_SUMMARY.md`.

1. **Servo centres not re-measured.** XC 123 / YC 120 were set to cancel the open-opening push. With the openings
   taped, they may now over-correct. Re-measure from the calm 60 % hold gimbal angle.
2. **Ballast at the controllable limit.** With zero margin, any small one-sided effect decides which side recovers.
   Try one or two nose coins less.
3. **Roll the rocket 180° in the collar** (the collar is symmetric): if the weak side follows the rocket (still body
   −X/−Y), the cause is on the rocket. If it stays on the same side of the room, it's the rig or its surroundings.
   The rig arm and the desk sit on the −X side; the exhaust exits below the desk top, ~220 mm from the desk face.
4. **Level trim.** TY −6.99° is large. Check the real lean with a phone level while the controller holds "upright".
5. **Known X asymmetry:** the X servo horn sits ~25° off square, so X is ~10 % weaker on the minus side
   (`PROJECT_SUMMARY.md`, linkage notes). Small on its own, but it adds up.
6. **Other candidates not yet tested:** lateral CG offset (side coins at +X and 315° are already compensating
   something: the ESC was noted to pull sideways on Nov 20), thrust-line offset of the EDF/nozzle, and rig pivot
   friction (next section).

## 5. Rig friction (context for every CT-5 number)

Rev C pivots are M3 screw tips turning in Ø3.4 printed holes. Estimated friction ~150–300 g·mm per axis (3.3–3.5 N
per pivot, r 1.5 mm, μ 0.15–0.3, *estimate*), the same size as the taped CT-5 readings. Dec 2: "Y stopped ~2° short
(pivot friction), pivot tips greased". A Rev D rig with 683ZZ ball bearings at the four pivots is designed (on this
branch: `cad/SLDP-GS-001_desk-rig/`, drawings in `docs/handoff/desk-rig-revD/`), expected ~10–20 g·mm per axis
(*estimate*), not built yet. Friction resists motion equally in every direction, so it can't create a one-sided
weakness, but it does blur absolute CT-5 numbers and small corrections.

## 6. Geometry you need (all body frame, mm)

**Part A** (`SLDP-ST-008_rocket_body.py`, released batch-003): z 0–200, coupler C1 engages 175–200 (joint holes at
188). Gimbal point z 37; TVC screws at z 37 (0°/180°) and z 36.5 (45°/225°). Vents `VENT_W, VENT_L, VENT_Z = 12, 32,
136` at 0/90/180/270°. Notch `NOTCH_W 52, top 32, 280°, open at the tail (cut from z −20)`. Window `WIN_W 44, z 48–90,
186°`. Strakes 3.5 × 1.5 proud at 55/145/235/325°, z 40–170. Rocket sits on the GS-003 launch mount (6 mm seat lip).

**Servo sweep at ±10° on both axes** (from `servos.py`, `docs/handoff/part-a/scripts/protrude.py`; OD radius 39.3):

| Part | Outside the body | Where |
|---|---|---|
| Fixed servo body (−X) | 0 mm (flush with the OD) | z 52–82, 160–209° |
| Fixed servo horn | 5.8 mm past the OD (R45.1) | z 67–82, 202–209° (a ~5 mm strip) |
| Riding servo body (−Y) | 3.7 mm past the OD | z −3.6…25.5, 245–313° |
| Riding servo horn | 10.3 mm past the OD (R49.6) | z −8.6…13.9, 287–317° |
| Riding servo + inner gimbal below the tail | down to z −9.9, r > 29 at 229–320° | |

Horns turn ~4 servo° per gimbal° (12 mm horn hole); servo limit ±62°. A 9 mm hole saves only ~1.1–1.5 mm of horn
protrusion and needs ±53° (re-calibration). A 7 mm hole needs ±69°: too much.

**Inside the bay:** inner-gimbal tower comes to r 22.1 up to z 84; nearest gimbal part above the tube rim is 22.8 mm
from the pivot; the tube rim swings on a 22.41 mm sphere about the pivot (rim rises up to 3 mm, moves 2.4 mm sideways
at ±10°). **The upper bay (≈ z 90–175) is full of the ESC and wiring** (user, Dec 2): nothing can be added there.

**Flow:** fan ~0.017 m³/s (36 CFM) at 60 % (*estimate*, from measured thrust). Vent air speed ~12 m/s through
1,410 mm²; 4× 12 × 56 vents (z 110–166, ~2,560 mm²) would give ~6.6 m/s.

## 7. Concepts explored so far (files in `docs/handoff/part-a/`)

| # | Concept | Status | Key facts |
|---|---|---|---|
| 1 | **Box covers** over window + notch, tail ring at z 0 | Rejected | Covers 9 g + 17 g, 9–14 mm proud everywhere, bulky. A flat tail ring at z 0 **can't fit**: the riding servo hangs to z −9.9. Became a skirt + Ø57 seal flange at z −12.6 (`render_covers_box.png`) |
| 2 | **Conformal covers**: 0.8 mm skin shaped to the swept envelope + 1.2 mm clearance, smooth domes | Candidate | −X cover 2.5 g, flat patch + one horn dome 8.4 mm proud. −Y cover 5.3 g, dome over the servo + horn dome 13 mm proud + closed pocket below the tail. Static lean ~300 g·mm toward −X/−Y unless balanced (`render_conformal_without-fairings.png`) |
| 3 | **Conformal covers + matching dummy fairings** at +X (6°) and +Y (100°) | Candidate (user liked it) | Four fairings 90° apart: mass balanced, symmetric look, symmetric in flight crossflow. +8 g (`render_conformal_with-fairings.png`) |
| 4 | **Internal intake duct** (funnel from the vents to the tube mouth, spherical lip R24 about the pivot) | Rejected | Clears the gimbal sweep (≥1.48 mm) but needs the z 87–108 space, which is full of ESC/wiring (`render_duct.png`, `section_duct.png`) |
| 5 | **Mirrored holes** on +X (6°) and +Y (100°), tuned with tape | Candidate, untested | Nothing bulges, reversible. Catch: the real openings are partly blocked by the servos (~750 of 1,830 mm² free at −X), so a bare mirror overcorrects; cut full size and tape down until CT-5 matches. Cancels best at neutral gimbal. Weakens the 1.2 mm tail edge (two open notches) |
| 6 | **Brush seals / foam** in the openings | Candidate (foam = quick test) | Flush; the horn passes through bristles. Foam is a 10-minute bench test of "does closing them help" |
| 7 | **Ring of low symmetric slots** (z 0–40) | Candidate | Dilutes the one-sided openings; part A reprint, nothing inside or outside |
| 8 | **Bigger vents** (12 × 56, z 110–166) | Helps any option | ~1.8× area, lower vent speed; clear of strakes and the coupler |
| 9 | Shorter horn hole (9 mm) | Minor | −1.1…1.5 mm protrusion, recalibration needed |
| 10 | Servo layout with axial pushrods / linear actuators so nothing leaves the bore | Future rocket | Too big for Dec 11 |
| 11 | Firmware trim / feed-forward | In use (XC/YC trim) | The needed offset is ~constant vs throttle (ratio argument). Doesn't restore weak-side authority |

## 8. What we want from you

Write `docs/handoff/part-a/ANALYSIS.md` with these sections:

1. **Verdict in 3–5 sentences.** Is Part A the right lever given §4? If the remaining weakness is probably elsewhere
   (level trim, ballast margin, servo/linkage, CG offset, rig/environment), say so and rank the causes.
2. **Diagnosis plan.** The smallest set of bench tests (from §4 and anything you add) that separates the causes, in
   order, with what each result would mean. Each test ≤ 15 minutes, using CT-5 / Showcase / IT-3 as they exist.
3. **Part A recommendation.** Choose among the §7 concepts (or propose a better one) for the Dec 11 print, assuming
   the openings are confirmed as a real contributor. Give the reasoning, a rough magnitude for how much of the
   531 → ~180 g·mm difference it removes, mass and balance effect, printability (X1E, PLA, no supports),
   assembly/serviceability (the TVC mount goes in from the tail through the notch), and how it looks (the user
   doesn't want odd bulges or visible coins).
4. **Design spec for the chosen concept:** the parameter changes to `SLDP-ST-008_rocket_body.py` (names and values),
   new parts and their key dimensions, interfaces that must not move (§6), and the checks to run after modelling
   (servo sweep clearance ≥ 1.5 mm at ±10°, launch-mount fit, CT-5 four-side match).
5. **Risks and unknowns**, each with how to retire it.
6. **What would change your mind:** the specific test results that would flip the recommendation.

Keep it plain and specific. Numbers with units; *measured* vs *estimate* labelled; repo paths cited.

## 9. File index (this branch)

| Path | What |
|---|---|
| `docs/handoff/part-a/PART-A_REDESIGN_BRIEF.md` | this brief |
| `docs/handoff/part-a/cfd/` | Fusion CFD pictures (flow lines, X–Z and Y–Z slices, Dec 2) + `make_cfd_step.py` (builds the CFD STEP from the released Part A + TVC-002 meshes) |
| `docs/handoff/part-a/renders/` | concept renders: box covers, conformal covers with/without fairings, duct (3D + section) |
| `docs/handoff/part-a/cad/` | concept STEP/STL: Part A with longer vents (`A_lower_body_revG*.step`), box covers J/K + skirt L, conformal covers J/K (+ dummy fairings), duct M |
| `docs/handoff/part-a/scripts/` | CadQuery/trimesh scripts that made them (see `scripts/README.md` for the files they expect) |
| `docs/handoff/desk-rig-revD/` | desk rig Rev D (ball-bearing pivots): 5-sheet PDF, exploded render |
| `cad/SLDP-GS-001_desk-rig/` | Rev D rig source (generator, drawing, sweep, render, assembly export) and README |
| `docs/PROJECT_SUMMARY.md` | the project's source of truth incl. the full Dec 1–2 rig log |
