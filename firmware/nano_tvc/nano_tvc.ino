#include <Wire.h>
#include <EEPROM.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>
#include <Servo.h>

// TVC gimbal controller for the SLDP 45 desk-rig rocket.
//   IMU -> complementary filter -> PID per axis -> gimbal command (clamped to ±GMAX, slew-limited
//   to GRATE) -> servo pulse via the linkage ratio. Gains from docs/PROJECT_SUMMARY.md §7.
// Hardware: Arduino Nano + MPU6050 on the avionic sled (SLDP-AV-001) + 2 MG90S servos + the EDF's ESC on D3.
// The motor runs in the throttle / thrust-vector tests (calibration mode, the page steers the gimbal) and, from
// v1.15.0, in flight mode (the PID steers the gimbal; the gains scale with the real throttle). Unarmed, flight mode
// assumes full thrust so the gimbal still answers a hand tilt (Free-hand).
//
// Axes (rocket body frame, same as the drawings: z = rocket axis up, +X = toward the 2X M3 TVC mount
// screws at body 0°, +Y = 90° from that). Servos are named by the direction they tilt the nozzle:
//   X servo (D6)  tilts the nozzle toward ±X, correcting a lean toward ±X ("pitch" in the visualizer).
//                 It rotates the gimbal about drawing AXIS Y (inner gimbal, SLDP-TVC-001 item 2).
//   Y servo (D7)  tilts the nozzle toward ±Y, correcting a lean toward ±Y ("yaw" in the visualizer).
//                 It rotates the motor tube about drawing AXIS X (SLDP-TVC-001 item 3).
// The MPU6050 can be mounted in any orientation (it sits on the vertical breadboard of the sled):
// LEVEL detects which sensor axis points up the rocket, and SET ROT turns the sensor's X/Y about that
// axis so they line up with the rocket's X/Y. The visualizer's calibration does both for you.
//
// Calibration: Bench tab → Gimbal → Calibrate (the visualizer drives the commands below), or type
// them into the Serial Monitor at 115200 with a newline. Saved values live in EEPROM and survive
// power-off and re-uploads; the DEFAULTS block is only used until something is saved.
//
//   CAL               enter calibration: controller paused, servos held at centre, streams at 50 Hz
//                     CAL,<xServo>,<yServo>,<rawTiltX>,<rawTiltY>,<rateX>,<rateY>   (tilts in the rocket frame;
//                     rates in deg/s, gyro bias removed, same signs as the tilts; the two rates are v1.12.0+,
//                     for the thrust-vector test CT-5)
//   RUN               back to flight mode (also clears a tilt abort)
//   GET               print the config line:
//                     CFG,xc,yc,xd,yd,tx,ty,spgX,swap,<SAVED|UNSAVED|DEFAULT>,up,rot,spgY   (spgY: v1.11.0+)
//   SET <key> <val>   keys: XC YC (servo centre, deg)  XD YD (direction ±1)  TX TY (level trim, deg)
//                           SPGX SPGY (linkage ratio per servo: servo deg per gimbal deg; SPG sets both)
//                           SWAP (0/1: swap the D6/D7 roles)
//                           UP (sensor axis pointing up: 1/2/3 = X/Y/Z, negative = minus)
//                           ROT (0-3: turn the sensor's X/Y by 90° steps about the up axis)
//   LEVEL             rocket upright and still: detect the up axis, capture TX/TY
//   PULSE X|Y [deg]   (CAL only) move one servo the way the controller would for a lean toward +X/+Y
//   SWEEP CIRCLE|CORNERS|OFF   (CAL only) move both servos through the full +-GMAX, about 3 s, then back to centre;
//                     replies SWEEP,DONE when it ends or is stopped
//   GIM <x> <y> | GIM OFF  (CAL only) hold the gimbal at x, y gimbal degrees (clamped to +-GMAX), through the
//                     same conversion as flight (centre, direction, linkage ratio) at the GRATE slew limit.
//                     Replies GIM,<x>,<y> once it gets there. For the laser test (CT-1). OFF = GIM 0 0.
//   SAVE              write the config to EEPROM
//   LOAD              discard unsaved changes (reload EEPROM, or the defaults if nothing is saved)
//   DEFAULTS          load the DEFAULTS block (not saved until SAVE)
//   FREE ON|OFF       free-test mode on or off; replies FREE,ON or FREE,OFF
//
// Throttle test (CT-4, calibration mode only; the visualizer's Bench → Throttle panel drives these):
//   ARM               allow the motor to run (throttle must be 0). Replies with a THR status line.
//   ARM REST          (v1.13.0, CT-5 breakaway) the same, but for a rocket resting on a rig stop: the next IMU reading
//                     is kept as the rest attitude and the tilt cut becomes "moved more than REST_MOVE_CUT from rest"
//                     (THR,CUT,MOVE) instead of "beyond ABORT_TILT from upright". Replies ARM,REST,<tiltX>,<tiltY>
//                     (deg, after the level trim) then a THR status line; THR is refused until then. A rest lean beyond
//                     REST_MAX_TILT (not on the rig, or the IMU is wrong) disarms with ERR,ARM REST lean.
//   THR <pct>         target throttle 0..85 (capped at THROTTLE_CAP). Rises at THR_RAMP_UP, drops at once.
//                     Every line received counts as a heartbeat: the motor is cut if nothing arrives for THR_LINK_MS.
//   DISARM            motor to zero at once, disarmed.
//   Status, 5 Hz while armed and on every change:  THR,<ARMED|SAFE>,<target %>,<actual %>,<ESC µs>
//   Cuts (motor to zero, disarmed, then a SAFE status line):  THR,CUT,LINK | THR,CUT,TILT | THR,CUT,MOVE | THR,CUT,MODE
//     LINK = no serial line for THR_LINK_MS, TILT = beyond ABORT_TILT for 3 readings in a row,
//     MOVE = (ARM REST only) more than REST_MOVE_CUT from the rest attitude for 3 readings in a row,
//     MODE = CAL or RUN received (leaving or re-entering calibration).
//   The ESC sees ESC_MIN_US from the first moment of setup(), so it arms safely and never starts the fan on boot.
//   HB                heartbeat only, no reply (keeps the link watchdog fed while nothing else is being sent)
//
// Flight with the motor (v1.15.0; the visualizer's Tests → Recovery panel drives these):
//   ARM / THR / DISARM also work in flight mode: the PID steers the gimbal while the motor runs, with its gains scaled
//   by the real (ramped) throttle. Same 85 % cap, ramp and 0.5 s link watchdog. ARM is refused while FREE is on (it
//   turns the tilt abort off) or during a tilt abort. Cuts: THR,CUT,TILT beyond ABORT_TILT for 3 loops in a row,
//   THR,CUT,MODE on CAL / RUN / FREE ON. While armed in flight mode the telemetry runs at 50 Hz (20 Hz otherwise).
//   PID [kp kd ki]    set the flight gains (not saved: every power-up starts from KP_G / KD_G / KI_G); with no
//                     numbers just reports them. Replies PID,<kp>,<kd>,<ki>. Bounds: kp 0..10, kd 0..3, ki 0..3.
// Flight telemetry (both modes of v1.15.0): roll,xServo,yServo,tiltX,tiltY,rateX,rateY (rates in deg/s, v1.15.0+).
//
// ESC throttle-range calibration (calibration mode only, disarmed, 12 V OFF when starting):
//   ESCCAL HIGH       ESC signal to ESC_MAX_US (full throttle) so the ESC stores it as 100 % when it powers up.
//                     Replies ESCCAL,HIGH. Falls back to ESC_MIN_US by itself after ESCCAL_MAX_MS (ESCCAL,TIMEOUT),
//                     when no serial line arrives for THR_LINK_MS (ESCCAL,LINK), or on CAL / RUN / ARM (ESCCAL,MODE).
//   ESCCAL LOW        ESC signal back to ESC_MIN_US so the ESC stores it as 0 %. Replies ESCCAL,LOW.
//   DANGER: if the ESC is already powered and armed, ESCCAL HIGH is full throttle. Only start it with the 12 V off.
//
// Safety: the gimbal is always clamped to +-GMAX. Tilt beyond ABORT_TILT centres the gimbal and prints ABORT,TILT.
// It re-arms after the rocket is back within REARM_TILT for REARM_MS (prints ABORT,CLEAR), or on RUN.
// Free-test (FREE ON) is for tilting the rocket by hand: no tilt abort, gains x FREE_TEST_GAIN, same +-GMAX limit.
// It always starts off at power-up and is never saved.
// Motor safety: the motor can only run in calibration mode after ARM, never above THROTTLE_CAP, and is cut on a lost link,
// a tilt beyond ABORT_TILT or any mode change. After a cut it stays off until ARM. (FREE only affects flight mode.)

// Printed at boot; the visualizer shows it in the LINK table. Bump with CHANGELOG.md.
const char FW_VERSION[] = "1.16.2";

// ===================== DEFAULTS =====================
const int X_SERVO_PIN = 6;                  // v1.16.2: was D9 (D10 gave no signal on the rig Nano)
const int Y_SERVO_PIN = 7;                  // v1.16.2: was D10
const int ESC_PIN = 3;                      // ESC signal (white/yellow); ESC ground to Nano GND
const int ESC_MIN_US = 1000, ESC_MAX_US = 2000;   // ESC throttle range: 0 % and 100 %
const int   X_CENTER = 90, Y_CENTER = 90;   // servo angle with the nozzle dead straight (deg)
const int   X_DIR = 1, Y_DIR = 1;           // -1 if that servo pushes the wrong way
const float SERVO_PER_GIMBAL = 4.0;         // linkage ratio: servo degrees per gimbal degree (~4 for the K-9), both servos
const float TILT_X_TRIM = 0.0, TILT_Y_TRIM = 0.0;   // tilt the sensor reads when truly upright (deg)
const int8_t  UP_AXIS = 3;                  // sensor axis up the rocket: 1/2/3 = X/Y/Z, negative = minus
const uint8_t SENSOR_ROT = 0;               // sensor X/Y turned by ROT × 90° about the up axis
const int   SERVO_RANGE = 62;               // max servo travel either side of centre (deg). v1.14.1: was 45, which
                                            // capped the gimbal at 45/ratio (~7.4 deg at the measured X ratio 6.1);
                                            // 62 lets 10 deg x 6.1 = 61 deg through. Always kept inside 0..180.
// ====================================================

const int SERVO_MIN_US = 544, SERVO_MAX_US = 2400;   // Servo library's 0° and 180° pulses

Adafruit_MPU6050 mpu;
Servo xServo;
Servo yServo;
Servo esc;                                // the ESC takes a servo pulse: ESC_MIN_US = stop

// ---------- Controller (docs/PROJECT_SUMMARY.md §7) ----------
// Gimbal degrees per degree of tilt (and per °/s, and per °·s), tuned at THRUST_REF_G and scaled by
// THRUST_REF_G / current thrust so the loop behaves the same at any throttle. Starting values: tune on the rig.
const float KP_G  = 2.5;
const float KD_G  = 0.9;              // D term from the gyro rate, never from a differentiated angle.
                                      // v1.16.0: 0.55 -> 0.9, tuned on the rig (ST-2 Recovery, 12/12 at 50 %)
const float KI_G  = 0.3;
float kp = KP_G, kd = KD_G, ki = KI_G;    // live gains: PID command (v1.15.0), reset to the defaults at power-up
const float I_MAX = 6.0 * DEG_TO_RAD;     // integrator can add at most ±6° of gimbal (v1.16.0: was 2°, too little
                                          // to trim a steady lean: the rig settled 1-1.5° off upright)
const float I_ZONE = 3.0 * DEG_TO_RAD;    // v1.16.1: the integrator only charges within ±3° of upright, so holding the
                                          // rocket tipped (or a push) doesn't wind it up into an overshoot on release
const float THRUST_MAX_G = 220.0;         // EDF static thrust at full throttle (QX 30 mm @ 11.1 V)
const float THRUST_REF_G = 150.0;
const float GMAX  = 10.0 * DEG_TO_RAD;    // gimbal travel (v1.14.0: was 8; the mount clears X +10/-15, Y +-15).
                                          // 10 deg x the ~4:1 linkage = 40 deg of servo, inside SERVO_RANGE.
const float GRATE = 60.0 * DEG_TO_RAD;    // gimbal slew-rate limit (rad/s)
const float ABORT_TILT = 35.0 * DEG_TO_RAD;   // v1.15.1: was 25; the rig recovers from 23° at 50 %
const float REST_MOVE_CUT = 12.0 * DEG_TO_RAD;   // ARM REST: motor cut when this far from the rest attitude
const float REST_MAX_TILT = 40.0 * DEG_TO_RAD;   // ARM REST: refuse a rest lean beyond this (rig stops are at ±30°)
const float REARM_TILT = 5.0 * DEG_TO_RAD;
const unsigned long REARM_MS = 1000;
const float FREE_TEST_GAIN = 0.5;         // free-test only: multiplies Kp, Kd and Ki
const float THROTTLE_CAP = 0.85;          // for the ESC (EDF draws ~11 A at full throttle, supply is 10 A)
const float THR_RAMP_UP = 0.5;            // throttle rise limit (fraction per second): 0 → 85 % in 1.7 s
const unsigned long THR_LINK_MS = 500;    // motor cut when no serial line arrives for this long
const unsigned long THR_REPORT_MS = 200;  // THR status line rate while armed
const unsigned long ESCCAL_MAX_MS = 15000; // ESC calibration: longest the full-throttle signal is held

// No motor yet: run as if the engine is at full throttle so the gimbal always steers.
float throttle = 1.0;

// Complementary filter: trust the gyro short-term, the accelerometer long-term
const float ALPHA = 0.98;

// Telemetry: true = servo angles (90 = neutral), matches the visualizer's default
// "Data is servo angles" checkbox. false = vehicle attitude in degrees (untick that box).
const bool TELEMETRY_SERVO = true;

const unsigned long LOOP_US = 10000;      // 100 Hz control loop
const unsigned long TELEMETRY_MS = 50;    // 20 Hz serial output
const unsigned long FLY_TELEMETRY_MS = 20;   // 50 Hz while the motor is armed in flight mode (Recovery test)
const unsigned long CAL_TELEMETRY_MS = 20;   // 50 Hz in calibration mode (the CT-5 kicks last ~0.4 s)

// ---------- Config (EEPROM-backed) ----------
struct Config {
  uint16_t magic;
  int16_t  xCenter, yCenter;
  int8_t   xDir, yDir;
  float    tiltXTrim, tiltYTrim, servoPerGimbal;   // servoPerGimbal = X servo's linkage ratio
  uint8_t  swapPins;
  int8_t   up;      // ±1..3
  uint8_t  rot;     // 0..3
  float    servoPerGimbalY;                       // Y servo's linkage ratio (v1.11.0+)
};
const uint16_t CFG_MAGIC = 0x7C14;        // v1.11.0: servoPerGimbalY appended
const uint16_t CFG_MAGIC_V13 = 0x7C13;    // v1.3.0–v1.10.0 layout (no servoPerGimbalY): migrated on load, Y = X
Config cfg;
bool cfgSaved = false;   // cfg came from / matches EEPROM
bool cfgDirty = false;   // changed since last load/save

void loadDefaults() {
  cfg.magic = CFG_MAGIC;
  cfg.xCenter = X_CENTER; cfg.yCenter = Y_CENTER;
  cfg.xDir = X_DIR; cfg.yDir = Y_DIR;
  cfg.tiltXTrim = TILT_X_TRIM; cfg.tiltYTrim = TILT_Y_TRIM;
  cfg.servoPerGimbal = cfg.servoPerGimbalY = SERVO_PER_GIMBAL;
  cfg.swapPins = 0;
  cfg.up = UP_AXIS; cfg.rot = SENSOR_ROT;
}

bool cfgValid(const Config &c) {
  return c.magic == CFG_MAGIC &&
         c.xCenter >= 45 && c.xCenter <= 135 && c.yCenter >= 45 && c.yCenter <= 135 &&
         (c.xDir == 1 || c.xDir == -1) && (c.yDir == 1 || c.yDir == -1) &&
         fabs(c.tiltXTrim) <= 45 && fabs(c.tiltYTrim) <= 45 &&
         c.servoPerGimbal >= 0.2 && c.servoPerGimbal <= 8 &&
         c.servoPerGimbalY >= 0.2 && c.servoPerGimbalY <= 8 && c.swapPins <= 1 &&
         c.up != 0 && abs(c.up) <= 3 && c.rot <= 3;
}

void loadConfig() {
  Config c;
  EEPROM.get(0, c);
  // An older save has the same fields minus servoPerGimbalY: keep it and use the X ratio for Y until the next SAVE
  if (c.magic == CFG_MAGIC_V13) { c.magic = CFG_MAGIC; c.servoPerGimbalY = c.servoPerGimbal; }
  if (cfgValid(c)) { cfg = c; cfgSaved = true; }
  else { loadDefaults(); cfgSaved = false; }
  cfgDirty = false;
}

void saveConfig() {
  cfg.magic = CFG_MAGIC;
  EEPROM.put(0, cfg);
  cfgSaved = true; cfgDirty = false;
}

// A comma, then a value: the status and telemetry lines are built from these (one call each keeps flash small)
void cf(float v, uint8_t d) { Serial.print(','); Serial.print(v, d); }
void ci(long v) { Serial.print(','); Serial.print(v); }
void cs(const char *t) { Serial.print(','); Serial.print(t); }

// ERR,<what>: every refusal and bad command
void err(const __FlashStringHelper *m) { Serial.print(F("ERR,")); Serial.println(m); }

void printConfig() {
  Serial.print(F("CFG,"));
  Serial.print(cfg.xCenter); ci(cfg.yCenter);
  ci(cfg.xDir); ci(cfg.yDir);
  cf(cfg.tiltXTrim, 2); cf(cfg.tiltYTrim, 2);
  cf(cfg.servoPerGimbal, 2);
  ci(cfg.swapPins);
  cs(cfgDirty ? "UNSAVED" : cfgSaved ? "SAVED" : "DEFAULT");
  ci(cfg.up); ci(cfg.rot);
  cf(cfg.servoPerGimbalY, 2); Serial.println();
}

// Servo pulse for an angle in degrees (fractional degrees are kept: ~10 µs per degree)
int servoUs(float deg) {
  return SERVO_MIN_US + (int)(deg * (SERVO_MAX_US - SERVO_MIN_US) / 180.0 + 0.5);
}

void attachServos() {
  xServo.detach(); yServo.detach();
  xServo.attach(cfg.swapPins ? Y_SERVO_PIN : X_SERVO_PIN, SERVO_MIN_US, SERVO_MAX_US);
  yServo.attach(cfg.swapPins ? X_SERVO_PIN : Y_SERVO_PIN, SERVO_MIN_US, SERVO_MAX_US);
  xServo.writeMicroseconds(servoUs(cfg.xCenter));
  yServo.writeMicroseconds(servoUs(cfg.yCenter));
}

// ---------- State ----------
float tiltX = 0, tiltY = 0, roll = 0;     // attitude (rad), 0 = upright
float gx = 0, gy = 0;                     // gimbal angles (rad)
float ix = 0, iy = 0;                     // integrators (rad·s)
float biasX = 0, biasY = 0, biasZ = 0;    // gyro bias, sensor frame (rad/s)
unsigned long lastLoop = 0, lastTelemetry = 0;
bool aborted = false;
bool freeTest = false;                    // never saved: every power-up starts with the abort armed
unsigned long uprightSince = 0;

bool calMode = false;
char pulseAxis = 0;                       // 'X' / 'Y' while a PULSE is running
int pulseDeg = 15;
unsigned long pulseEnd = 0;
char sweepMode = 0;                       // 'C' circle / 'K' corners while a SWEEP is running
unsigned long sweepStart = 0;
const unsigned long SWEEP_TURN_MS = 1500, SWEEP_RAMP_MS = 300;   // circle: 2 turns, radius eased in and out
const unsigned long SWEEP_CORNER_MS = 350;                       // corners: 8 moves, held this long each
bool gimOn = false;                       // GIM: holding a commanded gimbal angle (laser test)
bool gimReported = true;                  // GIM,<x>,<y> already sent for the current target
float gimTX = 0, gimTY = 0;               // target gimbal angles (deg)
float gimX = 0, gimY = 0;                 // gimbal angles now on the servos (deg), slewed toward the target
unsigned long gimLastMs = 0;
bool motorArmed = false;                  // throttle test: ARM received and no cut since
float thrTarget = 0, thrNow = 0;          // throttle (0..1): commanded, and what the ESC gets after the ramp
unsigned long lastRxMs = 0;               // last complete serial line (motor heartbeat)
unsigned long thrLastMs = 0, thrReportMs = 0;
uint8_t tiltHits = 0;                     // consecutive over-tilt readings while armed
bool restMode = false, restPending = false;  // ARM REST: tilt cut measured from the rest attitude (restX, restY)
float restX = 0, restY = 0;               // rest attitude (rad, after the level trim)
bool escCalHigh = false;                  // ESCCAL HIGH: sending ESC_MAX_US for the ESC's range calibration
unsigned long escCalStart = 0;

// ---------- Sensor frame -> rocket frame ----------
// up = ±(axis index + 1); the other two sensor axes, in right-handed order, become rocket X0/Y0,
// then turned by rot × 90° about the up axis.
void toBody(float sx, float sy, float sz, float b[3]) {
  float s[3] = { sx, sy, sz };
  int i = abs(cfg.up) - 1;
  float sg = cfg.up > 0 ? 1 : -1;
  float x0 = s[(i + 1) % 3], y0 = sg * s[(i + 2) % 3];
  b[2] = sg * s[i];
  switch (cfg.rot) {
    case 0:  b[0] = x0;  b[1] = y0;  break;
    case 1:  b[0] = y0;  b[1] = -x0; break;
    case 2:  b[0] = -x0; b[1] = -y0; break;
    default: b[0] = -y0; b[1] = x0;  break;
  }
}

// Tilt from gravity in the rocket frame: positive = top leaning toward +X / +Y
float tiltFromX(const float b[3]) { return atan2(-b[0], b[2]); }
float tiltFromY(const float b[3]) { return atan2(-b[1], b[2]); }
void bodyAccel(const sensors_event_t &a, float b[3]) { toBody(a.acceleration.x, a.acceleration.y, a.acceleration.z, b); }
float accelTiltX(const float b[3]) { return tiltFromX(b) - cfg.tiltXTrim * DEG_TO_RAD; }
float accelTiltY(const float b[3]) { return tiltFromY(b) - cfg.tiltYTrim * DEG_TO_RAD; }

void seedAttitude() {
  sensors_event_t a, g, temp;
  mpu.getEvent(&a, &g, &temp);
  float b[3]; bodyAccel(a, b);
  tiltX = accelTiltX(b);
  tiltY = accelTiltY(b);
  gx = gy = 0; ix = iy = 0;
  aborted = false; uprightSince = 0;
}

void calibrateGyro() {
  // Keep the rocket still during startup
  const int N = 500;
  sensors_event_t a, g, temp;
  for (int i = 0; i < N; i++) {
    mpu.getEvent(&a, &g, &temp);
    biasX += g.gyro.x; biasY += g.gyro.y; biasZ += g.gyro.z;
    delay(2);
  }
  biasX /= N; biasY /= N; biasZ /= N;
  seedAttitude();
}

// One axis of the controller. Positive tilt -> positive gimbal (the nozzle tilts the same way,
// so the thrust pushes the base back under the rocket).
void gimbalStep(float angle, float rate, float &g, float &integ, float dt) {
  if (aborted) { g = 0; integ = 0; return; }          // centre at once
  float step = GRATE * dt;
  if (throttle > 0.05) {
    float scale = THRUST_REF_G / max(THRUST_MAX_G * throttle, 50.0f);
    if (freeTest) scale *= FREE_TEST_GAIN;
    if (ki > 0) { if (fabs(angle) < I_ZONE) integ = constrain(integ + angle * dt, -I_MAX / ki, I_MAX / ki); }
    else integ = 0;
    float cmd = constrain(scale * (kp * angle + kd * rate + ki * integ), -GMAX, GMAX);
    g += constrain(cmd - g, -step, step);
  } else {
    integ = 0;
    g += constrain(-g, -step, step);   // engine off: nozzle re-centres
  }
}

float servoDeg(float g, int dir, int center, float spg) {
  float a = center + dir * g * RAD_TO_DEG * spg;
  return constrain(a, max(0, center - SERVO_RANGE), min(180, center + SERVO_RANGE));   // safe servo limits
}

void checkAbort() {
  if (freeTest) return;
  float tilt = max(fabs(tiltX), fabs(tiltY));
  if (!aborted) {
    if (tilt > ABORT_TILT) { aborted = true; uprightSince = 0; Serial.println(F("ABORT,TILT")); }
    return;
  }
  if (tilt > REARM_TILT) { uprightSince = 0; return; }
  if (!uprightSince) uprightSince = millis() | 1;
  else if (millis() - uprightSince >= REARM_MS) { aborted = false; uprightSince = 0; Serial.println(F("ABORT,CLEAR")); }
}

// ---------- Motor (throttle test) ----------
int escUs(float t) { return ESC_MIN_US + (int)(constrain(t, 0.0f, THROTTLE_CAP) * (ESC_MAX_US - ESC_MIN_US) + 0.5); }

void printThr() {
  Serial.print(F("THR,")); Serial.print(motorArmed ? "ARMED" : "SAFE"); cf(thrTarget * 100, 1); cf(thrNow * 100, 1); ci(escUs(thrNow)); Serial.println();
}

void motorCut(const char *why) {
  bool was = motorArmed || thrNow > 0;
  motorArmed = false; thrTarget = thrNow = 0; tiltHits = 0;  restMode = restPending = false;
  esc.writeMicroseconds(ESC_MIN_US);
  if (!was) return;
  Serial.print(F("THR,CUT,")); Serial.println(why);
  printThr();
}

void escCalEnd(const char *why) {
  if (!escCalHigh) return;
  escCalHigh = false;
  esc.writeMicroseconds(ESC_MIN_US);
  Serial.print(F("ESCCAL,")); Serial.println(why);
}

// Every loop, in both modes: watchdog, ramp, ESC pulse, status line
void motorUpdate() {
  unsigned long now = millis();
  if (escCalHigh) {
    if (now - lastRxMs > THR_LINK_MS) escCalEnd("LINK");
    else if (now - escCalStart > ESCCAL_MAX_MS) escCalEnd("TIMEOUT");
    else { esc.writeMicroseconds(ESC_MAX_US); return; }
  }
  if (motorArmed && now - lastRxMs > THR_LINK_MS) motorCut("LINK");
  float dt = (now - thrLastMs) * 1e-3;
  thrLastMs = now;
  if (!motorArmed) thrTarget = 0;
  if (thrTarget <= thrNow) thrNow = thrTarget;
  else thrNow = min(thrTarget, thrNow + THR_RAMP_UP * dt);
  esc.writeMicroseconds(escUs(thrNow));
  if (motorArmed && now - thrReportMs >= THR_REPORT_MS) { thrReportMs = now; printThr(); }
}

// ---------- Serial commands ----------
char cmdBuf[40];
byte cmdLen = 0;

void endGim() { gimOn = false; gimX = gimY = gimTX = gimTY = 0; gimReported = true; }

// Strict number: the whole token must parse. [+-]digits[.digits], no exponent (the page never sends one).
// Hand-written instead of strtod/atof: saves ~600 bytes of flash, which is nearly full.
bool parseNum(const char *s, float &out) {
  if (!s) return false;
  bool neg = *s == '-';
  if (*s == '-' || *s == '+') s++;
  float v = 0, scale = 0;
  bool any = false;
  for (; *s; s++) {
    if (*s >= '0' && *s <= '9') { any = true; if (scale) { v += (*s - '0') * scale; scale *= 0.1f; } else v = v * 10 + (*s - '0'); }
    else if (*s == '.' && !scale) scale = 0.1f;
    else return false;
  }
  if (!any || v > 1e6) return false;
  out = neg ? -v : v;
  return true;
}

void endSweep() {
  if (!sweepMode) return;
  sweepMode = 0;
  Serial.println(F("SWEEP,DONE"));
}

void runCommand(char *line) {
  for (char *p = line; *p; p++) *p = toupper(*p);
  char *cmd = strtok(line, " ");
  if (!cmd) return;
  char *arg1 = strtok(NULL, " ");
  char *arg2 = strtok(NULL, " ");

  if (!strcmp(cmd, "HB")) return;   // heartbeat: receiving it was enough
  if (!strcmp(cmd, "CAL")) {
    motorCut("MODE"); escCalEnd("MODE");
    calMode = true; pulseAxis = 0; endSweep(); endGim();
    xServo.writeMicroseconds(servoUs(cfg.xCenter)); yServo.writeMicroseconds(servoUs(cfg.yCenter));
    Serial.println(F("CAL,ON"));
    printConfig();
  } else if (!strcmp(cmd, "RUN")) {
    motorCut("MODE"); escCalEnd("MODE");
    calMode = false; pulseAxis = 0; endSweep(); endGim();
    seedAttitude();
    lastLoop = micros();
    Serial.println(F("CAL,OFF"));
  } else if (!strcmp(cmd, "GET")) {
    printConfig();
  } else if (!strcmp(cmd, "SET") && arg1 && arg2) {
    float v;
    if (!parseNum(arg2, v)) { err(F("SET <key> <number>")); return; }
    if      (!strcmp(arg1, "XC"))   cfg.xCenter = constrain((int)round(v), 45, 135);
    else if (!strcmp(arg1, "YC"))   cfg.yCenter = constrain((int)round(v), 45, 135);
    else if (!strcmp(arg1, "XD"))   cfg.xDir = v < 0 ? -1 : 1;
    else if (!strcmp(arg1, "YD"))   cfg.yDir = v < 0 ? -1 : 1;
    else if (!strcmp(arg1, "TX"))   cfg.tiltXTrim = constrain(v, -45, 45);
    else if (!strcmp(arg1, "TY"))   cfg.tiltYTrim = constrain(v, -45, 45);
    else if (!strcmp(arg1, "SPG"))  cfg.servoPerGimbal = cfg.servoPerGimbalY = constrain(v, 0.2, 8);
    else if (!strcmp(arg1, "SPGX")) cfg.servoPerGimbal = constrain(v, 0.2, 8);
    else if (!strcmp(arg1, "SPGY")) cfg.servoPerGimbalY = constrain(v, 0.2, 8);
    else if (!strcmp(arg1, "SWAP")) { cfg.swapPins = v != 0; attachServos(); }
    else if (!strcmp(arg1, "UP")) {
      int u = (int)round(v);
      if (u == 0 || abs(u) > 3) { err(F("UP 1..3 or -1..-3")); return; }
      if (u != cfg.up) cfg.rot = 0;
      cfg.up = u;
    }
    else if (!strcmp(arg1, "ROT")) {
      // The trims are stored in the rocket frame, so they turn with it: each +1 step, X takes Y and Y takes -X.
      uint8_t r = (((int)round(v)) % 4 + 4) % 4;
      for (uint8_t n = (r + 4 - cfg.rot) % 4; n > 0; n--) {
        float t = cfg.tiltXTrim;
        cfg.tiltXTrim = cfg.tiltYTrim;
        cfg.tiltYTrim = -t;
      }
      cfg.rot = r;
    }
    else { err(F("unknown key")); return; }
    cfgDirty = true;
    printConfig();
  } else if (!strcmp(cmd, "LEVEL")) {
    // Average the accelerometer, find which sensor axis carries gravity (= up the rocket), then trim.
    sensors_event_t a, g, temp;
    float s[3] = { 0, 0, 0 };
    for (int i = 0; i < 100; i++) {
      mpu.getEvent(&a, &g, &temp);
      s[0] += a.acceleration.x; s[1] += a.acceleration.y; s[2] += a.acceleration.z;
      delay(5);
    }
    int k = 0;
    for (int i = 1; i < 3; i++) if (fabs(s[i]) > fabs(s[k])) k = i;
    int u = (s[k] > 0 ? 1 : -1) * (k + 1);
    if (u != cfg.up) { cfg.up = u; cfg.rot = 0; }
    float b[3]; toBody(s[0], s[1], s[2], b);
    cfg.tiltXTrim = constrain(tiltFromX(b) * RAD_TO_DEG, -45, 45);
    cfg.tiltYTrim = constrain(tiltFromY(b) * RAD_TO_DEG, -45, 45);
    cfgDirty = true;
    printConfig();
  } else if (!strcmp(cmd, "PULSE") && arg1) {
    if (!calMode) { err(F("PULSE needs CAL")); return; }
    if (arg1[0] != 'X' && arg1[0] != 'Y') { err(F("PULSE X or Y")); return; }
    endSweep(); endGim();
    pulseAxis = arg1[0];
    pulseDeg = arg2 ? constrain(atoi(arg2), 3, 30) : 15;
    pulseEnd = millis() + 1200;
  } else if (!strcmp(cmd, "SWEEP") && arg1) {
    if (!calMode) { err(F("SWEEP needs CAL")); return; }
    if (!strcmp(arg1, "OFF")) { endSweep(); return; }
    if (strcmp(arg1, "CIRCLE") && strcmp(arg1, "CORNERS")) { err(F("SWEEP CIRCLE|CORNERS|OFF")); return; }
    pulseAxis = 0; endGim();
    sweepMode = arg1[1] == 'I' ? 'C' : 'K';
    sweepStart = millis();
  } else if (!strcmp(cmd, "GIM") && arg1) {
    if (!calMode) { err(F("GIM needs CAL")); return; }
    float x = 0, y = 0;   // GIM OFF = slew back to centre (same as GIM 0 0)
    if (strcmp(arg1, "OFF") && (!parseNum(arg1, x) || !parseNum(arg2, y))) { err(F("GIM <x> <y>")); return; }
    const float lim = GMAX * RAD_TO_DEG;
    pulseAxis = 0; endSweep();
    if (!gimOn) { gimOn = true; gimX = gimY = 0; gimLastMs = millis(); }   // CAL holds the servos at centre
    gimTX = constrain(x, -lim, lim); gimTY = constrain(y, -lim, lim);
    gimReported = false;
  } else if (!strcmp(cmd, "ARM")) {
    bool rest = arg1 && !strcmp(arg1, "REST");
    if (!calMode && rest) { err(F("ARM REST needs CAL")); return; }
    if (!calMode && freeTest) { err(F("ARM with FREE ON")); return; }   // FREE turns the tilt abort off
    if (!calMode && aborted) { err(F("ARM during ABORT")); return; }
    if (escCalHigh) { escCalEnd("MODE"); err(F("ARM during ESCCAL")); return; }
    if (!motorArmed) { motorArmed = true; thrTarget = thrNow = 0; tiltHits = 0; }
    else if (rest != restMode && thrTarget > 0) { err(F("ARM change needs THR 0")); return; }
    restMode = rest; restPending = rest;   // ARM REST: the CAL telemetry step keeps the next reading as the rest
    thrReportMs = millis();
    if (!rest) printThr();
  } else if (!strcmp(cmd, "THR") && arg1) {
    float v;
    if (!motorArmed) { err(F("THR needs ARM")); return; }
    if (!parseNum(arg1, v) || v < 0) { err(F("THR <percent>")); return; }
    if (restPending && v > 0) { err(F("THR before ARM,REST")); return; }
    float t = constrain(v / 100.0f, 0.0f, THROTTLE_CAP);
    if (t != thrTarget) { thrTarget = t; printThr(); }
  } else if (!strcmp(cmd, "ESCCAL") && arg1) {
    if (!strcmp(arg1, "LOW") || !strcmp(arg1, "OFF")) {
      escCalHigh = false; esc.writeMicroseconds(ESC_MIN_US);
      Serial.println(F("ESCCAL,LOW"));
    } else if (!strcmp(arg1, "HIGH")) {
      if (!calMode) { err(F("ESCCAL needs CAL")); return; }
      if (motorArmed || thrNow > 0) { err(F("ESCCAL needs DISARM")); return; }
      escCalHigh = true; escCalStart = millis();
      esc.writeMicroseconds(ESC_MAX_US);
      Serial.println(F("ESCCAL,HIGH"));
    } else err(F("ESCCAL HIGH or LOW"));
  } else if (!strcmp(cmd, "DISARM")) {
    motorArmed = false; thrNow = 0;
    motorCut("");                       // prints nothing: already disarmed and stopped
    printThr();
  } else if (!strcmp(cmd, "PID")) {
    float a, b, c;
    if (arg1) {
      char *arg3 = strtok(NULL, " ");
      if (!parseNum(arg1, a) || !parseNum(arg2, b) || !parseNum(arg3, c)) { err(F("PID <kp> <kd> <ki>")); return; }
      kp = constrain(a, 0, 10); kd = constrain(b, 0, 3); ki = constrain(c, 0, 3);
      ix = iy = 0;
    }
    Serial.print(F("PID,")); Serial.print(kp, 3); cf(kd, 3); cf(ki, 3); Serial.println();
  } else if (!strcmp(cmd, "SAVE")) {
    saveConfig();
    printConfig();
  } else if (!strcmp(cmd, "LOAD")) {
    loadConfig(); attachServos();
    printConfig();
  } else if (!strcmp(cmd, "DEFAULTS")) {
    loadDefaults(); cfgDirty = true; attachServos();
    printConfig();
  } else if (!strcmp(cmd, "FREE") && arg1 && (!strcmp(arg1, "ON") || !strcmp(arg1, "OFF"))) {
    freeTest = !strcmp(arg1, "ON");
    if (freeTest) motorCut("MODE");      // no motor without the tilt abort
    aborted = false; uprightSince = 0;   // switching on releases a held abort; switching off re-checks the tilt
    Serial.println(freeTest ? "FREE,ON" : "FREE,OFF");
  } else {
    err(F("unknown command"));
  }
}

void pollSerial() {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\n' || c == '\r') {
      if (cmdLen) { cmdBuf[cmdLen] = 0; lastRxMs = millis(); runCommand(cmdBuf); cmdLen = 0; }
    } else if (cmdLen < sizeof(cmdBuf) - 1) {
      cmdBuf[cmdLen++] = c;
    }
  }
}

// ---------- Calibration loop ----------
void calLoop() {
  if (pulseAxis && (long)(millis() - pulseEnd) >= 0) pulseAxis = 0;
  // A pulse imitates the controller's response to a lean toward +X/+Y: the gimbal angle has
  // the same sign as the tilt, so the servo goes centre + dir*deg.
  int xa = cfg.xCenter + (pulseAxis == 'X' ? cfg.xDir * pulseDeg : 0);
  int ya = cfg.yCenter + (pulseAxis == 'Y' ? cfg.yDir * pulseDeg : 0);
  if (sweepMode) {
    // Both axes move together, each limited to +-GMAX like the controller, whatever the linkage ratio
    const float ampX = min(GMAX * RAD_TO_DEG * cfg.servoPerGimbal, (float)SERVO_RANGE);
    const float ampY = min(GMAX * RAD_TO_DEG * cfg.servoPerGimbalY, (float)SERVO_RANGE);
    float ux = 0, uy = 0;
    unsigned long t = millis() - sweepStart;
    if (sweepMode == 'C') {
      const unsigned long total = 2 * SWEEP_TURN_MS;
      if (t < total) {
        float r = min(1.0f, min((float)t, (float)(total - t)) / SWEEP_RAMP_MS);
        float a = TWO_PI * t / SWEEP_TURN_MS;
        ux = r * cos(a); uy = r * sin(a);
      } else endSweep();
    } else {
      static const int8_t CORNERS[4][2] = { {1, 1}, {-1, -1}, {1, -1}, {-1, 1} };   // across the diagonals
      unsigned long i = t / SWEEP_CORNER_MS;
      if (i < 8) { ux = CORNERS[i % 4][0]; uy = CORNERS[i % 4][1]; }
      else endSweep();
    }
    xa = cfg.xCenter + (int)round(cfg.xDir * ampX * ux);
    ya = cfg.yCenter + (int)round(cfg.yDir * ampY * uy);
  }
  float xs = xa, ys = ya;
  if (gimOn) {
    // Slew toward the target at GRATE, then convert exactly as the flight loop does (fractional degrees kept)
    unsigned long now = millis();
    float step = GRATE * RAD_TO_DEG * (now - gimLastMs) * 1e-3;
    gimLastMs = now;
    gimX += constrain(gimTX - gimX, -step, step);
    gimY += constrain(gimTY - gimY, -step, step);
    if (fabs(gimTX - gimX) < 1e-3) gimX = gimTX;
    if (fabs(gimTY - gimY) < 1e-3) gimY = gimTY;
    xs = servoDeg(gimX * DEG_TO_RAD, cfg.xDir, cfg.xCenter, cfg.servoPerGimbal);
    ys = servoDeg(gimY * DEG_TO_RAD, cfg.yDir, cfg.yCenter, cfg.servoPerGimbalY);
    xa = (int)round(xs); ya = (int)round(ys);
    if (!gimReported && gimX == gimTX && gimY == gimTY) {
      gimReported = true;
      Serial.print(F("GIM,")); Serial.print(gimX, 2); cf(gimY, 2); Serial.println();
    }
  }
  xServo.writeMicroseconds(servoUs(xs));
  yServo.writeMicroseconds(servoUs(ys));

  if (millis() - lastTelemetry >= CAL_TELEMETRY_MS) {
    lastTelemetry = millis();
    sensors_event_t a, g, temp;
    mpu.getEvent(&a, &g, &temp);
    float b[3]; bodyAccel(a, b);
    float w[3]; toBody(g.gyro.x - biasX, g.gyro.y - biasY, g.gyro.z - biasZ, w);   // body rates, as in the flight loop
    // Throttle test: cut the motor if the rocket leans past the abort angle (3 readings in a row, so one
    // vibration spike doesn't trip it)
    // ARM REST: the first reading is the rest attitude, and the cut is measured from it.
    if (motorArmed && restPending) {
      restPending = false;
      restX = accelTiltX(b); restY = accelTiltY(b);
      if (max(fabs(restX), fabs(restY)) > REST_MAX_TILT) {
        motorArmed = false; restMode = false;
        err(F("ARM REST lean")); printThr();
      } else {
        Serial.print(F("ARM,REST,")); Serial.print(restX * RAD_TO_DEG, 2); cf(restY * RAD_TO_DEG, 2); Serial.println();
        printThr();
      }
    } else if (motorArmed && restMode) {
      if (max(fabs(accelTiltX(b) - restX), fabs(accelTiltY(b) - restY)) > REST_MOVE_CUT) { if (++tiltHits >= 3) motorCut("MOVE"); }
      else tiltHits = 0;
    } else if (motorArmed) {
      if (max(fabs(accelTiltX(b)), fabs(accelTiltY(b))) > ABORT_TILT) { if (++tiltHits >= 3) motorCut("TILT"); }
      else tiltHits = 0;
    }
    Serial.print(F("CAL,"));
    Serial.print(xa); ci(ya);
    cf(tiltFromX(b) * RAD_TO_DEG, 2); cf(tiltFromY(b) * RAD_TO_DEG, 2);
    cf(w[1] * RAD_TO_DEG, 1);                                   // rateX: lean toward X (as in the flight loop)
    cf(-w[0] * RAD_TO_DEG, 1); Serial.println();                // rateY
  }
}

void setup() {
  // ESC first: it must see zero throttle from power-up, before anything slow (serial wait, gyro calibration)
  esc.attach(ESC_PIN, ESC_MIN_US, ESC_MAX_US);
  esc.writeMicroseconds(ESC_MIN_US);
  Serial.begin(115200);
  while (!Serial) {
    delay(10);
  }
  Serial.print(F("TVC firmware v"));
  Serial.println(FW_VERSION);

  loadConfig();
  attachServos();   // centres the nozzle

  // Initialize MPU6050
  if (!mpu.begin()) {
    err(F("no MPU6050"));
    while (1) {
      delay(10);
    }
  }
  Wire.setClock(400000);

  mpu.setAccelerometerRange(MPU6050_RANGE_8_G);
  mpu.setGyroRange(MPU6050_RANGE_500_DEG);
  mpu.setFilterBandwidth(MPU6050_BAND_44_HZ);

  Serial.println(F("Calibrating gyro, keep still"));
  calibrateGyro();
  printConfig();
  Serial.println(F("FREE,OFF"));
  Serial.println(F("Ready"));
  lastLoop = micros();
}

void loop() {
  pollSerial();
  motorUpdate();
  if (calMode) { calLoop(); return; }

  unsigned long now = micros();
  if (now - lastLoop < LOOP_US) return;
  float dt = (now - lastLoop) * 1e-6;
  lastLoop = now;

  sensors_event_t a, g, temp;
  mpu.getEvent(&a, &g, &temp);
  float acc[3], w[3];
  bodyAccel(a, acc);
  toBody(g.gyro.x - biasX, g.gyro.y - biasY, g.gyro.z - biasZ, w);   // body rates (rad/s)

  float rateX    = w[1];      // lean toward X = rotation about the rocket's Y axis
  float rateY    = -w[0];     // lean toward Y = rotation about the rocket's X axis
  float rollRate = w[2];      // no magnetometer, so roll is gyro-only and will drift

  tiltX = ALPHA * (tiltX + rateX * dt) + (1 - ALPHA) * accelTiltX(acc);
  tiltY = ALPHA * (tiltY + rateY * dt) + (1 - ALPHA) * accelTiltY(acc);
  roll += rollRate * dt;

  checkAbort();
  // Motor in flight mode (v1.15.0): the gains follow the real throttle; unarmed, steer as if at full thrust
  throttle = motorArmed ? thrNow : 1.0;
  if (motorArmed) {
    if (max(fabs(tiltX), fabs(tiltY)) > ABORT_TILT) { if (++tiltHits >= 3) motorCut("TILT"); }
    else tiltHits = 0;
  }
  gimbalStep(tiltX, rateX, gx, ix, dt);
  gimbalStep(tiltY, rateY, gy, iy, dt);

  float xDeg = servoDeg(gx, cfg.xDir, cfg.xCenter, cfg.servoPerGimbal);
  float yDeg = servoDeg(gy, cfg.yDir, cfg.yCenter, cfg.servoPerGimbalY);

  // Move the servos
  xServo.writeMicroseconds(servoUs(xDeg));
  yServo.writeMicroseconds(servoUs(yDeg));

  // Send comma-separated values for the visualizer: roll,pitch(X),yaw(Y),tiltX,tiltY
  // Servo angles are sent relative to 90 so the visualizer's "90 = upright" still holds after trimming.
  if (millis() - lastTelemetry >= (motorArmed ? FLY_TELEMETRY_MS : TELEMETRY_MS)) {
    lastTelemetry = millis();
    Serial.print(roll * RAD_TO_DEG, 1);
    Serial.print(',');
    if (TELEMETRY_SERVO) {
      Serial.print(90 + (int)round(xDeg - cfg.xCenter));
      ci(90 + (int)round(yDeg - cfg.yCenter));
      cf(tiltX * RAD_TO_DEG, 2);
      cf(tiltY * RAD_TO_DEG, 2);
      cf(rateX * RAD_TO_DEG, 1);
      cf(rateY * RAD_TO_DEG, 1); Serial.println();
    } else {
      Serial.print(tiltX * RAD_TO_DEG, 1);
      cf(tiltY * RAD_TO_DEG, 1); Serial.println();
    }
  }
}
