"""Back-of-envelope numbers behind docs/handoff/part-a/ANALYSIS.md. Pure Python, no dependencies.

Run:  python part_a_numbers.py      (prints every number; the asserts at the bottom are the self-check)

Labels: M = measured (date/test), E = estimate (assumption stated next to it).
"""
from math import asin, atan2, cos, degrees, radians, sin, sqrt

# ---------------------------------------------------------------------------------------------------------------
# 1. CT-5 -X A/B/A (M, Dec 2). Torque = spec thrust x sin 8 deg x 190 mm, spec thrust = 220 g x t^2
#    (visualizer/vector.js thrustModel / analyse). The torque is taken at the back-dated onset throttle, not lift-off.
# ---------------------------------------------------------------------------------------------------------------
SPEC_G, LEVER_MM, CT5_DEG = 220.0, 190.0, 8.0
S = sin(radians(CT5_DEG)) * LEVER_MM                      # g.mm of torque per g of thrust at 8 deg (26.44 mm)
CT5 = {'taped': 153.0, 'open': 531.0, 'taped again': 219.0}   # g.mm (M)


def ct5_thrust(torque):
    return torque / S                                      # spec grams at onset


def onset_pct(torque):
    return 100.0 * sqrt(ct5_thrust(torque) / SPEC_G)


T_TAPED = (ct5_thrust(CT5['taped']) + ct5_thrust(CT5['taped again'])) / 2
T_OPEN = ct5_thrust(CT5['open'])
# Model: T*S = R + k*T  (R = rest-lean gravity + friction, same in all runs; k = disturbance torque per g of thrust,
# proportional to thrust like an intake/exhaust effect). E: k = 0 with the window taped.
DK = S * (1 - T_TAPED / T_OPEN)                            # mm: window-open disturbance per g of thrust
D_EQ = degrees(asin(DK / LEVER_MM))                        # same thing as an equivalent gimbal angle (deg)

# ---------------------------------------------------------------------------------------------------------------
# 2. Firmware v1.16.2 controller budget at 60 % (firmware/nano_tvc/nano_tvc.ino)
# ---------------------------------------------------------------------------------------------------------------
THR = 0.60
SCALE = 150.0 / max(220.0 * THR, 50.0)                     # THRUST_REF_G / thrust: gain scale (1.136)
KP, KI = 3.0, 0.6                                          # live gains (M, Dec 2 custom set)
I_MAX_GIMBAL = 6.0 * SCALE                                 # integrator can hold up to this many gimbal deg
P_PER_DEG = SCALE * KP                                     # gimbal deg per deg of tilt error
P_SATURATES_AT = 10.0 / P_PER_DEG                          # tilt error that pins the gimbal at GMAX 10 deg


def steady_tilt_error(gimbal_needed):
    """Steady tilt error left when a constant torque needs `gimbal_needed` deg of gimbal (integrator inside I_ZONE)."""
    return max(0.0, gimbal_needed - I_MAX_GIMBAL) / P_PER_DEG


# Torque per gimbal degree at 60 % (E: spec curve; the brief says spec reads ~40 % high)
T60_SPEC = SPEC_G * THR ** 2
T60_REAL = T60_SPEC / 1.4
TQ_PER_DEG_SPEC = T60_SPEC * sin(radians(1)) * LEVER_MM
TQ_PER_DEG_REAL = T60_REAL * sin(radians(1)) * LEVER_MM


def servo_limit_gimbal(centre, spg, side):
    """Commanded gimbal deg at which servoDeg() clips: constrain(a, max(0, c-62), min(180, c+62))."""
    lim = min(180, centre + 62) - centre if side > 0 else centre - max(0, centre - 62)
    return min(10.0, lim / spg)


# ---------------------------------------------------------------------------------------------------------------
# 3. Horn / pushrod non-linearity. Rod displacement = r (sin(phi0 + theta) - sin(phi0)), phi0 = horn angle off square
#    at the servo centre, theta = commanded servo swing. Gimbal = asin(displacement / R_gimbal). E: r/R = 1/SPG, i.e.
#    the measured linkage ratio is the small-angle ratio with the horn square. Past 90 deg (toggle) the rod reverses.
# ---------------------------------------------------------------------------------------------------------------
def physical_gimbal(cmd_deg, centre, square_at, spg):
    theta = cmd_deg * spg
    lo, hi = max(0, centre - 62), min(180, centre + 62)
    theta = min(max(theta, lo - centre), hi - centre)      # firmware servo clip
    phi0 = radians(centre - square_at)
    x = sin(phi0 + radians(theta)) - sin(phi0)
    return degrees(asin(max(-1.0, min(1.0, x / spg))))


def horn_case(centre, square_at, spg):
    up, down = physical_gimbal(10, centre, square_at, spg), physical_gimbal(-10, centre, square_at, spg)
    return up, down


# Horn tip reach (outward) vs swing, from the brief's protrude table at RATIO 4 (+-40 deg servo):
#   fixed horn tip R45.1, riding horn tip R49.6 (OD radius 39.3). E: horn turns in the radial-axial plane, square =
#   pointing axially, tip at HORN_TIP mm from the shaft.
OD_R, HORN_TIP = 39.3, 13.0


def horn_reach(r_at_40, swing_deg):
    r_shaft = r_at_40 - HORN_TIP * sin(radians(40))
    return r_shaft + HORN_TIP * sin(radians(min(swing_deg, 90)))


# ---------------------------------------------------------------------------------------------------------------
# 4. Intake areas (brief section 3 table) and plenum suction (E: Cd 0.6, fan 0.017 m^3/s at 60 %)
# ---------------------------------------------------------------------------------------------------------------
RHO, Q, CD = 1.2, 0.017, 0.6
A_VENTS, A_WIN_FREE, A_NOTCH, A_TAIL = 1410, 750, 1650, 3600          # mm^2
A_NOW = A_VENTS + A_WIN_FREE + A_NOTCH + A_TAIL
A_SEALED = A_NOW - A_WIN_FREE - A_NOTCH
A_SEALED_BIG_VENTS = A_SEALED - A_VENTS + 2560


def plenum_dp(area_mm2):
    v = Q / (CD * area_mm2 * 1e-6)
    return 0.5 * RHO * v * v


FAN_DYN_PA = 0.5 * RHO * 35.0 ** 2                                   # E: ~35 m/s jet (CFD peak 35.7 m/s)

# What the CT-5 number would need as a plain side-force at the window (E: lever 157 mm, the middle of 150-165)
WIN_LEVER = 157.0
F_WIN_G = DK * T60_REAL / WIN_LEVER                                    # grams-force at 60 % (real thrust)
V_JET = sqrt(F_WIN_G * 9.81e-3 / (RHO * A_WIN_FREE * 1e-6))            # if F = rho v^2 A
Q_FRAC = V_JET * A_WIN_FREE * 1e-6 / Q
# Same effect as an exhaust deflection at the nozzle (E: nozzle exit ~280 mm below the pivot, thrust line through it)
NOZZLE_MM = 280.0
EPS_EXHAUST = degrees(asin(DK / NOZZLE_MM))

# ---------------------------------------------------------------------------------------------------------------
# 5. Cover mass and balance (conformal.py printouts, E: solid PLA, modelled at RATIO 4)
# ---------------------------------------------------------------------------------------------------------------
COVERS = {'J (-X window)': (2.5, 42.0, 186.0), 'K (-Y notch)': (5.3, 40.0, 280.0)}   # g, centroid r mm, angle deg
MX = sum(m * r * cos(radians(a)) for m, r, a in COVERS.values())
MY = sum(m * r * sin(radians(a)) for m, r, a in COVERS.values())
M_LAT = sqrt(MX ** 2 + MY ** 2)
M_DIR = degrees(atan2(MY, MX)) % 360
ROCKET_G, PIVOT_Z, COVER_Z = 648.0, 235.0, 35.0                      # M Dec 1 mass; E pivot / cover heights


def cg_drop(added_g):
    return added_g * (PIVOT_Z - COVER_Z) / (ROCKET_G + added_g)


if __name__ == '__main__':
    print('1. CT-5 -X A/B/A')
    for k, v in CT5.items():
        print(f'   {k:12s} {v:5.0f} g.mm -> {ct5_thrust(v):5.1f} g spec thrust at onset ({onset_pct(v):4.1f} % throttle)')
    print(f'   window-open disturbance k = {DK:.1f} mm per g of thrust = {D_EQ:.1f} deg of gimbal at any throttle')
    print(f'   share of the 8 deg CT-5 authority used by the window: {100 * DK / S:.0f} %')
    print('2. Firmware at 60 %')
    print(f'   gain scale {SCALE:.3f}; P = {P_PER_DEG:.2f} gimbal deg per tilt deg; pins at {P_SATURATES_AT:.1f} deg error')
    print(f'   integrator holds up to {I_MAX_GIMBAL:.1f} gimbal deg; a 5 deg steady torque leaves '
          f'{steady_tilt_error(5):.2f} deg tilt error, 8 deg leaves {steady_tilt_error(8):.2f} deg')
    print(f'   torque per gimbal deg: {TQ_PER_DEG_SPEC:.0f} g.mm (spec) / {TQ_PER_DEG_REAL:.0f} g.mm (real, -40 %)')
    print(f'   servo clip, XC 123 SPG 6.1: up {servo_limit_gimbal(123, 6.1, 1):.2f} deg, '
          f'down {servo_limit_gimbal(123, 6.1, -1):.2f} deg; YC 120 SPG 5.5: up {servo_limit_gimbal(120, 5.5, 1):.2f}')
    print('3. Horn non-linearity (physical gimbal for a commanded +10 / -10 deg)')
    for label, c, sq, spg in (('X, square at 90, centre 100', 100, 90, 6.1), ('X, square at 90, centre 123', 123, 90, 6.1),
                              ('Y, square at 95, centre 95 ', 95, 95, 5.5), ('Y, square at 95, centre 120', 120, 95, 5.5)):
        up, down = horn_case(c, sq, spg)
        print(f'   {label}: +10 -> {up:5.1f} deg, -10 -> {down:6.1f} deg, weak/strong {min(abs(up), abs(down)) / max(abs(up), abs(down)):.2f}')
    for off in (0, 10, 20, 30):
        up, down = horn_case(90 + off, 90, 6.1)
        print(f'   horn {off:2d} deg off square at the centre: weak/strong {min(abs(up), abs(down)) / max(abs(up), abs(down)):.2f}')
    for name, r40 in (('fixed', 45.1), ('riding', 49.6)):
        print(f'   {name} horn tip: R{horn_reach(r40, 40):.1f} at 40 deg swing, R{horn_reach(r40, 61):.1f} at 61 deg, '
              f'R{horn_reach(r40, 90):.1f} at toggle ({horn_reach(r40, 61) - OD_R:.1f} / {horn_reach(r40, 90) - OD_R:.1f} mm past the OD)')
    print('4. Intake areas')
    print(f'   open now {A_NOW} mm2, sealed {A_SEALED} mm2, sealed + 12x56 vents {A_SEALED_BIG_VENTS} mm2')
    print(f'   plenum suction {plenum_dp(A_NOW):.1f} / {plenum_dp(A_SEALED):.1f} / {plenum_dp(A_SEALED_BIG_VENTS):.1f} Pa '
          f'vs ~{FAN_DYN_PA:.0f} Pa fan jet dynamic pressure')
    print(f'   CT-5 as a plain side force at the window: {F_WIN_G:.1f} g at 60 %, needs {V_JET:.1f} m/s through '
          f'{A_WIN_FREE} mm2 = {100 * Q_FRAC:.0f} % of the fan flow')
    print(f'   CT-5 as an exhaust deflection at the nozzle: {EPS_EXHAUST:.1f} deg')
    print('5. Covers')
    print(f'   lateral moment {M_LAT:.0f} g.mm toward {M_DIR:.0f} deg; CG drop {cg_drop(7.8):.1f} mm (covers), '
          f'{cg_drop(15.6):.1f} mm (covers + dummies)')

    # self-check: the numbers ANALYSIS.md quotes
    assert abs(S - 26.44) < 0.05
    assert 16 < onset_pct(CT5['taped']) < 17 and 30 < onset_pct(CT5['open']) < 31
    assert 4.5 < D_EQ < 6.0, D_EQ
    assert abs(SCALE - 1.136) < 0.002 and 6.7 < I_MAX_GIMBAL < 6.9
    assert steady_tilt_error(5) == 0.0
    assert abs(servo_limit_gimbal(123, 6.1, 1) - 57 / 6.1) < 1e-9
    up, down = horn_case(123, 90, 6.1)
    assert abs(up) < 0.6 * abs(down), (up, down)        # weak side well under the strong side at XC 123
    up0, down0 = horn_case(90, 90, 6.1)
    assert abs(abs(up0) - abs(down0)) < 1e-9            # square horn: symmetric
    assert A_NOW == 7410 and A_SEALED == 5010
    print('self-check OK')
