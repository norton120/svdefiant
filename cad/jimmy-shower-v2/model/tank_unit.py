"""Jimmy Shower V2 - tank unit, parametric build123d model.

    python model/tank_unit.py 18      # shower variant (18" spool)
    python model/tank_unit.py 12      # sink variant   (12" spool)

The one design parameter is SPOOL_LEN_IN. Both variants have the identical
enclosure (rev B, 2026-12-24): triggers wire to the control box, so the tank
has no trigger connector and no air switch. One DT06-6S control plug:
1 +12V, 2 GND, 3 element relay drive, 4 temp sense, 5 solenoid drive (low side), 6 spare.

Units: the model is built in millimetres (STEP is mm). Dimensions are written
in inches as the sources give them and converted with IN.

Sources: wiki Jimmy-Shower-V2 (spec) and cad/jimmy-shower-v2/bom.md.
Every dimension that is NOT from a datasheet / vendor page is tagged
"ASSUMED" in a comment. Those must be measured on the real part before any
cutting or welding.

Coordinates: Z up, z = 0 at the OUTER face of the bottom cap.
  +X  electronics enclosure side
  -X  cold inlet side
  +Y  front (room / fixture side): hot outlet + solenoid (top), sensor port,
      clamp wing nuts at 135 deg
  -Y  wall / bulkhead (wall clamps screw to the plane y = WALL_Y)

Height rule (rev C, 2026-12-24): nothing on the top cap except the cutoff; every
other component mounts on the side of the tube. The hot outlet is a side
coupling just below the top ferrule; the top cap is a plain cap (no welding).
The solenoid coil stands UPRIGHT (U.S. Solid: "install it horizontally with the
coil facing vertically upward. Avoid vertical or backward coil orientation."),
so the coil top is the one thing that rises above the cap besides the cutoff.
"""
import math
import sys
from build123d import (fillet, Align, Axis, Box, Color, Compound, Cylinder, Plane, Pos,
                       Rot, Spline, Circle, Torus, sweep, Location, CenterArc, Line, Wire)

IN = 25.4
C, MIN, MAX = Align.CENTER, Align.MIN, Align.MAX

# ---------------------------------------------------------------- shell ----
SPOOL_OD = 3.000          # bom row 1 (Glacier SP-R300-0xx)
SPOOL_WALL = 0.065        # bom row 1 -> 2.870" ID
SPOOL_ID = SPOOL_OD - 2 * SPOOL_WALL
TC3_FLANGE_OD = 3.583     # bom row 2 (Glacier 16AMP-R300 flange)
CAP_T = 0.250             # bom row 2, cap thickness
CAP_FACE_R = 1.45         # bom s1: flat cap face reaches the clamp lip at r~1.45
TC_FLANGE_T = 0.14        # ASSUMED axial thickness of a TC flange lip
GASKET_T = 0.06           # ASSUMED compressed TC gasket thickness (3" and 1.5")
CLAMP3_W = 0.65           # bom row 6 (13MHM-R300 width)
CLAMP3_OD = 4.30          # ASSUMED ring OD of the 3" single-hinge clamp
CLAMP3_EAR_R = 2.90       # ASSUMED radial reach of the wing-nut ear
CLAMP_EAR_ANG = 135.0     # clamp ears point front-left, away from wall/enclosure

# ---------------------------------------------------------------- ports ----
FER15_OD = 1.500          # bom row 3 (14AMP-R150)
FER15_ID = 1.370          # bom s1 (element goes through ~1.37" bore)
FER15_FLANGE_OD = 1.988   # bom row 3
FER15_LEN = 1.126         # bom row 3 (28.6 mm)
HC_OD = 1.10              # ASSUMED 1/2" 150# cast half coupling OD (bom s1 assumption)
HC_LEN = 0.875            # ASSUMED half coupling length
HC_FILLET = 0.12          # ASSUMED fillet weld leg on the side couplings
NPT12_OD = 0.840          # ASME B1.20.1, 1/2" NPT major dia (bom s1)
NPT12_ENGAGE = 0.53       # ASSUMED hand-tight + wrench makeup of 1/2" NPT
WALL_HOLE_D = 0.62        # bom s1 (0.62" bore through the spool wall)
INLET_H = 1.75            # spec / bom: inlet centre above inside face of bottom cap
SENSOR_H = 8.50           # spec / bom: sensor centre above inside face of bottom cap
INLET_ANG = 180.0         # inlet faces -X
SENSOR_ANG = 90.0         # sensor faces +Y (front, reachable through foam)
OUTLET_BELOW_TOP = 1.25   # hot outlet centre below the spool's TOP ferrule face. Set by:
                          # coupling edge 0.70" below the face (0.40" clear of the 3" clamp lip,
                          # which reaches 0.295" below it), fillet toe 0.58" below the sealing face.
OUTLET_ANG = 90.0         # outlet + solenoid point +Y: out into the room / at the fixture

# ------------------------------------------------------------ internals ----
ELEM_LEN = 9.0            # BrewHardware: "approximately 9 in long to the TC flange"
ELEM_FLANGE_T = 0.14      # ASSUMED element TC flange thickness
ELEM_SHEATH_D = 0.315     # ASSUMED sheath diameter (8 mm)
ELEM_LEG_CC = 0.84        # ASSUMED leg spacing; must pass the 1.37" ferrule bore
ELEM_HOUSING_D = 1.50     # ASSUMED blade housing below the flange
ELEM_HOUSING_L = 1.75     # ASSUMED - VERIFY ON RECEIPT: element base (blade housing) length below the flange
CLAMP15_OD = 2.60         # ASSUMED ring OD; envelope 3.5 x 3.75 is from bom s1
CLAMP15_W = 0.50          # ASSUMED
CLAMP15_EAR_R = 3.75 - CLAMP15_OD / 2   # from bom s1 envelope 3.75"
TW_TUBE_OD = 0.25         # bom row 15 (PETF1202 1/4" OD x 0.020" wall)
TW_TUBE_ID = 0.21         # bom row 15
TW_PEN = 2.0              # bom row 15, penetration beyond the thread
TW_THREAD_L = 0.75        # ASSUMED
TW_HEX_AF = 0.875         # ASSUMED
TW_HEX_T = 0.40           # ASSUMED
TW_HEAD_D, TW_HEAD_L = 0.50, 0.30   # ASSUMED probe compression head
NTC_D_MM, NTC_L_MM = 5.0, 20.0      # bom row 16 (5 mm x 20 mm tip)

# --------------------------------------------------------------- safety ----
# Senasys 432 surface-mount bracket, bom s1 (catalogue "432 Series Bracket Options")
CO_HOLE_CC = 0.937
CO_BRACKET_W = 0.687
CO_BRACKET_L = 1.25
CO_DISC_D = 0.625
CO_R = 0.0                # cutoff centred on the top cap (plain cap, nothing else on it)
CO_END_R = 0.156          # bom s1 (bracket end radius)
CO_BRACKET_T = 0.04       # ASSUMED
CO_BODY_H = 0.45          # ASSUMED disc body height above the bracket
CO_BTN_D, CO_BTN_H = 0.20, 0.12      # ASSUMED reset button
CO_TERM_L = 0.30          # ASSUMED 90-deg bent QC tab reach
CO_ANG = 90.0             # bracket long axis (hole line) along X, parallel to the wall
TAP6_D = 0.1065           # #36 tap drill for #6-32 UNC
TAP6_DEPTH = 0.18         # drill depth to full diameter (cap is 0.25"; leaves 0.07")
TAP6_THREAD = 0.15        # min full-thread depth (bottoming tap)

# ---------------------------------------------------------------- valve ----
NIP_LEN = 1.125           # 1/2" x 1-1/8" 316/316L CLOSE nipple, sch 40 (BuyFittingsOnline; standard close length).
                          # 2 x NPT12_ENGAGE = 1.06 <= 1.125, so both threads make up fully (0.065" left between
                          # the coupling face and the valve port). Replaces the 1.97" hex nipple.
# U.S. Solid USS2-00069: 4.33 x 2.96 x 2.25 in (bom row 14). Which axis is which
# is not published: ASSUMED 2.96 = port-to-port (horizontal, radial here), 4.33 =
# body + coil (vertical: coil UP per U.S. Solid), 2.25 = coil diameter / width.
# Port centreline ASSUMED at mid-height of the body block, so the coil top is
# SOL_TOTAL - SOL_BODY_X / 2 = 3.53" above the outlet centre.
SOL_PORT_L = 2.96
SOL_TOTAL = 4.33
SOL_W = 2.25
SOL_BODY_X = 1.60         # ASSUMED body block height (along the coil axis)
SOL_BODY_Y = 1.75         # ASSUMED body block width

# ---------------------------------------------------------- electronics ----
# Hammond 1554J2GY polycarbonate (hammondenclosuresales.com 1554 table, 2026-12-24):
# 160 x 90 mm, overall depth 60 mm (base 45 + lid 15), inner panel 1554JPL 147 x 76.
# Mounting holes (outside the gasket) 147 x 57 mm. (Was 1554H2GY 180 x 120 in rev A.)
ENC_L, ENC_W, ENC_D, ENC_BASE_D = 160.0, 90.0, 60.0, 45.0
ENC_PANEL = (147.0, 76.0, 1.5)        # 1554JPL steel panel (Hammond)
ENC_HOLES = (147.0, 57.0)
ENC_WALL = 3.0            # ASSUMED wall thickness
ENC_BOSS_H = 6.0          # ASSUMED panel boss height above the floor
ENC_X0 = 2.50             # enclosure back face; 1.0" standoff from the 125 F tube wall
ENC_Y0 = 0.0              # enclosure centred on the tank axis (90 mm box -> 0.63" off the wall plane)
ENC_Z0 = 3.50             # enclosure bottom, above the inlet, out of the drip path
PSU = (91.0, 39.5, 28.5)              # IRM-30-12ST, Mean Well spec (L x W x H mm)
RELAY = (50.29, 27.43, 27.94)         # T9AP1D52-12, TE product page (L x W x H mm)
WAGO413 = (18.6, 18.7, 8.3)           # 221-413 datasheet (depth, width, height)
WAGO415 = (18.6, 29.7, 8.3)           # ASSUMED 221-415 width
L630R_D, L630R_L = 2.08, 3.56         # Leviton C2623 (Raptor Supplies listing)
DT6 = (30.94, 18.19, 22.63)           # DT06-6S, TE product page (L, W, H mm)
CORD_D = 0.45             # ASSUMED 14/3 SJOOW OD
CORD_BEND_R = 1.80        # ASSUMED element-cord bend radius (4 x OD) where it turns sideways off the L6-30R
PIGTAIL_D = 0.25          # ASSUMED DT pigtail cable OD
# Generic nylon cable glands, ASSUMED dims: (thread dia, outside hex circ dia,
# hex height, dome dia, dome height, inside locknut dia, inside protrusion) mm
GLAND = {"M20": (20, 27.7, 8, 24, 14, 27, 10),
         "M16": (16, 22.0, 7, 19, 13, 22, 10),
         "M12": (12, 17.0, 6, 15, 12, 17, 10)}

# ---------------------------------------------------------------- mount ----
WALL_Y = -2.40            # wall plane (clears the clamp rings and the foam)
WCLAMP_W = 0.75           # ASSUMED generic 3" cushioned standoff pipe clamp
WCLAMP_T = 0.0625         # ASSUMED band thickness
WCLAMP_CUSH = 0.0625      # ASSUMED EPDM cushion thickness
HOSE_W, HOSE_T = 0.50, 0.035   # ASSUMED 3" worm-drive hose clamp band
SADDLE_H = 1.00           # ASSUMED custom HDPE saddle block height
PLATE_T = 0.25            # ASSUMED HDPE backing plate thickness

# ----------------------------------------------------------- insulation ----
FOAM_T = 0.50             # spec: ~1/2" closed-cell envelope


def inch(v):
    return v * IN


def cyl(r_in, h_in, z0_in=0.0, x=0.0, y=0.0):
    return Pos(inch(x), inch(y), inch(z0_in)) * Cylinder(inch(r_in), inch(h_in), align=(C, C, MIN))


def ring(ro, ri, h, z0=0.0, x=0.0, y=0.0):
    return cyl(ro, h, z0, x, y) - cyl(ri, h, z0, x, y)


def box_mm(sx, sy, sz, x, y, z, align=(C, C, MIN)):
    return Pos(x, y, z) * Box(sx, sy, sz, align=align)


def polar(r, ang):
    a = math.radians(ang)
    return r * math.cos(a), r * math.sin(a)


def radial(shape_along_z, ang):
    """Turn a solid built along +Z (from the axis outward) to point radially at ang (deg)."""
    return Rot(0, 0, ang) * (Rot(0, 90, 0) * shape_along_z)


def tag(shape, label, color):
    shape.label = label
    shape.color = Color(color)
    return shape


def tc3_clamp(z_joint, label, cap_above):
    """3" single-hinge clamp, centred on a joint plane. The cap-side lip reaches r=CAP_FACE_R."""
    h = CLAMP3_W
    z0 = z_joint - h / 2
    fl_out = GASKET_T / 2 + TC_FLANGE_T          # lip begins beyond the two flanges
    r_fl = TC3_FLANGE_OD / 2
    body = ring(CLAMP3_OD / 2, r_fl, h, z0)
    zu, zl = z_joint + fl_out, z0                    # upper / lower lip start
    r_up, r_lo = (CAP_FACE_R, SPOOL_OD / 2 + 0.05) if cap_above else (SPOOL_OD / 2 + 0.05, CAP_FACE_R)
    body += ring(r_fl, r_up, h / 2 - fl_out, zu)
    body += ring(r_fl, r_lo, h / 2 - fl_out, zl)
    ex, ey = polar((CLAMP3_OD / 2 + CLAMP3_EAR_R) / 2 - 0.05, CLAMP_EAR_ANG)
    ear = Pos(inch(ex), inch(ey), inch(z_joint)) * Rot(0, 0, CLAMP_EAR_ANG) * Box(
        inch(CLAMP3_EAR_R - CLAMP3_OD / 2 + 0.2), inch(0.6), inch(0.5))
    return tag(body + ear, label, "silver")


def half_coupling_side(z_c, ang, label):
    """1/2" half coupling TIG-welded radially to the spool (saddle cut to the OD)."""
    r0 = SPOOL_OD / 2 - 0.25
    c = Pos(0, 0, inch(r0)) * Cylinder(inch(HC_OD / 2), inch(SPOOL_OD / 2 + HC_LEN - r0), align=(C, C, MIN))
    c -= Cylinder(inch(NPT12_OD / 2), inch(10), align=(C, C, C))
    c = Pos(0, 0, inch(z_c)) * radial(c, ang)
    c -= cyl(SPOOL_OD / 2, 30, -5)            # saddle against the tube OD
    return tag(c, label, "lightgray")


def build(spool_len_in=18.0, insulation=True):
    L = float(spool_len_in)
    variant = "shower" if L >= 15 else "sink"   # the spool length is the only difference
    # ---- key heights (inches) ----
    z_bci = CAP_T                         # inside face of bottom cap (bom datum)
    z_jb = CAP_T + GASKET_T / 2           # bottom joint plane
    z_sp0 = CAP_T + GASKET_T              # spool bottom face
    z_sp1 = z_sp0 + L                     # spool top face
    z_jt = z_sp1 + GASKET_T / 2
    z_tci = z_sp1 + GASKET_T              # inside face of top cap
    z_top = z_tci + CAP_T                 # outer face of top cap
    z_in = z_bci + INLET_H
    z_sn = z_bci + SENSOR_H
    z_out = z_sp1 - OUTLET_BELOW_TOP     # hot outlet centre

    # ================================ shell ================================
    spool = ring(SPOOL_OD / 2, SPOOL_ID / 2, L, z_sp0)
    spool += ring(TC3_FLANGE_OD / 2, SPOOL_OD / 2 - 0.01, TC_FLANGE_T, z_sp0)
    spool += ring(TC3_FLANGE_OD / 2, SPOOL_OD / 2 - 0.01, TC_FLANGE_T, z_sp1 - TC_FLANGE_T)
    for z, ang in ((z_in, INLET_ANG), (z_sn, SENSOR_ANG), (z_out, OUTLET_ANG)):   # wall holes
        x, y = polar(SPOOL_OD / 2, ang)
        spool -= Pos(inch(x), inch(y), inch(z)) * radial(Cylinder(inch(WALL_HOLE_D / 2), inch(0.6)), ang)
    spool = tag(spool, f"spool_3in_x{L:g}in_SP-R300-0{int(L):02d}", "lightsteelblue")

    cap_b = cyl(CAP_FACE_R, CAP_T, 0) + ring(TC3_FLANGE_OD / 2, CAP_FACE_R - 0.01, TC_FLANGE_T, CAP_T - TC_FLANGE_T)
    cap_b -= cyl(FER15_OD / 2, 1, -0.5)
    cap_b = tag(cap_b, "end_cap_bottom_16AMP-R300", "steelblue")
    cap_t = cyl(CAP_FACE_R, CAP_T, z_tci) + ring(TC3_FLANGE_OD / 2, CAP_FACE_R - 0.01, TC_FLANGE_T, z_tci)
    for sx in (-1, 1):   # cutoff bracket: 2 x #6-32 blind tapped (modelled at the #36 tap drill)
        hx, hy = polar(CO_R, CO_ANG)
        hx += sx * CO_HOLE_CC / 2 * math.cos(math.radians(CO_ANG - 90))
        hy += sx * CO_HOLE_CC / 2 * math.sin(math.radians(CO_ANG - 90))
        cap_t -= cyl(TAP6_D / 2, TAP6_DEPTH, z_tci + CAP_T - TAP6_DEPTH, x=hx, y=hy)
    cap_t = tag(cap_t, "end_cap_top_16AMP-R300", "steelblue")
    gasket_b = tag(ring(TC3_FLANGE_OD / 2, SPOOL_ID / 2, GASKET_T, CAP_T), "gasket_3in_bottom_40RXPX-300-FDA", "white")
    gasket_t = tag(ring(TC3_FLANGE_OD / 2, SPOOL_ID / 2, GASKET_T, z_sp1), "gasket_3in_top_40RXPX-300-FDA", "white")
    clamp_b = tc3_clamp(z_jb, "clamp_3in_bottom_13MHM-R300", cap_above=False)
    clamp_t = tc3_clamp(z_jt, "clamp_3in_top_13MHM-R300", cap_above=True)
    shell = [spool, cap_b, cap_t, gasket_b, gasket_t, clamp_b, clamp_t]

    # ================================ ports ================================
    z_f0 = z_bci - FER15_LEN              # ferrule flange face (bottom)
    fer = ring(FER15_OD / 2, FER15_ID / 2, FER15_LEN, z_f0)
    fer += ring(FER15_FLANGE_OD / 2, FER15_OD / 2 - 0.01, TC_FLANGE_T, z_f0)
    fer = tag(fer, "ferrule_1.5in_bottom_cap_14AMP-R150", "lightgray")
    inlet = half_coupling_side(z_in, INLET_ANG, "coupling_cold_inlet_34-P")
    sensor = half_coupling_side(z_sn, SENSOR_ANG, "coupling_sensor_34-P")
    outlet = half_coupling_side(z_out, OUTLET_ANG, "coupling_hot_outlet_34-P")
    ports = [fer, inlet, sensor, outlet]

    # ============================== internals ==============================
    z_eg0 = z_f0 - GASKET_T               # element flange mating face
    z_ef0 = z_eg0 - ELEM_FLANGE_T
    gasket15 = tag(ring(FER15_FLANGE_OD / 2, FER15_ID / 2, GASKET_T, z_eg0), "gasket_1.5in_element_40RXPX-150-FDA", "white")
    eflange = cyl(FER15_FLANGE_OD / 2, ELEM_FLANGE_T, z_ef0)
    ehouse = cyl(ELEM_HOUSING_D / 2, ELEM_HOUSING_L, z_ef0 - ELEM_HOUSING_L)
    z_tip = z_eg0 + ELEM_LEN
    rb = ELEM_LEG_CC / 2
    leg_top = z_tip - rb - ELEM_SHEATH_D / 2
    legs = cyl(ELEM_SHEATH_D / 2, leg_top - z_eg0, z_eg0, x=rb) + cyl(ELEM_SHEATH_D / 2, leg_top - z_eg0, z_eg0, x=-rb)
    bend = Pos(0, 0, inch(leg_top)) * Rot(90, 0, 0) * Torus(inch(rb), inch(ELEM_SHEATH_D / 2))
    bend -= Pos(0, 0, inch(leg_top)) * Box(inch(4), inch(4), inch(4), align=(C, C, MAX))
    element = tag(eflange + ehouse + legs + bend, "element_1650W_ELEMENT1650_TC", "darkgoldenrod")
    # 1.5" clamp on the element flange
    zc15 = z_eg0 + GASKET_T / 2
    c15 = ring(CLAMP15_OD / 2, FER15_FLANGE_OD / 2, CLAMP15_W, zc15 - CLAMP15_W / 2)
    lip_t = CLAMP15_W / 2 - GASKET_T / 2 - TC_FLANGE_T
    c15 += ring(FER15_FLANGE_OD / 2, FER15_OD / 2 + 0.05, lip_t, z_f0 + TC_FLANGE_T)
    c15 += ring(FER15_FLANGE_OD / 2, ELEM_HOUSING_D / 2 + 0.05, lip_t, z_ef0 - lip_t)
    ex, ey = polar((CLAMP15_OD / 2 + CLAMP15_EAR_R) / 2, CLAMP_EAR_ANG)
    c15 += Pos(inch(ex), inch(ey), inch(zc15)) * Rot(0, 0, CLAMP_EAR_ANG) * Box(
        inch(CLAMP15_EAR_R - CLAMP15_OD / 2 + 0.2), inch(0.5), inch(0.4))
    clamp15 = tag(c15, "clamp_1.5in_element_VARMHUS_316", "silver")
    # thermowell in the sensor coupling
    r_out = SPOOL_OD / 2 + HC_LEN
    r_th0 = r_out - NPT12_ENGAGE
    tw = Pos(0, 0, inch(r_th0)) * Cylinder(inch(NPT12_OD / 2 - 0.002), inch(TW_THREAD_L), align=(C, C, MIN))
    tw += Pos(0, 0, inch(r_th0 + TW_THREAD_L)) * Cylinder(inch(TW_HEX_AF / 2), inch(TW_HEX_T), align=(C, C, MIN))
    tw += Pos(0, 0, inch(r_th0 + TW_THREAD_L + TW_HEX_T)) * Cylinder(inch(TW_HEAD_D / 2), inch(TW_HEAD_L), align=(C, C, MIN))
    tw += Pos(0, 0, inch(r_th0 - TW_PEN)) * Cylinder(inch(TW_TUBE_OD / 2), inch(TW_PEN + 0.01), align=(C, C, MIN))
    tw -= Pos(0, 0, inch(r_th0 - TW_PEN + 0.02)) * Cylinder(inch(TW_TUBE_ID / 2), inch(5), align=(C, C, MIN))
    thermowell = tag(Pos(0, 0, inch(z_sn)) * radial(tw, SENSOR_ANG), "thermowell_PETF1202", "silver")
    ntc = Pos(0, 0, inch(r_th0 - TW_PEN + 0.03)) * Cylinder(NTC_D_MM / 2, NTC_L_MM, align=(C, C, MIN))
    ntc = tag(Pos(0, 0, inch(z_sn)) * radial(ntc, SENSOR_ANG), "ntc_probe_NTC10K-C", "black")
    internals = [element, gasket15, clamp15, thermowell, ntc]

    # ================================ safety ===============================
    # bracket laid as a chord (long axis tangential) at CO_R on the +Y side
    br = Box(inch(CO_BRACKET_L), inch(CO_BRACKET_W), inch(CO_BRACKET_T), align=(C, C, MIN))
    br = fillet(br.edges().filter_by(Axis.Z), inch(CO_END_R))
    for sx in (-1, 1):
        br -= Pos(inch(sx * CO_HOLE_CC / 2), 0, 0) * Cylinder(inch(0.075), inch(1))
    body = Pos(0, 0, inch(CO_BRACKET_T)) * Cylinder(inch(CO_DISC_D / 2), inch(CO_BODY_H), align=(C, C, MIN))
    body += Pos(0, 0, inch(CO_BRACKET_T + CO_BODY_H)) * Cylinder(inch(CO_BTN_D / 2), inch(CO_BTN_H), align=(C, C, MIN))
    for sx in (-1, 1):   # 90-deg bent 1/4" QC tabs lying tangentially
        body += Pos(inch(sx * (CO_DISC_D / 2 + CO_TERM_L / 2 - 0.05)), 0, inch(CO_BRACKET_T + CO_BODY_H - 0.12)) * Box(
            inch(CO_TERM_L), inch(0.25), inch(0.03), align=(C, C, MIN))
    cx, cy = polar(CO_R, CO_ANG)
    cutoff = tag(Pos(inch(cx), inch(cy), inch(z_top)) * Rot(0, 0, CO_ANG - 90) * (br + body),
                 "cutoff_160F_Senasys_432-301A15-617", "orangered")
    safety = [cutoff]

    # ================================ valve ================================
    # Built in a local frame (x = radial out along OUTLET_ANG, y = tangential, z = up,
    # origin on the tube axis at the outlet centre), then turned to OUTLET_ANG.
    def V(shape):
        return Pos(0, 0, inch(z_out)) * (Rot(0, 0, OUTLET_ANG) * shape)
    r_cf = SPOOL_OD / 2 + HC_LEN                      # coupling outer face
    r_n0 = r_cf - NPT12_ENGAGE                        # nipple inner end
    r_v0 = r_n0 + NIP_LEN - NPT12_ENGAGE              # valve inlet port face
    xax = Rot(0, 90, 0)                               # local +Z -> +x (radial)
    nip = Pos(inch(r_n0), 0, 0) * xax * Cylinder(inch(NPT12_OD / 2 - 0.002), inch(NIP_LEN), align=(C, C, MIN))
    nip -= Pos(inch(r_n0 - 0.1), 0, 0) * xax * Cylinder(inch(0.31), inch(NIP_LEN + 0.2), align=(C, C, MIN))
    nipple = tag(V(nip), "close_nipple_1/2in_x_1-1/8in_316", "lightgray")
    sol = Pos(inch(r_v0), 0, 0) * Box(inch(SOL_PORT_L), inch(SOL_BODY_Y), inch(SOL_BODY_X), align=(MIN, C, C))
    sol -= Pos(inch(r_v0), 0, 0) * xax * Cylinder(inch(NPT12_OD / 2), inch(r_n0 + NIP_LEN - r_v0), align=(C, C, MIN))
    sol -= Pos(inch(r_v0 + SOL_PORT_L - NPT12_ENGAGE), 0, 0) * xax * Cylinder(inch(NPT12_OD / 2), inch(NPT12_ENGAGE), align=(C, C, MIN))
    coil = Pos(inch(r_v0 + SOL_PORT_L / 2), 0, inch(SOL_BODY_X / 2)) * Cylinder(
        inch(SOL_W / 2), inch(SOL_TOTAL - SOL_BODY_X), align=(C, C, MIN))
    sol, coil = V(sol), V(coil)
    solenoid = tag(sol + coil, "solenoid_USS2-00069", "dimgray")
    valve = [nipple, solenoid]

    # ============================ electronics ==============================
    # enclosure local frame: u along +Z, v along +Y, w along +X (w=0 back face)
    def E(shape):
        return Pos(inch(ENC_X0), inch(ENC_Y0), inch(ENC_Z0)) * (Rot(0, 0, 0) * shape)

    def ebox(du, dv, dw, u0, v0, w0):  # local min-corner box -> global
        return E(Pos(w0 + dw / 2, v0 + dv / 2, u0 + du / 2) * Box(dw, dv, du))

    wt = ENC_WALL
    base = ebox(ENC_L, ENC_W, ENC_BASE_D, 0, -ENC_W / 2, 0) - ebox(ENC_L - 2 * wt, ENC_W - 2 * wt, ENC_BASE_D, wt, -ENC_W / 2 + wt, wt)
    lid = ebox(ENC_L, ENC_W, ENC_D - ENC_BASE_D, 0, -ENC_W / 2, ENC_BASE_D) - ebox(
        ENC_L - 2 * wt, ENC_W - 2 * wt, ENC_D - ENC_BASE_D - wt, wt, -ENC_W / 2 + wt, ENC_BASE_D)
    w_pan = wt + ENC_BOSS_H
    panel = ebox(ENC_PANEL[0], ENC_PANEL[1], ENC_PANEL[2], (ENC_L - ENC_PANEL[0]) / 2, -ENC_PANEL[1] / 2, w_pan)
    w_c = w_pan + ENC_PANEL[2]           # component seating plane
    # panel spans u 6.5..153.5, v -38..+38. PSU on the wall (-v) half, relay + 12 V WAGOs on the
    # front (+v) half, the 120 V WAGOs low down next to the cord glands.
    psu = ebox(PSU[0], PSU[1], PSU[2], 52, -38, w_c)
    relay = ebox(RELAY[0], RELAY[1], RELAY[2], 92.0, 8, w_c)
    wagos = [("wago_221-413_hot", WAGO413, 18, -36.35), ("wago_221-413_neutral", WAGO413, 18, -14.35),
             ("wago_221-413_ground", WAGO413, 18, 7.65), ("wago_221-415_+12V", WAGO415, 51, 6),
             ("wago_221-415_GND", WAGO415, 71.5, 6)]
    # glands: (name, size, wall 'bot'|'top'|'front', v (or u for 'front'))
    w_g = 26.0
    glands = [("gland_M20_element_cord", "M20", "bot", -24), ("gland_M20_power_cord", "M20", "bot", 10),
              ("gland_M16_DT06-6S_control", "M16", "front", 30),
              ("gland_M16_cutoff_leads", "M16", "top", -24), ("gland_M12_solenoid_leads", "M12", "top", 0),
              ("gland_M12_ntc", "M12", "top", 20)]
    elec = [tag(base, "enclosure_base_Hammond_1554J2GY", "gainsboro"),
            tag(lid, "enclosure_lid_Hammond_1554J2GY", "gainsboro"),
            tag(panel, "inner_panel_Hammond_1554JPL", "darkgray"),
            tag(psu, "psu_MeanWell_IRM-30-12ST", "royalblue"),
            tag(relay, "relay_TE_T9AP1D52-12", "black")]
    for name, d, u0, v0 in wagos:
        elec.append(tag(ebox(d[0], d[1], d[2], u0, v0, w_c), name, "orange"))
    hole_cut = []
    gland_ends = {}
    for name, size, wall, v in glands:
        thr, hexd, hexh, domed, domeh, nutd, prot = GLAND[size]
        g = Pos(0, 0, -wt - prot) * Cylinder(nutd / 2, prot, align=(C, C, MIN))     # inside locknut
        g += Pos(0, 0, -wt) * Cylinder(thr / 2 - 0.05, wt, align=(C, C, MIN))        # thread in wall
        g += Cylinder(hexd / 2, hexh, align=(C, C, MIN))
        g += Pos(0, 0, hexh) * Cylinder(domed / 2, domeh, align=(C, C, MIN))
        hcyl = Cylinder(thr / 2, wt, align=(C, C, MIN))
        if wall == "bot":   # outside = -u
            g = Pos(w_g, v, 0) * Rot(180, 0, 0) * g
            hc = Pos(w_g, v, 0) * hcyl
            gland_ends[name] = (w_g, v, -(hexh + domeh))
        elif wall == "top":
            g = Pos(w_g, v, ENC_L) * g
            hc = Pos(w_g, v, ENC_L - wt) * hcyl
            gland_ends[name] = (w_g, v, ENC_L + hexh + domeh)
        else:               # front side wall, outside = +v; here 'v' is the u position
            g = Pos(w_g, ENC_W / 2, v) * Rot(-90, 0, 0) * g
            hc = Pos(w_g, ENC_W / 2 - wt, v) * Rot(-90, 0, 0) * hcyl
            gland_ends[name] = (w_g, ENC_W / 2 + hexh + domeh, v)
        elec.append(tag(E(g), name, "dimgray"))
        hole_cut.append(E(hc))
    for hc in hole_cut:
        elec[0] = tag(elec[0] - hc, elec[0].label, "gainsboro")
    # L6-30R on the element blades (it has to sit there; its cord runs to the enclosure)
    z_r0 = z_ef0 - ELEM_HOUSING_L
    l630 = tag(cyl(L630R_D / 2, L630R_L, z_r0 - L630R_L), "cord_connector_L6-30R_Leviton_2623", "black")
    elec.append(l630)

    def to_global(w, v, u):
        return (inch(ENC_X0) + w, inch(ENC_Y0) + v, inch(ENC_Z0) + u)

    def cable(points, d_in, label, color="black", t0=None, t1=None):
        path = Spline(*points, tangents=[t0, t1]) if t0 else Spline(*points)
        t0 = path.tangent_at(0)
        prof = Plane(origin=points[0], z_dir=t0) * Circle(inch(d_in / 2))
        return tag(sweep(prof, path), label, color)

    gx, gy, gz = to_global(*gland_ends["gland_M20_element_cord"])
    zb = inch(z_r0 - L630R_L)
    # element cord: leaves the L6-30R and turns straight out sideways toward the enclosure
    # (one 90-deg bend, radius CORD_BEND_R, no extra drop), runs under the gland, turns up into it.
    R = inch(CORD_BEND_R)
    dh = math.hypot(gx, gy)
    ux, uy = gx / dh, gy / dh
    zs = zb - inch(0.03)
    # path drawn in the vertical plane through the tank axis and the gland (local x = toward the gland, y = up)
    cp = Plane(origin=(0, 0, 0), x_dir=(ux, uy, 0), z_dir=(uy, -ux, 0))
    Rr = min(R, dh / 2)
    edges = [CenterArc((Rr, zs), Rr, 180, 90),
             Line((Rr, zs - Rr), (dh - Rr, zs - Rr)) if dh - 2 * Rr > 1e-3 else None,
             CenterArc((dh - Rr, zs), Rr, 270, 90),
             Line((dh, zs), (dh, gz))]
    path = Wire([cp * e for e in edges if e is not None])
    prof = Plane(origin=(0, 0, zs), z_dir=(0, 0, -1)) * Circle(inch(CORD_D / 2))
    elec.append(tag(sweep(prof, path), "cord_element_14-3_SJOOW", "black"))
    px, py, pz = to_global(*gland_ends["gland_M20_power_cord"])
    elec.append(cable([(px, py, pz), (px, py, pz - inch(1.0)), (px, py, pz - inch(2.5))], CORD_D,
                      "cord_power_14-3_SJOOW_to_wall_outlet_(stub)"))
    # control pigtail: out of the front wall (+Y), turns down, DT06-6S plug hangs below
    x, y, z = to_global(*gland_ends["gland_M16_DT06-6S_control"])
    pts = [(x, y, z), (x, y + inch(0.35), z), (x, y + inch(0.55), z - inch(0.25)), (x, y + inch(0.6), z - inch(0.8)),
           (x, y + inch(0.6), z - inch(1.6))]
    elec.append(cable(pts, PIGTAIL_D, "pigtail_connector_control_DT06-6S", t0=(0, 1, 0), t1=(0, 0, -1)))
    elec.append(tag(Pos(x, y + inch(0.6), z - inch(1.6)) * Box(DT6[2], DT6[1], DT6[0], align=(C, C, MAX)),
                    "connector_control_DT06-6S", "darkslategray"))

    # ================================ mount ================================
    r_t = SPOOL_OD / 2
    mount = []
    wz = [z_in + HC_OD / 2 + 0.10 + WCLAMP_W / 2,                 # wall clamp centres: above the inlet,
          z_out - HC_OD / 2 - HC_FILLET - 0.10 - WCLAMP_W / 2]       # and just below the outlet coupling weld
    for i, zc in enumerate(wz):
        z0 = zc - WCLAMP_W / 2
        cl = ring(r_t + WCLAMP_CUSH + WCLAMP_T, r_t + WCLAMP_CUSH, WCLAMP_W, z0)
        cl += Pos(0, inch((WALL_Y + (-(r_t + WCLAMP_CUSH))) / 2), inch(zc)) * Box(
            inch(1.8), inch(-(r_t + WCLAMP_CUSH) - WALL_Y), inch(WCLAMP_W))
        cl -= cyl(r_t + WCLAMP_CUSH, WCLAMP_W + 0.2, z0 - 0.1)
        mount.append(tag(cl, f"wall_clamp_{i+1}_3in_standoff_(generic)", "silver"))
        mount.append(tag(ring(r_t + WCLAMP_CUSH, r_t, WCLAMP_W, z0), f"wall_clamp_{i+1}_cushion_EPDM", "black"))
    # enclosure: backing plate on the 1554 corner holes + 2 saddle blocks + 2 hose clamps
    ez_c = ENC_Z0 + ENC_L / IN / 2
    plate = Pos(inch(ENC_X0 - PLATE_T / 2), inch(ENC_Y0), inch(ez_c)) * Box(inch(PLATE_T), ENC_W, ENC_L)
    mount.append(tag(plate, "enclosure_backing_plate_HDPE_(custom)", "khaki"))
    hz = [ENC_Z0 + 1.0, z_sn - HC_OD / 2 - 0.3 - SADDLE_H / 2]
    for i, zc in enumerate(hz):
        x0 = 0.9
        sb = Pos(inch((x0 + ENC_X0 - PLATE_T) / 2), 0, inch(zc)) * Box(inch(ENC_X0 - PLATE_T - x0), inch(1.6), inch(SADDLE_H))
        sb -= cyl(r_t, 5, zc - 2)
        sb -= ring(r_t + HOSE_T + 0.02, r_t, HOSE_W + 0.04, zc - HOSE_W / 2 - 0.02)   # band slot
        mount.append(tag(sb, f"enclosure_saddle_block_{i+1}_HDPE_(custom)", "khaki"))
        hb = ring(r_t + HOSE_T, r_t, HOSE_W, zc - HOSE_W / 2)
        wx, wy = polar(r_t + 0.2, 180)
        hb += Pos(inch(wx), inch(wy), inch(zc)) * Box(inch(0.35), inch(0.6), inch(HOSE_W + 0.1))
        hb -= cyl(r_t, 5, zc - 2)
        mount.append(tag(hb, f"enclosure_hose_clamp_{i+1}_3in_worm_(generic)", "silver"))

    # ============================== insulation =============================
    layers = {"shell": shell, "ports": ports, "internals": internals, "safety": safety,
              "valve": valve, "electronics": elec, "mount": mount}
    if insulation:
        zf0 = z_jb + CLAMP3_W / 2 + 0.02
        zf1 = z_jt - CLAMP3_W / 2 - 0.02
        foam = ring(r_t + FOAM_T, r_t, zf1 - zf0, zf0)
        keep = []
        for z, ang in ((z_in, INLET_ANG), (z_sn, SENSOR_ANG), (z_out, OUTLET_ANG)):   # open collars at the ports
            keep.append(Pos(0, 0, inch(z)) * radial(Cylinder(inch(HC_OD / 2 + 0.15), inch(6), align=(C, C, MIN)), ang))
        for s in mount:
            bb = s.bounding_box()
            keep.append(ring(r_t + FOAM_T + 0.1, r_t - 0.01, (bb.max.Z - bb.min.Z) / IN + 0.06, bb.min.Z / IN - 0.03)
                        if "clamp" in s.label else None)
            if "saddle" in s.label:
                keep.append(Pos(bb.center().X, bb.center().Y, bb.center().Z) * Box(bb.size.X + 2, bb.size.Y + 2, bb.size.Z + 2))
        for k in keep:
            if k is not None:
                foam -= k
        foam = tag(foam, "foam_sleeve_0.5in_closed_cell", "lightgreen")
        # top pad: leaves the whole cutoff (reset button and tabs) exposed
        pad = cyl(CAP_FACE_R - 0.02, FOAM_T, z_top)
        pad -= Pos(inch(cx), inch(cy), inch(z_top)) * Box(inch(CO_BRACKET_L + 2 * CO_TERM_L + 0.2), inch(CO_BRACKET_W + 0.3), inch(3))
        pad = tag(pad, "foam_top_pad_0.5in_closed_cell", "lightgreen")
        layers["insulation"] = [foam, pad]

    groups = [Compound(children=v, label=k) for k, v in layers.items()]
    unit = Compound(children=groups, label=f"jimmy_shower_v2_tank_{variant}_{L:g}in")
    info = {"variant": variant, "L": L, "z_top": z_top, "z_tip_above_inner_face": z_tip - z_bci,
            "sensor_above_tip": SENSOR_H - (z_tip - z_bci), "z_out": z_out, "z_l630r_bottom": z_r0 - L630R_L,
            "coil_top": z_out + SOL_TOTAL - SOL_BODY_X / 2}
    return unit, layers, info


def clash_check(layers, tol_mm3=1.0):
    parts = [s for v in layers.values() for s in v]
    hits = []
    for i in range(len(parts)):
        bi = parts[i].bounding_box()
        for j in range(i + 1, len(parts)):
            bj = parts[j].bounding_box()
            if (bi.min.X > bj.max.X or bj.min.X > bi.max.X or bi.min.Y > bj.max.Y or bj.min.Y > bi.max.Y
                    or bi.min.Z > bj.max.Z or bj.min.Z > bi.max.Z):
                continue
            try:
                v = (parts[i] & parts[j]).volume
            except Exception as e:  # noqa
                v = -1
            if v > tol_mm3 or v < 0:
                hits.append((parts[i].label, parts[j].label, round(v, 1)))
    return hits


CLEARANCE_PAIRS = [("cutoff", "clamp_3in_top"), ("cutoff", "solenoid"),
                   ("coupling_hot_outlet", "clamp_3in_top"), ("coupling_hot_outlet", "wall_clamp_2_3in"),
                   ("solenoid", "enclosure_base"), ("solenoid", "thermowell"), ("solenoid", "wall_clamp_2_3in"),
                   ("close_nipple", "clamp_3in_top"), ("cord_element", "cord_connector_L6-30R"),
                   ("cord_element", "clamp_1.5in"),
                   ("thermowell", "element"), ("ntc_probe", "element"), ("element", "spool"), ("element", "ferrule"),
                   ("coupling_cold_inlet", "clamp_3in_bottom"), ("coupling_cold_inlet", "wall_clamp_1_3in"),
                   ("coupling_sensor", "enclosure_saddle_block_2"), ("enclosure_base", "spool"),
                   ("enclosure_backing_plate", "spool"), ("solenoid", "clamp_3in_top"),
                   ("cord_element", "clamp_3in_bottom"), ("cord_element", "gland_M20_power_cord"),
                   ("relay", "psu"), ("relay", "gland_M12_ntc"), ("psu", "gland_M16_cutoff_leads"),
                   ("wago_221-413_ground", "gland_M16_DT06-6S_control"), ("psu", "enclosure_lid"),
                   ("connector_control", "thermowell"), ("connector_control", "enclosure_saddle_block_2"),
                   ("cord_power", "cord_element")]


def clearances(layers):
    parts = {s.label: s for v in layers.values() for s in v}
    res = []
    for a, b in CLEARANCE_PAIRS:
        pa = [p for k, p in parts.items() if k.startswith(a)]
        pb = [p for k, p in parts.items() if k.startswith(b)]
        if pa and pb:
            res.append((a, b, round(pa[0].distance_to(pb[0]) / IN, 3)))
    return res


if __name__ == "__main__":
    import os
    from build123d import export_step, export_stl
    L = float(sys.argv[1]) if len(sys.argv) > 1 else 18.0
    out = os.path.join(os.path.dirname(__file__), "..", "out")
    unit, layers, info = build(L)
    name = f"tank_unit_{info['variant']}_{L:g}in"
    export_step(unit, os.path.join(out, name + ".step"))
    for k, v in layers.items():
        export_stl(Compound(children=[s for s in v]), os.path.join(out, "stl", f"{name}_{k}.stl"), tolerance=0.3, angular_tolerance=0.4)
    bb = Compound(children=[s for k, v in layers.items() if k != "insulation" for s in v]).bounding_box()
    print(name, info)
    print("envelope in (X x Y x Z):", round(bb.size.X / IN, 2), round(bb.size.Y / IN, 2), round(bb.size.Z / IN, 2),
          "| z range", round(bb.min.Z / IN, 2), round(bb.max.Z / IN, 2),
          "| x", round(bb.min.X / IN, 2), round(bb.max.X / IN, 2), "| y", round(bb.min.Y / IN, 2), round(bb.max.Y / IN, 2))
    z_top_in = info["z_top"]
    print("parts above the top cap outer face (z %.3f):" % z_top_in)
    for k, v in layers.items():
        for s_ in v:
            zt = s_.bounding_box().max.Z / IN
            if zt > z_top_in + 1e-3:
                print("   %-40s top z %.3f  (+%.3f)" % (s_.label, zt, zt - z_top_in))
    hits = clash_check(layers)
    print("clashes:", len(hits))
    for h in hits[:40]:
        print("  ", h)
    print("min clearances (in):")
    for c in clearances(layers):
        print("   %-28s %-28s %6.3f" % c)
