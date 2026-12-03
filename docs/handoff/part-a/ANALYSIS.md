# SLDP 45 · Part A analysis: weak −X / −Y sides on the TVC desk rig

Answer to [`PART-A_REDESIGN_BRIEF.md`](PART-A_REDESIGN_BRIEF.md). Analysis only: no CAD, firmware or release was
changed. Written 2026-12-03, for Commissioning (Dec 4) and the final submission (Dec 11).

**M** = measured (date, test). **E** = estimate (the assumption is given next to it). Every number below is reproduced
by [`analysis/part_a_numbers.py`](analysis/part_a_numbers.py) (pure Python, `python part_a_numbers.py`, checks itself);
its output is in the appendix. I could not run CadQuery, trimesh or CFD here (not installed), so the cover sweep was
not re-run: section 4 says what has to be re-run and with which inputs.

---

## 0. New inputs and corrections to the brief

**Rig results reported on Dec 3 (not yet in `PROJECT_SUMMARY.md`):**
- **Rocket rolled 180° in the collar** (servos re-centred for it): the weak sides follow the rocket. Only +Y (rocket
  frame) recovers well. **Rig and surroundings ruled out.** (M)
- **Phone level vs IMU:** with the motor off, true upright corresponds to TY ≈ −1°. With the motor on and the current
  TY −6.99°, the rocket stands at ≈ 0° on Y and ≈ −2° on X (true). (M)
- EDF is square under the motor tube (M). Nose coins unchanged. Centres not yet re-measured with the openings taped.

**Corrections found while checking the brief against the repo:**
1. **The conformal covers were swept with the wrong linkage ratio and clearance.** `servos.py` uses `RATIO = 4.0`
   servo°/gimbal° (±40° of horn swing at ±10°) and `scripts/conformal.py` uses `CLR = 1.2` mm. The firmware runs the
   measured SPG X ≈ 6.1 / Y ≈ 5.5 (±55–61° of swing), the centres now sit ~25° from where the horns were seated, and
   the brief's own check asks for ≥ 1.5 mm. So the cover heights in brief §7 are ~3–5 mm low (E, section 4).
2. **The +Y dummy fairing does not fit the GS-003 launch mount.** K turned 180° sits at 47–153°, z −12…35. That is
   inside the twist-lock sleeve (r 39.65–42.65, z 0–47, everywhere except 228–332°) and on the seat clamps at 57°, 86°,
   114° and 143°. J and the +X dummy start at z 45, 2 mm into the sleeve top (z 47). Source:
   `cad/SLDP-GS-003_launch-mount/source/SLDP-GS-003_launch_mount.py`.
3. **The CT-5 torques belong to the onset throttle, not the lift-off throttle.** `visualizer/vector.js` `analyse()`
   uses the back-dated onset. The onsets were 16.2 % (taped), 30.2 % (open) and 19.4 % (taped again), not the 35.8 /
   49.8 / 39.0 % in the brief's table. The comparison still holds.
4. **The physics in brief §3 can't be the mechanism as written.** With the rocket standing still, intake ram drag is
   zero overall (ram drag = ṁ·V₀, and V₀ = 0). Air drawn in from still surroundings brings no net momentum, because the
   suction on the wall round a side inlet cancels the inflow's momentum. A one-sided inlet can still make a torque in
   another way. The likeliest is that the lopsided inflow survives the ~70 mm tube and fan and leaves as a slightly
   deflected exhaust: a **~3.5° exhaust deflection** would give the measured CT-5 effect (E). As a plain side force at
   the window, the same effect would need 8.2 m/s through the free 750 mm², which is 36 % of the fan's flow (E), with a
   3,600 mm² open tail ring beside it. That is implausible. The fix is still "stop the one-sided inflow", but what
   matters is *one-sided air reaching the tube mouth*, which is exactly the window jet the CFD shows.

---

## 1. Verdict

Part A is the right lever for **the cause of the offset on X**, but probably **not for why the weak sides survived
re-centring and taping**. Two independent Dec 2 measurements agree that the −X window costs about half of the X gimbal
travel. In CT-5 A/B/A, the open window used 65 % of the 8° authority, ≈ **5.2° of gimbal at any throttle** (E from M).
In the calm 60 % hold, the gimbal sat at **−5°** (M). But XC/YC were then moved to 123/120 to cancel that offset, which
should have made the authority symmetric again, and the −X/−Y pushes still failed (M, Dec 2). The likeliest reason is
the **linkage**: shifting each servo centre by ~25° turns its horn off square in exactly the weak-side direction. A
commanded 10° may then give only **~4–6° of real gimbal on −X/−Y against ~9.6° on the other side** (E: horns square at
the old centres). The X servo also clips at 180 (9.3°, firmware). That costs no print and takes one 10-minute check
(T1).

**Causes of the remaining weakness, ranked:**

| # | Cause | Status | Part A? |
|---|---|---|---|
| 1 | **Horn / pushrod non-linearity at the shifted centres** (plus the X clip at servo 180) | Untested; strongest fit to "re-centring didn't help" and "+Y is the only strong side" | No: re-seat the horns, re-calibrate |
| 2 | **Intake through the −X window** | Measured (CT-5 A/B/A + calm hold, Dec 2) | **Yes** |
| 3 | **−Y notch underside / tail flow** | Partly measured (side tape gave only 1–2° of lift, CT-5 Dec 2); mechanism unclear | Yes, if T2 confirms it |
| 4 | **Zero ballast margin** (one coin flips X from recovers to can't) | Measured (Dec 2) | No: finer ballast steps |
| 5 | **IMU offset with the motor on** (the TY −7° trim) | Inferred from the Dec 3 phone-level check + firmware | No: it is a sensor offset, not a torque |
| 6 | Pivot friction (~150–300 g·mm per axis, E) | Estimated | No: Rev D bearings; it is symmetric anyway |
| — | Rig, arm, desk, exhaust path, cable | **Ruled out** (roll test Dec 3; brief §2) | — |

**Why the −7° TY trim is not cancelling a torque.** In firmware v1.16.2 at 60 %, the gains are scaled by 1.136 and
the integrator can hold up to **6.8° of gimbal** (`I_MAX` 6° × scale; it charges within `I_ZONE` ±3°). A constant
torque therefore shows up as a gimbal offset and leaves **no tilt error** (0 at 5°, 0.35° at 8° of needed gimbal, E). A
steady ~6° tilt offset can only come from the sensor. The accelerometer reads ~6° differently with the motor on
(vibration); `vector.js` already notes the accelerometer tilt is "shaken by a few degrees once the motor runs". This
means:
- the trim is right for 60 % only and will move with throttle and fan balance;
- it costs almost no gimbal, because the pivot is near the CG: ≤ 70 g·mm of gravity at 6° ≈ 0.3° of gimbal (E, CG
  ≤ 1 mm above the pivot from the taped CT-5 rest torque);
- it is not the cause of the weak sides.

**Dec 4 vs Dec 11.** Nothing can be printed for Dec 4. Run T1–T3 below and, if they confirm, demo with re-seated horns,
re-measured centres and foam/tape in the openings. Print the covers (section 3) for Dec 11.

---

## 2. Diagnosis plan

Each test takes ≤ 15 minutes and uses the existing visualizer tools. Run them in this order and stop as soon as one
gives the answer.

**T1. Linkage symmetry and nozzle zero** (motor off, CAL, 12 V on for the servos). About 10 minutes.
- **How:** at the current centres (XC 123 / YC 120) send `GIM 0 0`, `GIM ±10 0` and `GIM 0 ±10`. Read the CT-1 laser
  helper (8° ≈ 14 cm at 1 m, so 10° ≈ 17.6 cm), or measure the EDF exit with a ruler (10° ≈ 11 mm at 65 mm below the
  gimbal point, E). Listen for buzzing, which means a hard stop. At `GIM 0 0`, photograph each horn against its
  pushrod and check whether the EDF axis is parallel to the body.
- **Weak side reaches < 80 % of the strong side, or buzzes:** the linkage is a main cause. Re-seat that horn 1–2
  spline teeth so it is square at the hold position, re-run CT-1 for the SPG, then re-measure the centres. No print
  needed; do it before Dec 4.
- **Symmetric within 10 %:** the linkage is cleared. Go on to T2.
- **At `GIM 0 0` the nozzle visibly points ~5° off the body axis:** the 123/120 offset is cancelling a real torque
  (expected).
- **At `GIM 0 0` the nozzle is straight:** the old 100/95 centres were wrong, so part of the "disturbance" was
  calibration.

**T2. Seal and re-centre** (motor on, 60 %, calm hold). About 15 minutes.
- **How:**
  1. With the openings as they are, hold calm for 30 s and note the mean servo angles from telemetry.
  2. Put foam in the −X window round the servo (the horn must stay free). Put foam and tape on the −Y notch, side
     **and underside**. Leave the vents and the tail ring open.
  3. Hold calm for 30 s again and note the mean servo angles. Set XC/YC to them.
  4. Repeat once with the −Y underside foam removed.
- **Mean moves ≥ 3° of gimbal back toward the old centres (~100 / 95):** the openings are the offset source and the
  covers are worth printing.
- **Mean moves < 1°:** the openings are not the source and **Part A is not the lever.** Use the T1 nozzle-zero result
  and T4.
- **The underside run differs from the side-only run:** K needs its floor (section 3).

**T3. Pushes** (motor on, Showcase). About 10 minutes.
- **How:** two pushes per side at ~20°, using the settings from T1/T2.
- **All four sides recover:** that is the Dec 4 configuration. The covers copy it for Dec 11.
- **+X/+Y are now the weak sides:** the centres over-correct. Re-measure them.
- **−X/−Y are still weak:** go to T4 and T5.

**T4. IMU offset with the motor on** (rocket locked on the GS-003 launch mount, CAL, `ARM`, gimbal centred). About
10 minutes.
- **How:** run the throttle 0 → 60 % and compare tiltX/tiltY with the motor off and on.
- **Y shifts ~6°:** the TY −7° is a vibration offset. Keep it for 60 % only; foam-mount the MPU and balance the fan
  later. Not a Part A issue.
- **No shift:** the −7° is compensating something real, which contradicts the firmware math in section 1. Find it
  before trusting any calm-hold number.

**T5. Ballast margin** (motor on). About 10 minutes.
- **How:** take one nose coin out and push toward the weak sides.
- **They recover now:** the margin was deciding. One coin is too coarse a step (M, Dec 2), so swap a coin for washers.
- **No change:** the margin is not the limit.

**T6 (optional, during T2). Exhaust tuft.** About 5 minutes.
- **How:** hang a yarn tuft or tissue strip 5–10 cm below the nozzle and compare the window open and taped.
- **The exhaust visibly moves:** that confirms the deflection mechanism (section 0, item 4). A cover then has to stop
  air reaching the tube mouth, not only block the side.

**After any fix:** run CT-5 on all four sides with 3 repeats each (~10 minutes per side) for the four-side check in
section 4.4.

---

## 3. Part A recommendation (if T2 confirms the openings)

**Recommendation: concept 3, modified.** Fit conformal covers **J (−X window)** and **K (−Y notch, closed pocket)**
to the *current* Part A. Part A is **not** reprinted. The dummy fairings are optional.

**Why this one:**
- It is the only concept that closes both paths, **including the −Y underside**. With only the side taped, −Y stayed
  pinned in CT-5 (M, Dec 2).
- It fits the released openings (`WIN_*`, `NOTCH_*`). Part A does not need a teardown, which matters because the bay
  is full of ESC and wiring.
- The other concepts fall short:

  | Concept | Why not |
  |---|---|
  | 1. Box covers | Bulky |
  | 4. Internal duct | No room beside the ESC |
  | 5. Mirrored holes | Can't be matched while the servo blocks the window; weakens the tail edge; adds a second one-sided jet at the tube mouth instead of removing the first |
  | 6. Foam / brush | Good as the Dec 4 test and demo fix, but foam drags on the moving horn and wears |
  | 7. Slot ring, 8. bigger vents | Dilute the window's share of the inflow but don't remove it |
  | 9. 9 mm horn hole | Needs more servo swing per gimbal degree, so the non-linearity in section 1 gets worse |
  | 10. Servo relayout | For a future rocket |
  | 11. Firmware trim | Already in use; can't restore authority |

**Magnitude:**
- **J** removes the window's contribution. CT-5 −X should come back to the taped ~150–220 g·mm, i.e. **≈ 100 % of the
  531 → ~186 g·mm difference**, ≈ 5° of gimbal-equivalent at any throttle (E from M, Dec 2, one run per state).
- **K:** side tape alone was worth ~1–2° of CT-5 lift on −Y (M). What the underside adds is unknown until T2.

**Mass and balance:**
- **Mass:** J ≈ 2.5 g and K ≈ 5.3 g as modelled (E, solid PLA). Expect +20–40 % after re-sweeping with the real horn
  travel.
- **Lateral moment:** ≈ **230 g·mm toward 253°** (E). That is the same size as the effects being chased, so it must be
  balanced. Either shift the nose coins inside the nose pocket toward ~73° by 230 g·mm ÷ ballast mass (hidden: about
  4.6 mm for 50 g), or add the dummies.
- **CG:** drops ≈ **2.4 mm** with the covers, 4.7 mm with the dummies too (E). Slide the collar; no extra coins.

**Printability (X1E, PLA, no supports):**
- Print z-up, as on the rocket, with a brim. The 0.8 mm skin is 2 perimeters with a 0.4 mm nozzle.
- The `conformal.py` dome profile, (1 − ρ²)^0.55, goes nearly horizontal at its lower rim, which is an overhang. Add a
  45° lower flank by sweeping downward with `h(z) = max(need(z), h(z + dz) − dz)`.
- K's floor is the first layer.

**Assembly and serviceability:**
- Both covers come off **radially outward**. K's inner pocket wall (r 29.5–30.3, z −12…0) sits inboard of the hanging
  riding-servo parts and would block that, so **delete it**. It only separates the pocket from the tail ring, which
  stays open anyway.
- The TVC mount still goes in through the notch with K off.
- **Retention:** a 3 mm flange lap, sealed and held with tape in the body colour. Optionally add 2× M2 self-tappers on
  J's top edge, but only if the inside at z 92–96 is clear of the ESC on the real rocket. Don't put bosses inside
  below z ~50, where the outer gimbal ring is and the mount slides past.

**Look:**
- Two smooth blisters low on −X and −Y replace the bare moving horns: J ~9–12 mm proud, K ~15–17 mm after the re-sweep
  (E). No visible coins.
- A four-way symmetric look needs the dummies:
  - J′ (+X) fits after the z trim in section 4.
  - K′ (+Y) needs a GS-003 change: a sleeve relief and 2 clamps removed, which means reprinting the ring.
- **My pick for Dec 11:** J + K + the hidden ballast shift, with dummies only if there is time.

---

## 4. Design spec

### 4.1 `cad/SLDP-ST-008_rocket-body/source/SLDP-ST-008_rocket_body.py`

| Parameter | Now | Change |
|---|---|---|
| `WIN_W, WIN_Z0, WIN_Z1, WIN_ANG, WIN_R` | 44, 48, 90, 186°, 5 | **None** (covers fit the printed part) |
| `NOTCH_W, NOTCH_TOP, NOTCH_ANG, NOTCH_R` | 52, 32, 280°, 6 (open at the tail) | **None** |
| `VENT_L, VENT_Z` | 32, 136 | 56, 138 (z 110–166) **only if Part A is reprinted for another reason**. Sealing drops the inlet area 7,410 → 5,010 mm² and raises plenum suction 8.8 → 19 Pa; the longer vents bring it back to 12.7 Pa. All of these are ≪ the ~735 Pa jet, so the thrust loss is small either way (E) |

### 4.2 New parts: covers J and K

Put the new source next to the body model, e.g. `cad/SLDP-ST-009_servo-covers/` if ST-009 is free. Start from
`docs/handoff/part-a/scripts/conformal.py` and change:

| Item | Value |
|---|---|
| Skin | 0.8 mm |
| Clearance to the sweep | **1.5 mm** (was 1.2) |
| Sweep | The **real** horn travel: centre ± min(62°, 10 × SPG), clipped to 0–180 as in firmware `servoDeg()`, with each horn's angle at the centre as photographed in T1 (not 0). Both axes together: 11 × 11 grid plus the corners |
| J | 148–224°, **z 47.5–93** (bottom edge 0.5 mm above the GS-003 sleeve top at z 47); 3 mm lap |
| K skin | **229–331° for z ≥ 6**; **235–325° for z < 6** (clear of the GS-003 seat clamps at 228° / 332°: ±6.6°, r ≥ 37, z −22…6); 3 mm lap (2 mm below z 6) |
| K pocket | Floor z −12…−11.2, r 29.5 to RO + 0.5, with side plates and **no inner wall**. Keep the floor only if T2 shows the underside matters |
| K below z 6 | Stay **inside r 51.5** (GS-003 ring bore r 52, z −22…6) |
| Lower flanks | ≤ 45° from vertical |
| Expected height (E) | J ≈ 9–12 mm and K ≈ 15–17 mm proud. Horn tips reach R48.1 / R52.6 at 61° of swing, and R49.7 / R54.2 at toggle, from the brief's R45.1 / R49.6 at 40°. **K's horn region may not fit inside the ring bore**: if the re-sweep says so, either relieve the ring locally (GS-003 reprint) or leave K open below z 6 (which keeps part of the underside path) |

The horns turn in the radial–axial plane, so the outward reach depends on which way they are seated. Re-seating them
square at the hold position (T1) both fixes the non-linearity and keeps the outward swing symmetric. **Finalise the
covers after the horn decision.**

### 4.3 Interfaces that must not move

- Gimbal point z 37. TVC screws at z 37 (0° / 180°) and z 36.5 (45° / 225°); they are also the GS-003 bayonet pins.
- `WIN_*` and `NOTCH_*`, so the covers fit the printed Part A.
- OD 78.6 / bore 76.2. Coupler C1 at z 175–200. Joint holes at z 188, 90° / 270°.
- Strakes at 55 / 145 / 235 / 325°, z 40–170. J's edge at 148° is only 0.4° from the 145° strake: keep ≥ 0.3 mm.
- GS-003 launch mount:
  - sleeve r 39.65–42.65, z 0–47, outside 228–332°;
  - 10 seat clamps from 332° to 228°, every 28.4°, each ±6.6°, r ≥ 37, z −22…6;
  - ring bore r 52, z −22…6.
- Vents, unless Part A is reprinted.

### 4.4 Checks after modelling

1. **Sweep clearance ≥ 1.5 mm** for servo bodies, horns, inner gimbal and tube, over the real commanded range on both
   axes together, using the SPG and horn angles from T1.
2. **Launch-mount fit:** clash J, K and any dummies against the GS-003 ring, sleeve and clamps (adapt
   `scripts/clash.py`). K must stay inside r 51.5 below z 6.
3. **Removal:** K comes off radially past the hanging riding-servo parts.
4. **Mass, lateral moment and CG drop** printed by the script, then the balance plan.
5. **Print:** no downward-facing surface steeper than 45° from vertical.
6. **On the rig:**
   - motor-off tap test still neutral (IT-3);
   - after re-centring, the calm 60 % hold's mean gimbal is within ±1° of zero;
   - **CT-5 on four sides, 3 repeats each,** all within the taped A/B/A spread (~150–220 g·mm);
   - Showcase recovers from ≥ 20° on all four sides.

---

## 5. Risks and unknowns

| # | Risk | Why it matters | How to retire it |
|---|---|---|---|
| 1 | The remaining weakness is mostly the linkage, not Part A | The covers would print and the demo stays lopsided | T1 (10 min) |
| 2 | The CT-5 A/B/A is one run per state | Friction (150–300 g·mm per axis, E) is the same size as the difference | Repeat A/B/A × 3 before printing |
| 3 | Mechanism unknown (ram drag ruled out at static; exhaust deflection is a hypothesis) | Decides whether blocking the side is enough or the tube-mouth inflow must be evened out | T6 tuft. A cover that seals as well as tape is enough either way |
| 4 | −Y underside contribution unknown | Decides whether K needs its floor (mass, launch-mount clash) | T2 with and without the underside foam |
| 5 | Real horn sweep bigger than modelled | Covers ~3–5 mm taller; K may hit the GS-003 ring bore | Re-sweep after T1 / the horn re-seat; local ring relief if needed |
| 6 | Covers leak at the tape seam | Part of the one-sided flow returns | Tissue or tuft at the seam with the motor on |
| 7 | Cover imbalance ≈ 230 g·mm (E) | Static lean toward −X/−Y | IT-3 tap test after fitting; nose ballast shift |
| 8 | Re-seating a horn changes SPG and centres | Needs CT-1 (18 points per axis) and a re-centre, > 15 min | Budget ~1 h before the Dec 4 runs |
| 9 | The IMU offset with the motor on varies with throttle and fan balance | The calm hold drifts at other throttles | Trim at the demo throttle; foam-mount the MPU later |
| 10 | Ballast at the controllable limit | One coin decides which side recovers | T5; washers for finer steps |
| 11 | Schedule | Dec 4 is tomorrow; nothing can be printed for it | Dec 4 = foam/tape + horns + centres; covers (~1–2 h of printing, E) for Dec 11 |

---

## 6. What would change my mind

- **T1 symmetric** (weak side ≥ 90 % of the strong side, no buzz): the linkage theory is out, and Part A becomes the
  main lever on both axes.
- **T2: the sealed calm-hold servo means move < 1°:** the openings are not the offset. Don't print covers; look at the
  nozzle zero (T1) and the IMU (T4).
- **The CT-5 repeats put −X open vs taped inside the run-to-run spread:** don't print J.
- **The underside foam makes no difference in T2:** make K skin-only with no floor (lighter, and fewer launch-mount
  clashes).
- **T3 after sealing, re-centring and the horn fix shows +X/+Y weak:** the centres over-correct. Re-measure; don't
  print yet.
- **T4 shows no IMU shift with the motor on:** the −7° TY is compensating something real, against the firmware math
  in section 1. Find it first.
- **A repeat roll test where the weak side stays with the room:** it is the rig or surroundings after all, against the
  Dec 3 result.

---

## Appendix: `analysis/part_a_numbers.py` output

```text
1. CT-5 -X A/B/A
   taped          153 g.mm ->   5.8 g spec thrust at onset (16.2 % throttle)
   open           531 g.mm ->  20.1 g spec thrust at onset (30.2 % throttle)
   taped again    219 g.mm ->   8.3 g spec thrust at onset (19.4 % throttle)
   window-open disturbance k = 17.2 mm per g of thrust = 5.2 deg of gimbal at any throttle
   share of the 8 deg CT-5 authority used by the window: 65 %
2. Firmware at 60 %
   gain scale 1.136; P = 3.41 gimbal deg per tilt deg; pins at 2.9 deg error
   integrator holds up to 6.8 gimbal deg; a 5 deg steady torque leaves 0.00 deg tilt error, 8 deg leaves 0.35 deg
   torque per gimbal deg: 263 g.mm (spec) / 188 g.mm (real, -40 %)
   servo clip, XC 123 SPG 6.1: up 9.34 deg, down 10.00 deg; YC 120 SPG 5.5: up 10.00
3. Horn non-linearity (physical gimbal for a commanded +10 / -10 deg)
   X, square at 90, centre 100: +10 ->   7.3 deg, -10 ->   -9.0 deg, weak/strong 0.81
   X, square at 90, centre 123: +10 ->   4.3 deg, -10 ->   -9.6 deg, weak/strong 0.45
   Y, square at 95, centre 95 : +10 ->   8.6 deg, -10 ->   -8.6 deg, weak/strong 1.00
   Y, square at 95, centre 120: +10 ->   5.9 deg, -10 ->   -9.7 deg, weak/strong 0.61
   horn  0 deg off square at the centre: weak/strong 1.00
   horn 10 deg off square at the centre: weak/strong 0.81
   horn 20 deg off square at the centre: weak/strong 0.65
   horn 30 deg off square at the centre: weak/strong 0.49
   fixed horn tip: R45.1 at 40 deg swing, R48.1 at 61 deg, R49.7 at toggle (8.8 / 10.4 mm past the OD)
   riding horn tip: R49.6 at 40 deg swing, R52.6 at 61 deg, R54.2 at toggle (13.3 / 14.9 mm past the OD)
4. Intake areas
   open now 7410 mm2, sealed 5010 mm2, sealed + 12x56 vents 6160 mm2
   plenum suction 8.8 / 19.2 / 12.7 Pa vs ~735 Pa fan jet dynamic pressure
   CT-5 as a plain side force at the window: 6.2 g at 60 %, needs 8.2 m/s through 750 mm2 = 36 % of the fan flow
   CT-5 as an exhaust deflection at the nozzle: 3.5 deg
5. Covers
   lateral moment 230 g.mm toward 253 deg; CG drop 2.4 mm (covers), 4.7 mm (covers + dummies)
self-check OK
```

**Assumptions behind the estimates:**
- **CT-5 reduction:** the disturbance is proportional to thrust and zero with the window taped. The rest torque
  (gravity plus friction) is the same in all three runs; the rest leans were 15–17°.
- **Horn model:** rod travel = r·(sin(φ₀ + θ) − sin φ₀), with r/R = 1/SPG. The X horn is square at servo 90, where it
  was re-seated on Dec 2; the Y horn is assumed square at 95. The weak side is the side the centre was shifted toward:
  the hold that cancels a −X push uses the same servo direction a −X recovery needs. The `PROJECT_SUMMARY.md` §7
  figure of "~10 % weaker" for a horn 25° off square is a small-deflection number; at the full ±61° swing the model
  gives ~0.55 weak/strong.
- **Torque scale:** spec thrust 220 g·t², real ≈ spec / 1.4 (brief), lever 190 mm (the CT-5 fallback). With the
  gimbal at z 37 and the collar at ~227–247 mm the true lever is 190–210 mm, so absolute torques carry ±10 %.
- **Cover masses:** from `conformal.py` (solid PLA), centroid radii 42 / 40 mm.
- **Flow:** fan 0.017 m³/s and Cd 0.6, as in the brief.
