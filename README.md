# Rocket TVC Desk Rig (SLDP 45)

EG1004 Semester-Long Design Project: a 632 mm 3D-printed rocket with an electric ducted fan (EDF) in a two-axis gimbal. An Arduino Nano reads an MPU6050 and steers the fan's thrust with two servos to hold the rocket upright on a desk rig that pivots at its centre of mass. A browser visualizer shows the rocket live and runs a Mars landing sim flown by the real TVC.

**Constraints:** under $100 (spent $93.39), no lithium batteries. Full write-up: [docs/PROJECT_SUMMARY.md](docs/PROJECT_SUMMARY.md).

## How it works

MPU6050 → Arduino Nano (both on the avionic sled inside the rocket) → 2× MG90S servos → pushrods → gimbal tilts the EDF. The fan runs from a 12 V supply through a 20 A ESC, whose 5 V BEC also powers the servos. The Nano streams telemetry over USB to the web visualizer.

## Status

- [x] TVC gimbal (K-9 V7) and motor tube (V8) printed
- [x] Body, sled and assembly drawings released (batch 001)
- [x] Firmware v1.13.1: IMU → PID → servos, calibration over serial, tilt abort, free-test mode, EDF throttle (ESC on D3), gimbal hold (`GIM`), gyro rates in calibration mode, `ARM REST` (motor test from a rocket resting on a rig stop)
- [x] Web visualizer: live Bench view, Tests tab (System check, Calibrate, Free-hand, Laser CT-1, Throttle CT-4, Thrust vector CT-5, Stability IT-3), Landing sim
- [ ] Joint test, body and sled printed and assembled
- [x] EDF + ESC arrived, first spin-up, System check passing (Nov 17)
- [ ] Throttle in flight mode; CT-5 thrust-vector test on the rig
- [ ] Desk rig (SLDP-GS-001) and wiring diagram (SLDP-EL-001)
- [ ] Closed-loop tuning on the rig

Due: Benchmark B Nov 13 · Commissioning Dec 4 · Final submission Dec 11 (2026).

## Repository layout

```
firmware/nano_tvc/nano_tvc.ino   Arduino Nano: MPU6050 → PID → 2 gimbal servos
tests/ct1_laser_gimbal/          CT-1 laser gimbal-accuracy test: sketch, logger (laser_log.py), procedure
visualizer/                      Web app (served by Vercel; see vercel.json)
├── index.html                   markup
├── style.css                    all styles
├── loader.js                    loading screen (plain script, runs first)
├── main.js                      entry point: start-up order, tabs, app version
├── bench.js                     Bench tab: 3D rig, Web Serial / demo feed, readouts, chart
├── tests.js                     Tests tab: test list, live strip, charts, Free-hand
├── tcharts.js                   small canvas strip / XY charts for the Tests tab
├── syscheck.js                  Tests → System check: every part, guided, nothing rewired
├── calib.js                     Tests → Calibrate
├── laser.js                     Tests → Laser: CT-1 laser accuracy test, CSV + past runs
├── throttle.js                  Tests → Throttle: CT-4 EDF throttle test, CSV + past runs
├── vector.js                    Tests → Thrust vector: CT-5 motor + gimbal on the pivot, no scale
├── stability.js                 Tests → Stability: IT-3 rig balance, motor off (CG vs pivot, friction, fix)
├── landing.js                   Landing tab: Starship-style Mars landing, last 150 m flown by the real rig or simulated
├── landing-sim.js               Landing tab physics (belly flop, flip, TVC landing, gusts, push timer); no Three.js
├── landing-orbit.js             Landing tab: Mars from orbit (planet, clouds, atmosphere glow, stars)
├── landing-look.js              Landing tab: looks, bloom + grading, lens flare, quality levels
├── landing-base.js              Landing tab: the outpost round the pad, laid out from one plan (PLAN), keep-out checks
└── public/                      static assets: favicon, app icons, images
cad/                             CadQuery models + drawing generators (Python)
├── lib/                         shared: sheet helpers, hidden-line removal, TVC assembly, paths
├── ST-005_rocket-body/          body model (6 printed parts + fins) and its drawing
├── AV-001_avionic-sled/         avionic sled model and its drawing
├── TVC-001_tvc-mount/           TVC mount assembly drawing
├── GA-001_rocket-ga/            whole-rocket assembly drawing
└── vendor/k9-gimbal/            K-9 TVC gimbal V7 + motor tube V8 (public domain, Thingiverse 3657663)
releases/batch-001_2026-10-30/   released drawings (PDF/PNG), print STLs, STEP, print list
docs/                            project summary, bill of materials, drawing standard
CHANGELOG.md                     what changed in each version
```

## Hardware and printing

Everything needed to build it is in [releases/batch-001_2026-10-30](releases/batch-001_2026-10-30): drawings, STLs with the print list and settings, and STEP files. Parts and prices: [docs/bom.md](docs/bom.md).

**Axes** (same in the drawings, firmware and visualizer): z = rocket axis, +X = toward the two M3 screws that hold the TVC mount (body 0°), +Y a quarter turn from there. The **X servo (D6)** tilts the nozzle toward ±X, so it drives the inner gimbal (drawing pivot axis Y); the **Y servo (D7)** drives the motor tube (pivot axis X).

To regenerate the CAD: `pip install cadquery trimesh shapely rtree scipy matplotlib numpy`, run the two models (`cad/ST-005_rocket-body/SLDP-ST-005_rocket-body.py`, `cad/AV-001_avionic-sled/SLDP-AV-001_avionic-sled.py`), then any `*_drawing.py`. Outputs are written next to each script.

## Firmware

Open `firmware/nano_tvc/nano_tvc.ino` in the Arduino IDE (board: Arduino Nano; libraries: Adafruit MPU6050, Servo). It prints `TVC firmware vX.Y.Z` at boot, which the visualizer shows in its LINK panel.

- 100 Hz loop, complementary filter, PID per axis (starting gains Kp 2.5, Kd 0.55, Ki 0.3, scaled by thrust), gimbal limited to ±8°, servo pulses in microseconds.
- Tilt beyond 35° (25° before firmware v1.15.1) centres the gimbal and prints `ABORT,TILT`; it re-arms after a second back within 5°.
- **Free-test** (Tests → Free-hand, or `FREE ON|OFF`) is for tilting the rocket by hand: no tilt abort, half gains, same ±8° limit. It starts off every time the Nano restarts.
- The MPU6050 can be mounted any way round (on the sled it stands on the vertical breadboard); calibration maps it to the rocket's axes.
- ESC signal on **D3**. The motor only runs in the throttle test (calibration mode, after `ARM`), capped at 85 %; flight mode holds the ESC at zero and the controller still runs as if at full throttle.

**Serial format:** `roll,pitch,yaw,tiltX,tiltY` (roll in degrees; pitch = X servo, yaw = Y servo, as servo angles, 90 = neutral; tiltX/tiltY = the rocket's lean toward +X/+Y in degrees, firmware v1.6.0+). In calibration mode it streams `CAL,xServo,yServo,tiltX,tiltY,rateX,rateY` at 50 Hz (servo degrees, tilts in degrees, gyro rates in °/s; the rates are firmware v1.12.0+).

### Calibration

In the visualizer: **Connect Arduino → Tests → Calibrate**. Five steps, applied live on the Nano:

1. **Centre:** nudge each servo until the motor mount is dead straight (refit the horn one spline over if it's way off).
2. **Level:** rocket upright and still → Set level. Finds which way the sensor faces and trims it to read 0°.
3. **Sensor:** tilt the top toward +X, then +Y. If the sensor is turned on its mount, firmware v1.3.0 corrects it for you.
4. **Direction:** Test moves a servo the way the controller would for a lean toward +X/+Y; the top of the motor should tilt toward that side. Answer what you saw and it flips the direction or swaps the D6/D7 roles for you.
5. **Save:** check the linkage ratio of each servo (servo degrees per gimbal degree, about 4–7; X and Y are set separately from firmware v1.11.0, and a laser helper measures each), then write everything to the Nano's EEPROM.

**System check:** Tests → **System check** runs every part in about 5 minutes with nothing rewired (IMU on its breadboard, EDF clamped to the desk): link, IMU, servos, control loop, motor at 10/20/30 %, motor + servos, and the Space and 25° tilt cut-outs. Pass / Check / Fail per step and a CSV. Run it before each session.

**Laser test (CT-1):** Tests → **Laser** steps each axis through 5 (Quick) or 22 points plus a 0° check dot (Full, ±10°). Mark first: you dot the paper at each point (Space = next) and type the distances into a table afterwards; or type each as you go. It gives PASS/FAIL (error and backlash ≤ 1°), what to fix, and a CSV for the run sheet. A lost link or a Nano restart pauses the axis; Resume carries on. Needs firmware v1.14.0 (`GIM`, ±10°). Full procedure: [tests/ct1_laser_gimbal](tests/ct1_laser_gimbal/README.md).

**Throttle test (CT-4):** Tests → **Throttle** runs the EDF with the gimbal held at centre. Tick the safety checklist, Arm, then use the slider/presets or the 9-point step test (10 → 85 %), typing the scale reading (and supply current, optional) at each step. Results table, CSV and past runs as in the laser test. Needs firmware v1.9.0 (`ARM` / `THR` / `DISARM`). If the ESC keeps double-beeping and won't arm, run **ESC throttle range** on the Safety tab once (firmware v1.10.0, `ESCCAL`), starting with the 12 V off. The motor stops on Stop motor or Space, closing the panel, hiding the tab, a lost link (0.5 s with no heartbeat), or a tilt past 25°.

**Thrust vector (CT-5):** Tests → **Thrust vector** finds how much thrust it takes to move the rocket. It starts with the rocket resting on a rig stop. For each gimbal angle (8/6/4/2°) the gimbal points against the lean and the throttle ramps slowly (1–4 %/s, up to 25/40/60 %). The IMU detects lift-off (2.5° off the stop for 100 ms) and the motor is cut at once. A curve fit back-dates that to where it started moving. Results: throttle, thrust, side force and torque per angle, the rest lean and its direction, and the equivalent CG offset. Thrust comes from the Throttle step test if it has scale readings, otherwise from the spec curve. Needs firmware v1.13.0 (`ARM REST`: the Nano's motor cut is measured from the rest attitude, 12°, instead of 25° from upright).

**Stability (IT-3):** Tests → **Stability** measures how the rig holds the rocket with the motor off. Pick the axes, releases per axis (2/4/6, + and − sides in turn), release angle (5–20°), record time, the target balance (neutral or 4/10 mm nose-heavy) and, under Rocket numbers, the pivot height read on the collar scale. For each release you tip the rocket, hold it still, and let go; the page records until it is still again, hits a stop or the time runs out ("It stayed" if it doesn't move). Each swing is fitted with accel = −k·(tilt − settle) − c·rate − f·sign(rate) and cross-checked from its peaks. Results: CG height vs the pivot (h = −k·I/(m·g)), swing period, gravity's pull at 5°, damping ratio, dry pivot friction (torque and dead band), where it settles, a gyro check, and the fix: how far to slide the rocket through the collar (and to which scale reading) and how much nose ballast for the target. The verdict is a headline, numbered "Do this" steps and a "Why". The two rig pivots cross at one point, so it flags axes that disagree (one held by friction, or a cable springing one axis, naming the side when only one side springs). Six charts: live tilt, swing vs time, phase portrait, pull-back vs tilt, swing size per half swing, CG per release. Download CSV, samples CSV, Copy summary, past runs. Needs firmware v1.12.0 (gyro rates); in Demo mode it runs on a simulated rig.

**Recovery (ST-2):** Tests → **Recovery** flies the rocket with the motor on and the controller in charge (firmware v1.15.0: motor in flight mode, `PID` gains live). Pick the throttle and the gains (it shows what the Nano really flies with after its thrust scaling), tick the checklist, Arm & fly. Tip the rocket to about 10°, hold it still for half a second and let go: each release is scored on recovery time (back within ±2°, ≤ 2 s), overshoot (≤ 30 %) and where it settles, with advice on which gain to change. Apply now sends new gains without landing. Stop motor / Space / Esc, leaving the tab or a lost link stop the motor; the Nano also cuts it past 35° (25° before firmware v1.15.1) or after 0.5 s without a line.

**Showcase (live PID):** Tests → **Showcase** flies the rocket with the motor on for filming and demos (firmware v1.15.0+, tuned defaults v1.16.0). Push it around: every push is scored (time back within ±2°, overshoot) and Hold shows the RMS tilt between pushes. Switch the loop live with keys 1–5: TVC off (motor on, nozzle straight), P only, PD, PID (tuned) or Custom sliders, and the throttle with Up / Down (25–80 %; above 60 % only with the kill switch wired). **F** opens a full-screen clean view for recording. Space / Esc / leaving the tab stop the motor; the Nano cuts it past 35° or after 0.5 s without a line. In TVC off a top-heavy rocket falls until that cut.

Without the visualizer, type the same commands into the Serial Monitor (115200, newline): `CAL`, `SET XC 92`, `LEVEL`, `PULSE X`, `SAVE`, `RUN`… The full list is at the top of the sketch.

## Visualizer

Three.js and Web Serial, with no build step.

- **Landing** (home page): a Starship-style ship from Mars orbit to touchdown: plasma entry, belly flop and flip on autopilot, then the TVC lands it from right after the flip. **Rig · live**: the real rocket's tilt and nozzle on the desk rig are added to the ship's attitude, so pushing the real rocket pushes the ship. **Simulated**: no hardware; the Nano's controller flies it, with gusts (**Gust** or G), a **TVC: Off** switch, **Pause** (Space) and **Auto-loop** for a booth.
- **Bench:** live 3D view of the rig from the Arduino, with readouts and a chart on the left and gimbal/link details on the right.

**Live:** https://eg-rocket-tvc.vercel.app (every push to `main` redeploys)

**Run locally:** the JS files are ES modules, so opening `index.html` straight from disk won't work. Serve the folder instead, then open http://localhost:8000 in Chrome or Edge:

```
cd visualizer
python -m http.server 8000
```

Click **Connect Arduino** (115200 baud), or use **Demo mode** or **Launch** without hardware.

## Versioning and releasing

Versions follow `MAJOR.MINOR.PATCH`: major for redesigns or serial-format changes, minor for features, patch for fixes. The firmware has its own version, since the board may be flashed with an older build. Drawings are released in numbered batches under `releases/`, with the revision letter on each sheet.

1. Merge the work into `main`.
2. Bump `VERSION` in `visualizer/main.js` (and `FW_VERSION` in the firmware if it changed).
3. Add an entry to `CHANGELOG.md`.
4. Tag and push: `git tag -a v2.1.0 -m "…"` then `git push origin main v2.1.0`.
