"""Jimmy Shower V2 - tank unit, parametric build123d model.

    python model/tank_unit.py 18      # shower variant (nominal 18" tank), VERTICAL
    python model/tank_unit.py 12      # sink variant   (nominal 12" tank), HORIZONTAL

Rev D (2026-12-24): NO WELDING. The tank is a bolt-together stack of bought tri-clamp
parts: a stock 3" x 1.5" cap reducer at the element end, 3" spool sections that come
with a 1/2" FNPT port already welded on ("port spools"), plain 3" spools, and a plain
or reducer cap at the other end. Every joint is a 3" clamp + gasket. The stacks are
set by SHOWER_STACK / SINK_STACK below.

  Shower (vertical): concentric cap reducer | port (inlet) | 4" | port (sensor) | 6" |
                     port (hot outlet) | plain cap with the cutoff.
  Sink (horizontal): ECCENTRIC cap reducer, offset DOWN (element low) + the cutoff on
                     its upper face | port (inlet) | port (sensor) | 6" | ECCENTRIC cap
                     reducer offset UP = the hot outlet, then 1.5" TC x 1/2" FNPT
                     adapter -> street elbow down -> street elbow front -> close nipple
                     -> solenoid. (A port spool's port points at the tube axis, so a
                     side outlet on a horizontal tube either traps air or adds height;
                     the high eccentric outlet does neither.)

Both variants have the identical enclosure (rev B): triggers wire to the control box.
One DT06-6S control plug: 1 +12V, 2 GND, 3 element relay drive, 4 temp sense,
5 solenoid drive (low side), 6 spare.

Units: the model is built in millimetres (STEP is mm). Dimensions are written
in inches as the sources give them and converted with IN.

Sources: wiki Jimmy-Shower-V2 (spec) and cad/jimmy-shower-v2/bom.md.
Every dimension that is NOT from a datasheet / vendor page is tagged
"ASSUMED" in a comment; those are deliberately generous and get checked on
the real parts. Nothing is cut or welded to these numbers.

Coordinates (vertical shower): Z up, z = 0 at the OUTER face of the bottom cap.
  +X  electronics enclosure side
  -X  cold inlet side
  +Y  front (room / fixture side): hot outlet + solenoid (top), sensor port,
      clamp wing nuts at 135 deg
  -Y  wall / bulkhead (wall clamps screw to the plane y = WALL_Y)

Height rule: nothing on the top cap except the cutoff; every other component
mounts on the side of the tube. The solenoid coil stands UPRIGHT (U.S. Solid:
"install it horizontally with the coil facing vertically upward. Avoid vertical
or backward coil orientation.").
"""
import math
import sys
from build123d import (fillet, Align, Axis, Box, Color, Compound, Cylinder, Plane, Pos,
                       Rot, Spline, Circle, Torus, sweep, Location, CenterArc, Line, Wire, Sphere)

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
FER15_LEN = 1.375         # the cap reducer's 1.5" ferrule: 3" sealing face -> 1.5" sealing face (= CAPRED_DEPTH)
# --- rev D bought parts (no welding) ---
# Port spool: Oakstills "Tri Clamp Spool with 1/2 inch FNPT Port", 3", SS304, Amazon B0GYRHGJH9,
# $38.80. Length 70 mm (listing text, 2026-12-24). Port size/position/projection not published:
PS_LEN = 70.0 / 25.4      # 2.756" face to face (listing)
HC_OD = 1.10              # ASSUMED 1/2" 150# cast half coupling OD (rev E welded ports; also the port-spool bung)
HC_LEN = 0.875            # ASSUMED half coupling length -> FNPT face 2.375" from the axis
HC_FILLET = 0.12          # ASSUMED fillet weld leg round the welded couplings
PS_PORT_AT = PS_LEN / 2   # ASSUMED port centred along the section
NPT12_OD = 0.840          # ASME B1.20.1, 1/2" NPT major dia (bom s1)
NPT12_ENGAGE = 0.53       # ASSUMED hand-tight + wrench makeup of 1/2" NPT
WALL_HOLE_D = 0.62        # ASSUMED hole through the tube wall under the bung
# Stacks, element end first. "P" = port spool, a number = plain 3" spool of that length (in).
# Rev E (2026-12-24): the port spools were ~2 months out, so each tank is ONE stock plain spool
# with ordinary radial 1/2" half couplings welded on (WELD_PORTS). Port spools still work ("P").
SHOWER_STACK = (18.0,)
SINK_STACK = (12.0,)
INLET_H = 1.75            # cold inlet centre above the element-end cap's inner face
SENSOR_H = 8.25           # sensor centre above the cap's inner face: 0.69" above the element tip (as rev C)
OUTLET_BELOW_TOP = 1.25   # shower hot outlet centre below the spool's TOP face (coupling edge 0.70", 0.40" clear
                          # of the 3" clamp lip)
SINK_SENSOR_POS = 5.50    # sink sensor centre from the element-end spool face
# Cap reducers. Concentric (shower): Brewers Hardware TCCAPRED30X15, 304, $22, overall length 1.375"
# (brewershardware.com). Eccentric (sink, both ends): Glacier Tanks B3155MP-G300-150-OFFSET, 304,
# $41.99; offset and length NOT published.
CAPRED_DEPTH = 1.375      # 3" sealing face -> 1.5" sealing face (BH OAL; ASSUMED the same for the eccentric one)
ECC_OFFSET = 0.60         # ASSUMED eccentric-cap offset; geometric max (2.870 - 1.500) / 2 = 0.685
INLET_ANG = 180.0         # inlet faces -X
SENSOR_ANG = 90.0         # sensor faces +Y (front, reachable through foam)
OUTLET_ANG = 90.0         # outlet + solenoid point +Y: out into the room / at the fixture
ADP15_LEN = 1.625         # 1.5" TC x 1/2" FNPT adapter, 22MP-1.5X.50 (sanitaryfittings.us: 1.625" OAL)
ADP15_BODY_D = 1.25       # ASSUMED adapter body OD behind the flange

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
ENC_Z0 = 10.25            # enclosure bottom, port-spool stack: its saddles sit on the plain 6" section
ENC_Z0_WELDED = 3.50      # enclosure bottom, single welded spool (rev E): above the inlet, out of the drip path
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

# ------------------------------------------- sink: HORIZONTAL layout ----
# (rev C, 2026-12-24) The 12" sink unit lies on its side along the wall (spec: wiki
# Jimmy-Shower-V2, "Sink: 3 x 12 spool, mounted HORIZONTALLY"). World frame for it:
#   X along the wall, x = 0 at the element-end cap's outer face, far cap toward +X;
#   Z up, tube axis at z = 0; +Y front (room), wall plane y = WALL_Y.
# The shell / element / cutoff are built in the tank frame (axis = Z) and turned with
# H_ROT = Rot(0, 90, 0): tank z -> world x, tank x -> world -z. So world UP is the tank
# polar angle 180 and DOWN is 0; front stays +Y (90).
H_ELEM_OFFSET = ECC_OFFSET  # element (eccentric cap clocked DOWN) centre below the tube axis - ASSUMED, see ECC_OFFSET
H_OUT_OFFSET = ECC_OFFSET   # far eccentric cap clocked UP: the hot outlet bore centre above the axis
H_LEGS_STACKED = False    # element loop plane HORIZONTAL (legs side by side): the radial thermowell reaches the
                          # tube axis, so the legs must sit below it, not stacked up through it
H_IN_ANG = 60.0           # cold-inlet port: tank polar 60 = 30 deg BELOW horizontal, front (keeps the fitting low)
H_SN_ANG = 90.0           # sensor port: horizontal, front (thermowell tip at the axis, above the element legs)
SE_A, SE_B = 1.12, 1.62   # 1/2" 316 class-150 90-deg street elbow, centre to female end / centre to male end
                          # (Pipe Fittings Direct K90ESS.5SS, MSS SP-114)
SE_OD = 1.06              # ASSUMED street elbow hub OD (= the 150# cast full coupling OD 1.06)
H_CO_R = 0.75             # cutoff centre ABOVE the axis on the ELEMENT-END cap face (the flat part above the low
                          # 1.5" bore; bracket hole line horizontal). Below the air line at the far outlet bore top.
H_CLAMP15_FAR_EAR = 90.0  # far-end 1.5" (outlet adapter) clamp ear points to the front
H_CLAMP3_EAR = 60.0       # tank polar angle of the 3" clamp ears = 30 deg below horizontal, front (wing nuts face
                          # the room and stay inside the clamp-ring height)
H_CLAMP15_EAR = 180.0     # 1.5" clamp ear straight UP (inside the envelope: top 1.90)
# wall clamps: both on the plain 6" section (port spools are too short for a clamp beside the port)
H_ENC_YB = 1.80           # enclosure back (-Y side wall) plane; 0.50 off the 1.5" element clamp ring
H_ENC_ZT = 1.30           # enclosure floor (its mounting face, turned UP) - lid faces DOWN
H_ENC_X1 = -0.45          # enclosure +X end: in front of the element stack; the top-wall gland hexes end 0.13 short of the 3" clamp
H_HANGER_X = (-2.40, -5.60)   # HDPE hanger arm centres (over the element housing / plug)
H_HANGER_ARM = (0.75, 0.75)   # ASSUMED arm width (x) x height (z)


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


def tc3_clamp(z_joint, label, cap_above, ear_ang=CLAMP_EAR_ANG):
    """3" single-hinge clamp, centred on a joint plane. The cap-side lip reaches r=CAP_FACE_R."""
    h = CLAMP3_W
    z0 = z_joint - h / 2
    fl_out = GASKET_T / 2 + TC_FLANGE_T          # lip begins beyond the two flanges
    r_fl = TC3_FLANGE_OD / 2
    body = ring(CLAMP3_OD / 2, r_fl, h, z0)
    zu, zl = z_joint + fl_out, z0                    # upper / lower lip start
    r_sp = SPOOL_OD / 2 + 0.05
    r_up, r_lo = {True: (CAP_FACE_R, r_sp), False: (r_sp, CAP_FACE_R), None: (r_sp, r_sp)}[cap_above]   # None: spool-spool
    body += ring(r_fl, r_up, h / 2 - fl_out, zu)
    body += ring(r_fl, r_lo, h / 2 - fl_out, zl)
    ex, ey = polar((CLAMP3_OD / 2 + CLAMP3_EAR_R) / 2 - 0.05, ear_ang)
    ear = Pos(inch(ex), inch(ey), inch(z_joint)) * Rot(0, 0, ear_ang) * Box(
        inch(CLAMP3_EAR_R - CLAMP3_OD / 2 + 0.2), inch(0.6), inch(0.5))
    return tag(body + ear, label, "silver")


def half_coupling_side(z_c, ang, label):
    """The port spool's factory 1/2" FNPT bung, radial (bought welded on; modelled like a half coupling)."""
    r0 = SPOOL_OD / 2 - 0.25
    c = Pos(0, 0, inch(r0)) * Cylinder(inch(HC_OD / 2), inch(SPOOL_OD / 2 + HC_LEN - r0), align=(C, C, MIN))
    c -= Cylinder(inch(NPT12_OD / 2), inch(10), align=(C, C, C))
    c = Pos(0, 0, inch(z_c)) * radial(c, ang)
    c -= cyl(SPOOL_OD / 2, 30, -5)            # saddle against the tube OD
    return tag(c, label, "lightgray")


def build(spool_len_in=18.0, insulation=True, orient=None):
    L = float(spool_len_in)
    variant = "shower" if L >= 15 else "sink"
    # orientation: the shower stands VERTICAL; the sink lies HORIZONTAL (rev C). Override with orient=.
    orient = orient or ("vertical" if variant == "shower" else "horizontal")
    horiz = orient == "horizontal"
    eoff = H_ELEM_OFFSET if horiz else 0.0           # tank +X = world DOWN when horizontal
    ear3 = H_CLAMP3_EAR if horiz else CLAMP_EAR_ANG
    ear15 = H_CLAMP15_EAR if horiz else CLAMP_EAR_ANG
    co_r, co_ang = (H_CO_R, 180.0) if horiz else (CO_R, CO_ANG)
    # ---- key heights (inches) ----
    stack = SINK_STACK if variant == "sink" else SHOWER_STACK
    z_bci = CAP_T                         # inside (sealing) face of the element-end cap reducer
    z_jb = CAP_T + GASKET_T / 2           # bottom joint plane
    z_sp0 = CAP_T + GASKET_T              # first section's bottom face
    secs, z = [], z_sp0                   # (kind, z0, z1) per section
    for k in stack:
        ln = PS_LEN if k == "P" else float(k)
        secs.append(("P" if k == "P" else "plain", z, z + ln))
        z += ln + GASKET_T
    z_sp1 = secs[-1][2]                   # last section's top face
    L = z_sp1 - z_sp0                     # tank length, section faces
    joints = [s1[2] + GASKET_T / 2 for s1 in secs[:-1]]          # section-to-section joint planes
    z_jt = z_sp1 + GASKET_T / 2
    z_tci = z_sp1 + GASKET_T              # inside face of top / far cap
    z_top = z_tci + CAP_T                 # outer face of top / far cap
    plains = [(z0, z1) for kind, z0, z1 in secs if kind == "plain"]
    names = ("cold_inlet", "sensor", "hot_outlet")
    port_ang = ((H_IN_ANG, H_SN_ANG) if horiz else (INLET_ANG, SENSOR_ANG, OUTLET_ANG))
    # port centres: port spools ("P") in stack order, or (rev E) welded couplings on a single plain spool
    welded = all(kind == "plain" for kind, _, _ in secs)
    enc_z0 = ENC_Z0_WELDED if welded else ENC_Z0
    if welded:
        pz = [z_bci + INLET_H, z_sp0 + SINK_SENSOR_POS] if horiz else [z_bci + INLET_H, z_bci + SENSOR_H,
                                                                     z_sp1 - OUTLET_BELOW_TOP]
    else:
        pz = [z0 + PS_PORT_AT for kind, z0, z1 in secs if kind == "P"]
    z_in, z_sn = pz[0], pz[1]
    z_out = pz[2] if len(pz) > 2 else None   # sink: the hot outlet is the far eccentric cap

    # ================================ shell ================================
    shell, ports = [], []
    pi = 0
    for i, (kind, z0, z1) in enumerate(secs):
        sec = ring(SPOOL_OD / 2, SPOOL_ID / 2, z1 - z0, z0)
        sec += ring(TC3_FLANGE_OD / 2, SPOOL_OD / 2 - 0.01, TC_FLANGE_T, z0)
        sec += ring(TC3_FLANGE_OD / 2, SPOOL_OD / 2 - 0.01, TC_FLANGE_T, z1 - TC_FLANGE_T)
        here = [(n, zc, a) for n, zc, a in zip(names, pz, port_ang) if z0 < zc < z1] if (welded or kind == "P") else []
        for name, zc, ang in here:
            x, y = polar(SPOOL_OD / 2, ang)
            sec -= Pos(inch(x), inch(y), inch(zc)) * radial(Cylinder(inch(WALL_HOLE_D / 2), inch(0.6)), ang)
            lab = f"coupling_{name}_34-P_(welded)" if welded else f"port_bung_{name}_(factory)"
            ports.append(half_coupling_side(zc, ang, lab))
        if kind == "P":
            sec = tag(sec, f"spool_{i+1}_port_{here[0][0]}_Oakstills_3in_70mm_304", "lightsteelblue")
        elif welded:
            sec = tag(sec, f"spool_3in_x{z1 - z0:g}in_SP-R300-0{int(z1 - z0):02d}", "lightsteelblue")
        else:
            sec = tag(sec, f"spool_{i+1}_plain_3in_x{z1 - z0:g}in", "lightsteelblue")
        shell.append(sec)
    spool = shell[0]

    ecc = "eccentric_B3155MP-G300-150-OFFSET" if horiz else "concentric_TCCAPRED30X15"
    cap_b = cyl(CAP_FACE_R, CAP_T, 0) + ring(TC3_FLANGE_OD / 2, CAP_FACE_R - 0.01, TC_FLANGE_T, CAP_T - TC_FLANGE_T)
    cap_b -= cyl(FER15_OD / 2, 1, -0.5, x=eoff)
    if horiz:   # cutoff on the element-end cap's upper face: 2 x #6-32 blind tapped from the outer face
        for sx in (-1, 1):
            hx, hy = polar(co_r, co_ang)
            hy += sx * CO_HOLE_CC / 2
            cap_b -= cyl(TAP6_D / 2, TAP6_DEPTH, 0, x=hx, y=hy)
    cap_b = tag(cap_b, f"end_cap_bottom_reducer_{ecc}", "steelblue")
    cap_t = cyl(CAP_FACE_R, CAP_T, z_tci) + ring(TC3_FLANGE_OD / 2, CAP_FACE_R - 0.01, TC_FLANGE_T, z_tci)
    if horiz:   # far end: the same eccentric cap reducer, clocked UP (tank -x = world up) = hot outlet
        cap_t -= cyl(FER15_OD / 2, 1, z_tci - 0.2, x=-H_OUT_OFFSET)
        cap_t = tag(cap_t, "end_cap_top_reducer_eccentric_B3155MP-G300-150-OFFSET", "steelblue")
    else:
        for sx in (-1, 1):   # cutoff bracket: 2 x #6-32 blind tapped (modelled at the #36 tap drill)
            hx, hy = polar(co_r, co_ang)
            hx += sx * CO_HOLE_CC / 2 * math.cos(math.radians(co_ang - 90))
            hy += sx * CO_HOLE_CC / 2 * math.sin(math.radians(co_ang - 90))
            cap_t -= cyl(TAP6_D / 2, TAP6_DEPTH, z_tci + CAP_T - TAP6_DEPTH, x=hx, y=hy)
        cap_t = tag(cap_t, "end_cap_top_plain_16AMP-R300", "steelblue")
    shell += [cap_b, cap_t]
    gz = [CAP_T] + [s1[2] for s1 in secs]
    for i, g0 in enumerate(gz):
        shell.append(tag(ring(TC3_FLANGE_OD / 2, SPOOL_ID / 2, GASKET_T, g0), f"gasket_3in_{i+1}_40RXPX-300-FDA", "white"))
    shell.append(tc3_clamp(z_jb, "clamp_3in_bottom_13MHM-R300", cap_above=False, ear_ang=ear3))
    for i, zj in enumerate(joints):
        shell.append(tc3_clamp(zj, f"clamp_3in_mid_{i+1}_13MHM-R300", cap_above=None, ear_ang=ear3))
    shell.append(tc3_clamp(z_jt, "clamp_3in_top_13MHM-R300", cap_above=True, ear_ang=ear3))

    # ================================ ports ================================
    z_f0 = z_bci - FER15_LEN              # ferrule flange face (bottom)
    fer = ring(FER15_OD / 2, FER15_ID / 2, FER15_LEN, z_f0, x=eoff)
    fer += ring(FER15_FLANGE_OD / 2, FER15_OD / 2 - 0.01, TC_FLANGE_T, z_f0, x=eoff)
    fer = tag(fer, f"ferrule_1.5in_of_cap_reducer_{ecc}", "lightgray")
    ports = [fer] + ports
    if not horiz:
        inlet, sensor, outlet = ports[1], ports[2], ports[3]

    # ============================== internals ==============================
    z_eg0 = z_f0 - GASKET_T               # element flange mating face
    z_ef0 = z_eg0 - ELEM_FLANGE_T
    gasket15 = tag(ring(FER15_FLANGE_OD / 2, FER15_ID / 2, GASKET_T, z_eg0, x=eoff), "gasket_1.5in_element_40RXPX-150-FDA", "white")
    eflange = cyl(FER15_FLANGE_OD / 2, ELEM_FLANGE_T, z_ef0, x=eoff)
    ehouse = cyl(ELEM_HOUSING_D / 2, ELEM_HOUSING_L, z_ef0 - ELEM_HOUSING_L, x=eoff)
    z_tip = z_eg0 + ELEM_LEN
    rb = ELEM_LEG_CC / 2
    leg_top = z_tip - rb - ELEM_SHEATH_D / 2
    legs = cyl(ELEM_SHEATH_D / 2, leg_top - z_eg0, z_eg0, x=rb + eoff) + cyl(ELEM_SHEATH_D / 2, leg_top - z_eg0, z_eg0, x=-rb + eoff)
    bend = Pos(inch(eoff), 0, inch(leg_top)) * Rot(90, 0, 0) * Torus(inch(rb), inch(ELEM_SHEATH_D / 2))
    bend -= Pos(inch(eoff), 0, inch(leg_top)) * Box(inch(4), inch(4), inch(4), align=(C, C, MAX))
    element = tag(eflange + ehouse + legs + bend, "element_1650W_ELEMENT1650_TC", "darkgoldenrod")
    # 1.5" clamp on the element flange
    zc15 = z_eg0 + GASKET_T / 2
    c15 = ring(CLAMP15_OD / 2, FER15_FLANGE_OD / 2, CLAMP15_W, zc15 - CLAMP15_W / 2, x=eoff)
    lip_t = CLAMP15_W / 2 - GASKET_T / 2 - TC_FLANGE_T
    c15 += ring(FER15_FLANGE_OD / 2, FER15_OD / 2 + 0.05, lip_t, z_f0 + TC_FLANGE_T, x=eoff)
    c15 += ring(FER15_FLANGE_OD / 2, ELEM_HOUSING_D / 2 + 0.05, lip_t, z_ef0 - lip_t, x=eoff)
    ex, ey = polar((CLAMP15_OD / 2 + CLAMP15_EAR_R) / 2, ear15)
    ex += eoff
    c15 += Pos(inch(ex), inch(ey), inch(zc15)) * Rot(0, 0, ear15) * Box(
        inch(CLAMP15_EAR_R - CLAMP15_OD / 2 + 0.2), inch(0.5), inch(0.4))
    clamp15 = tag(c15, "clamp_1.5in_element_VARMHUS_316", "silver")
    if horiz:   # thermowell, cutoff, valve, electronics, mount, foam: world frame
        return _build_horizontal(L, variant, insulation, locals())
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
        return Pos(inch(ENC_X0), inch(ENC_Y0), inch(enc_z0)) * (Rot(0, 0, 0) * shape)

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
        return (inch(ENC_X0) + w, inch(ENC_Y0) + v, inch(enc_z0) + u)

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
    if welded:   # rev C rules: wall clamps just above the inlet / below the outlet coupling welds
        wz = [z_in + HC_OD / 2 + HC_FILLET + 0.10 + WCLAMP_W / 2,
              z_out - HC_OD / 2 - HC_FILLET - 0.10 - WCLAMP_W / 2]
    else:        # port-spool stack: on the plain sections, clear of the 3" clamp rings
        ring_clr = CLAMP3_W / 2 + 0.10 + WCLAMP_W / 2
        wz = [plains[0][0] - GASKET_T / 2 + ring_clr + 0.5, (plains[-1][0] + plains[-1][1]) / 2]
    for i, zc in enumerate(wz):
        z0 = zc - WCLAMP_W / 2
        cl = ring(r_t + WCLAMP_CUSH + WCLAMP_T, r_t + WCLAMP_CUSH, WCLAMP_W, z0)
        cl += Pos(0, inch((WALL_Y + (-(r_t + WCLAMP_CUSH))) / 2), inch(zc)) * Box(
            inch(1.8), inch(-(r_t + WCLAMP_CUSH) - WALL_Y), inch(WCLAMP_W))
        cl -= cyl(r_t + WCLAMP_CUSH, WCLAMP_W + 0.2, z0 - 0.1)
        mount.append(tag(cl, f"wall_clamp_{i+1}_3in_standoff_(generic)", "silver"))
        mount.append(tag(ring(r_t + WCLAMP_CUSH, r_t, WCLAMP_W, z0), f"wall_clamp_{i+1}_cushion_EPDM", "black"))
    # enclosure: backing plate on the 1554 corner holes + 2 saddle blocks + 2 hose clamps
    ez_c = enc_z0 + ENC_L / IN / 2
    plate = Pos(inch(ENC_X0 - PLATE_T / 2), inch(ENC_Y0), inch(ez_c)) * Box(inch(PLATE_T), ENC_W, ENC_L)
    mount.append(tag(plate, "enclosure_backing_plate_HDPE_(custom)", "khaki"))
    if welded:   # rev C: one saddle low on the box, one just below the sensor coupling
        hz = [enc_z0 + 1.0, z_sn - HC_OD / 2 - HC_FILLET - 0.2 - SADDLE_H / 2]
    else:
        p0, p1 = plains[-1]               # saddles on the plain 6" section, clear of its clamp rings
        hz = [p0 + CLAMP3_W / 2 + 0.15 + SADDLE_H / 2, p1 - CLAMP3_W / 2 - 0.15 - SADDLE_H / 2]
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
        for s in mount + [c for c in shell if c.label.startswith("clamp_3in_mid")]:
            bb = s.bounding_box()
            keep.append(ring(r_t + FOAM_T + 1.0, r_t - 0.01, (bb.max.Z - bb.min.Z) / IN + 0.06, bb.min.Z / IN - 0.03)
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
            "sensor_above_tip": z_sn - z_tip, "z_in": z_in, "z_sn": z_sn, "z_out": z_out,
            "tank_len": L, "joints": len(joints) + 2, "sections": [(k, round(a, 3), round(b, 3)) for k, a, b in secs], "z_l630r_bottom": z_r0 - L630R_L,
            "coil_top": z_out + SOL_TOTAL - SOL_BODY_X / 2}
    return unit, layers, info


# ===================================================================================
# Sink, HORIZONTAL (rev C, 2026-12-24). Shell / element / cutoff come in built in the
# tank frame (axis Z); everything gravity-dependent is built here in the world frame.
# ===================================================================================
H_ROT = Rot(0, 90, 0)          # tank z -> world x, tank x -> world -z (world UP = tank polar 180)
Y_AX = Rot(-90, 0, 0)          # local +Z -> world +Y
X_AX = Rot(0, 90, 0)           # local +Z -> world +X


def _w(s):
    """tank frame -> world frame, keeping label and colour."""
    r = H_ROT * s
    r.label, r.color = s.label, s.color
    return r


def _wbox(x0, x1, y0, y1, z0, z1):
    return Pos(inch((x0 + x1) / 2), inch((y0 + y1) / 2), inch((z0 + z1) / 2)) * Box(
        inch(x1 - x0), inch(y1 - y0), inch(z1 - z0))


def _tube_cut(x0, x1, r):
    return Pos(inch((x0 + x1) / 2), 0, 0) * X_AX * Cylinder(inch(r), inch(x1 - x0))


def street_elbow(centre, male_dir, female_dir, label):
    """90-deg street elbow: sphere body, female hub (bored) toward female_dir, male thread toward male_dir."""
    cx, cy, cz = centre
    rot = {(0, 1, 0): Y_AX, (0, -1, 0): Rot(90, 0, 0), (1, 0, 0): X_AX, (-1, 0, 0): Rot(0, -90, 0),
           (0, 0, 1): Rot(0, 0, 0), (0, 0, -1): Rot(180, 0, 0)}
    P = Pos(inch(cx), inch(cy), inch(cz))
    body = P * Sphere(inch(SE_OD / 2))
    body += P * rot[female_dir] * Cylinder(inch(SE_OD / 2), inch(SE_A), align=(C, C, MIN))
    body -= P * rot[female_dir] * Pos(0, 0, inch(SE_A - NPT12_ENGAGE - 0.05)) * Cylinder(
        inch(NPT12_OD / 2), inch(NPT12_ENGAGE + 0.1), align=(C, C, MIN))
    body += P * rot[male_dir] * Cylinder(inch(NPT12_OD / 2 - 0.002), inch(SE_B), align=(C, C, MIN))
    body -= P * rot[male_dir] * Pos(0, 0, inch(SE_OD / 2)) * Cylinder(inch(0.31), inch(SE_B), align=(C, C, MIN))
    return tag(body, label, "lightgray")


def _build_horizontal(L, variant, insulation, v):
    z_sp0, z_sp1, z_top, z_jb, z_jt = v["z_sp0"], v["z_sp1"], v["z_top"], v["z_jb"], v["z_jt"]
    eoff, co_r, co_ang = v["eoff"], v["co_r"], v["co_ang"]
    r_t = SPOOL_OD / 2
    x_in, x_sn = v["z_in"], v["z_sn"]
    plains = v["plains"]
    e_el = -eoff                                       # element axis height (world z)

    # ---------------- shell (tank frame -> world), cap labels say which end
    shell = [_w(s) for s in v["shell"]]
    names = {"end_cap_bottom": "end_cap_element_end", "end_cap_top": "end_cap_far_end",
             "clamp_3in_bottom": "clamp_3in_element_end", "clamp_3in_top": "clamp_3in_far_end"}
    for s in shell:
        for a, b in names.items():
            if s.label.startswith(a):
                s.label = b + s.label[len(a):]

    # ---------------- ports: the two port-spool bungs + the element-end ferrule + the far (outlet) ferrule
    ports = [_w(s) for s in v["ports"]]
    ports[0].label = "ferrule_1.5in_element_end_cap_reducer_eccentric_(DOWN)"
    z_ff = v["z_tci"] + CAPRED_DEPTH                  # far 1.5" sealing face (tank z = world x)
    ffer = ring(FER15_OD / 2, FER15_ID / 2, CAPRED_DEPTH, v["z_tci"], x=-H_OUT_OFFSET)
    ffer += ring(FER15_FLANGE_OD / 2, FER15_OD / 2 - 0.01, TC_FLANGE_T, z_ff - TC_FLANGE_T, x=-H_OUT_OFFSET)
    ports.append(_w(tag(ffer, "ferrule_1.5in_far_cap_reducer_eccentric_(UP)_hot_outlet", "lightgray")))
    # 1.5" TC x 1/2" FNPT adapter + gasket + clamp on the far ferrule
    za = z_ff + GASKET_T
    adp = cyl(FER15_FLANGE_OD / 2, TC_FLANGE_T, za, x=-H_OUT_OFFSET)
    adp += cyl(ADP15_BODY_D / 2, ADP15_LEN - TC_FLANGE_T, za + TC_FLANGE_T, x=-H_OUT_OFFSET)
    adp -= cyl(NPT12_OD / 2, NPT12_ENGAGE + 0.05, za + ADP15_LEN - NPT12_ENGAGE - 0.05 + 0.001, x=-H_OUT_OFFSET)
    adp -= cyl(0.31, ADP15_LEN, za - 0.01, x=-H_OUT_OFFSET)
    ports.append(_w(tag(adp, "adapter_1.5in_TC_x_1/2in_FNPT_22MP-1.5X.50", "lightgray")))
    ports.append(_w(tag(ring(FER15_FLANGE_OD / 2, FER15_ID / 2, GASKET_T, z_ff, x=-H_OUT_OFFSET),
                        "gasket_1.5in_far_40RXPX-150-FDA", "white")))
    zc = z_ff + GASKET_T / 2
    c15 = ring(CLAMP15_OD / 2, FER15_FLANGE_OD / 2, CLAMP15_W, zc - CLAMP15_W / 2, x=-H_OUT_OFFSET)
    lip_t = CLAMP15_W / 2 - GASKET_T / 2 - TC_FLANGE_T
    c15 += ring(FER15_FLANGE_OD / 2, FER15_OD / 2 + 0.05, lip_t, zc - CLAMP15_W / 2, x=-H_OUT_OFFSET)
    c15 += ring(FER15_FLANGE_OD / 2, ADP15_BODY_D / 2 + 0.05, lip_t, zc + GASKET_T / 2 + TC_FLANGE_T, x=-H_OUT_OFFSET)
    ex, ey = polar((CLAMP15_OD / 2 + CLAMP15_EAR_R) / 2, H_CLAMP15_FAR_EAR)
    c15 += Pos(inch(ex - H_OUT_OFFSET), inch(ey), inch(zc)) * Rot(0, 0, H_CLAMP15_FAR_EAR) * Box(
        inch(CLAMP15_EAR_R - CLAMP15_OD / 2 + 0.2), inch(0.5), inch(0.4))
    ports.append(_w(tag(c15, "clamp_1.5in_far_outlet_VARMHUS_316", "silver")))
    x_adp_end = za + ADP15_LEN                        # world x of the adapter's FNPT end
    z_o = H_OUT_OFFSET                                # world z of the outlet axis

    # ---------------- internals
    element = v["element"]
    if not H_LEGS_STACKED:   # loop plane horizontal (legs side by side, below the thermowell)
        element = tag(Pos(inch(eoff), 0, 0) * Rot(0, 0, 90) * Pos(inch(-eoff), 0, 0) * element, element.label, "darkgoldenrod")
    element, gasket15, clamp15 = _w(element), _w(v["gasket15"]), _w(v["clamp15"])
    r_th0 = r_t + HC_LEN - NPT12_ENGAGE
    tw = Pos(0, 0, inch(r_th0)) * Cylinder(inch(NPT12_OD / 2 - 0.002), inch(TW_THREAD_L), align=(C, C, MIN))
    tw += Pos(0, 0, inch(r_th0 + TW_THREAD_L)) * Cylinder(inch(TW_HEX_AF / 2), inch(TW_HEX_T), align=(C, C, MIN))
    tw += Pos(0, 0, inch(r_th0 + TW_THREAD_L + TW_HEX_T)) * Cylinder(inch(TW_HEAD_D / 2), inch(TW_HEAD_L), align=(C, C, MIN))
    tw += Pos(0, 0, inch(r_th0 - TW_PEN)) * Cylinder(inch(TW_TUBE_OD / 2), inch(TW_PEN + 0.01), align=(C, C, MIN))
    tw -= Pos(0, 0, inch(r_th0 - TW_PEN + 0.02)) * Cylinder(inch(TW_TUBE_ID / 2), inch(5), align=(C, C, MIN))
    thermowell = _w(tag(Pos(0, 0, inch(x_sn)) * radial(tw, H_SN_ANG), "thermowell_PETF1202", "silver"))
    ntc = Pos(0, 0, inch(r_th0 - TW_PEN + 0.03)) * Cylinder(NTC_D_MM / 2, NTC_L_MM, align=(C, C, MIN))
    ntc = _w(tag(Pos(0, 0, inch(x_sn)) * radial(ntc, H_SN_ANG), "ntc_probe_NTC10K-C", "black"))
    internals = [element, gasket15, clamp15, thermowell, ntc]

    # ---------------- safety: cutoff on the ELEMENT-END cap's outer face, above the low 1.5" bore,
    # bracket long axis (hole line) horizontal
    br = Box(inch(CO_BRACKET_L), inch(CO_BRACKET_W), inch(CO_BRACKET_T), align=(C, C, MIN))
    br = fillet(br.edges().filter_by(Axis.Z), inch(CO_END_R))
    for sx in (-1, 1):
        br -= Pos(inch(sx * CO_HOLE_CC / 2), 0, 0) * Cylinder(inch(0.075), inch(1))
    body = Pos(0, 0, inch(CO_BRACKET_T)) * Cylinder(inch(CO_DISC_D / 2), inch(CO_BODY_H), align=(C, C, MIN))
    body += Pos(0, 0, inch(CO_BRACKET_T + CO_BODY_H)) * Cylinder(inch(CO_BTN_D / 2), inch(CO_BTN_H), align=(C, C, MIN))
    for sx in (-1, 1):
        body += Pos(inch(sx * (CO_DISC_D / 2 + CO_TERM_L / 2 - 0.05)), 0, inch(CO_BRACKET_T + CO_BODY_H - 0.12)) * Box(
            inch(CO_TERM_L), inch(0.25), inch(0.03), align=(C, C, MIN))
    cx, cy = polar(co_r, co_ang)
    cutoff = _w(tag(Pos(inch(cx), inch(cy), 0) * Rot(0, 0, co_ang - 90) * Rot(0, 180, 0) * (br + body),
                    "cutoff_160F_Senasys_432-301A15-617", "orangered"))
    safety = [cutoff]

    # ---------------- valve: far adapter -> street elbow (down) -> street elbow (front, +Y) -> close nipple -> solenoid
    x1 = x_adp_end - NPT12_ENGAGE + SE_B                # both elbow centres (beyond the far end)
    z2 = z_o - (SE_A - NPT12_ENGAGE) - SE_B              # lower elbow centre = solenoid port centreline
    se1 = street_elbow((x1, 0, z_o), (-1, 0, 0), (0, 0, -1), "street_elbow_1_K90ESS.5SS")
    se2 = street_elbow((x1, 0, z2), (0, 0, 1), (0, 1, 0), "street_elbow_2_K90ESS.5SS")
    yn0 = SE_A - NPT12_ENGAGE                            # nipple end inside elbow 2
    nip = Pos(inch(x1), inch(yn0), inch(z2)) * Y_AX * Cylinder(inch(NPT12_OD / 2 - 0.002), inch(NIP_LEN), align=(C, C, MIN))
    nip -= Pos(inch(x1), inch(yn0 - 0.1), inch(z2)) * Y_AX * Cylinder(inch(0.31), inch(NIP_LEN + 0.2), align=(C, C, MIN))
    nipple = tag(nip, "close_nipple_1/2in_x_1-1/8in_316", "lightgray")
    yv0 = yn0 + NIP_LEN - NPT12_ENGAGE                   # solenoid inlet port face
    sol = _wbox(x1 - SOL_BODY_Y / 2, x1 + SOL_BODY_Y / 2, yv0, yv0 + SOL_PORT_L, z2 - SOL_BODY_X / 2, z2 + SOL_BODY_X / 2)
    sol -= Pos(inch(x1), inch(yv0 - 0.01), inch(z2)) * Y_AX * Cylinder(inch(NPT12_OD / 2), inch(NPT12_ENGAGE + 0.01), align=(C, C, MIN))
    sol -= Pos(inch(x1), inch(yv0 + SOL_PORT_L - NPT12_ENGAGE), inch(z2)) * Y_AX * Cylinder(
        inch(NPT12_OD / 2), inch(NPT12_ENGAGE + 0.01), align=(C, C, MIN))
    coil = Pos(inch(x1), inch(yv0 + SOL_PORT_L / 2), inch(z2 + SOL_BODY_X / 2)) * Cylinder(
        inch(SOL_W / 2), inch(SOL_TOTAL - SOL_BODY_X), align=(C, C, MIN))
    solenoid = tag(sol + coil, "solenoid_USS2-00069", "dimgray")
    valve = [se1, se2, nipple, solenoid]

    # ---------------- electronics: same Hammond 1554J2GY + gland drilling as the shower.
    # Local enclosure frame (w = depth from the floor, v = across, u = along) -> world:
    # w -> -Z (floor UP, lid DOWN), v -> +Y (DT gland wall faces the room), u -> +X (cord wall faces the plug end).
    x_e0 = H_ENC_X1 - ENC_L / IN
    y_c = H_ENC_YB + ENC_W / IN / 2
    enc_pl = Plane(origin=(inch(x_e0), inch(y_c), inch(H_ENC_ZT)), x_dir=(0, 0, -1), z_dir=(1, 0, 0))

    def E(shape):
        return enc_pl.location * shape

    def ebox(du, dv, dw, u0, v0, w0):
        return E(Pos(w0 + dw / 2, v0 + dv / 2, u0 + du / 2) * Box(dw, dv, du))

    def to_global(w, v_, u):
        return (inch(x_e0) + u, inch(y_c) + v_, inch(H_ENC_ZT) - w)

    wt = ENC_WALL
    base = ebox(ENC_L, ENC_W, ENC_BASE_D, 0, -ENC_W / 2, 0) - ebox(ENC_L - 2 * wt, ENC_W - 2 * wt, ENC_BASE_D, wt, -ENC_W / 2 + wt, wt)
    lid = ebox(ENC_L, ENC_W, ENC_D - ENC_BASE_D, 0, -ENC_W / 2, ENC_BASE_D) - ebox(
        ENC_L - 2 * wt, ENC_W - 2 * wt, ENC_D - ENC_BASE_D - wt, wt, -ENC_W / 2 + wt, ENC_BASE_D)
    w_pan = wt + ENC_BOSS_H
    panel = ebox(ENC_PANEL[0], ENC_PANEL[1], ENC_PANEL[2], (ENC_L - ENC_PANEL[0]) / 2, -ENC_PANEL[1] / 2, w_pan)
    w_c = w_pan + ENC_PANEL[2]
    psu = ebox(PSU[0], PSU[1], PSU[2], 52, -38, w_c)
    relay = ebox(RELAY[0], RELAY[1], RELAY[2], 92.0, 8, w_c)
    wagos = [("wago_221-413_hot", WAGO413, 18, -36.35), ("wago_221-413_neutral", WAGO413, 18, -14.35),
             ("wago_221-413_ground", WAGO413, 18, 7.65), ("wago_221-415_+12V", WAGO415, 51, 6),
             ("wago_221-415_GND", WAGO415, 71.5, 6)]
    w_g = 26.0
    # same holes as the shower box; on the sink the element cord takes the +10 mm M20 (outer, so its
    # loop radius is >= CORD_BEND_R) and the power cord the -24 mm one.
    glands = [("gland_M20_power_cord", "M20", "bot", -24), ("gland_M20_element_cord", "M20", "bot", 10),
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
    hole_cut, gland_ends = [], {}
    for name, size, wall, vv in glands:
        thr, hexd, hexh, domed, domeh, nutd, prot = GLAND[size]
        g = Pos(0, 0, -wt - prot) * Cylinder(nutd / 2, prot, align=(C, C, MIN))
        g += Pos(0, 0, -wt) * Cylinder(thr / 2 - 0.05, wt, align=(C, C, MIN))
        g += Cylinder(hexd / 2, hexh, align=(C, C, MIN))
        g += Pos(0, 0, hexh) * Cylinder(domed / 2, domeh, align=(C, C, MIN))
        hcyl = Cylinder(thr / 2, wt, align=(C, C, MIN))
        if wall == "bot":
            g = Pos(w_g, vv, 0) * Rot(180, 0, 0) * g
            hc = Pos(w_g, vv, 0) * hcyl
            gland_ends[name] = (w_g, vv, -(hexh + domeh))
        elif wall == "top":
            g = Pos(w_g, vv, ENC_L) * g
            hc = Pos(w_g, vv, ENC_L - wt) * hcyl
            gland_ends[name] = (w_g, vv, ENC_L + hexh + domeh)
        else:
            g = Pos(w_g, ENC_W / 2, vv) * Rot(-90, 0, 0) * g
            hc = Pos(w_g, ENC_W / 2 - wt, vv) * Rot(-90, 0, 0) * hcyl
            gland_ends[name] = (w_g, ENC_W / 2 + hexh + domeh, vv)
        elec.append(tag(E(g), name, "dimgray"))
        hole_cut.append(E(hc))
    for hc in hole_cut:
        elec[0] = tag(elec[0] - hc, elec[0].label, "gainsboro")
    z_r0 = v["z_ef0"] - ELEM_HOUSING_L
    l630 = _w(tag(cyl(L630R_D / 2, L630R_L, z_r0 - L630R_L, x=eoff), "cord_connector_L6-30R_Leviton_2623", "black"))
    elec.append(l630)

    def cable(points, d_in, label, t0, t1):
        path = Spline(*points, tangents=[t0, t1])
        prof = Plane(origin=points[0], z_dir=path.tangent_at(0)) * Circle(inch(d_in / 2))
        return tag(sweep(prof, path), label, "black")

    # element cord: straight out of the L6-30R along -X, one horizontal U-turn (radius = half the
    # gland offset, >= CORD_BEND_R) back into the cord wall. No height added; the loop is the unplug slack.
    gx, gy, gz = to_global(*gland_ends["gland_M20_element_cord"])
    x0, z0 = inch(z_r0 - L630R_L - 0.02), inch(e_el)
    Rl = gy / 2
    xa = min(gx, x0 - inch(0.3))
    zs = [z0 + (gz - z0) * f for f in (0, 0.1, 0.3, 0.5, 0.7, 1.0)]
    pts = [(x0, 0, zs[0]), (xa, 0, zs[1]), (xa - Rl * 0.7071, Rl * (1 - 0.7071), zs[2]), (xa - Rl, Rl, zs[3]),
           (xa - Rl * 0.7071, Rl * (1 + 0.7071), zs[4]), (gx, gy, zs[5])]
    elec.append(cable(pts, CORD_D, "cord_element_14-3_SJOOW", (-1, 0, 0), (1, 0, 0)))
    loop_r = Rl / IN
    px, py, pz = to_global(*gland_ends["gland_M20_power_cord"])
    elec.append(tag(Pos(px, py, pz) * Rot(0, -90, 0) * Cylinder(inch(CORD_D / 2), inch(1.0), align=(C, C, MIN)),
                    "cord_power_14-3_SJOOW_to_wall_outlet_(stub)", "black"))
    x, y, z = to_global(*gland_ends["gland_M16_DT06-6S_control"])
    pts = [(x, y, z), (x, y + inch(0.30), z), (x - inch(0.25), y + inch(0.50), z), (x - inch(0.8), y + inch(0.55), z),
           (x - inch(1.4), y + inch(0.55), z)]
    elec.append(cable(pts, PIGTAIL_D, "pigtail_connector_control_DT06-6S", (0, 1, 0), (-1, 0, 0)))
    elec.append(tag(Pos(x - inch(1.4), y + inch(0.55), z) * Box(DT6[0], DT6[2], DT6[1], align=(MAX, C, C)),
                    "connector_control_DT06-6S", "darkslategray"))

    # ---------------- mount: two wall clamps round the tube + HDPE hanger for the enclosure
    mount = []
    if v["welded"]:                      # rev C positions, between the ports
        wcz = (z_sp0 + 3.60, z_sp0 + 8.10)
    else:                                # port-spool stack: both on the plain 6" section, clear of its clamp rings
        p0, p1 = plains[-1]
        off = CLAMP3_W / 2 + 0.15 + WCLAMP_W / 2
        wcz = (p0 + off, p1 - off)
    for i, zc in enumerate(wcz):
        z0_ = zc - WCLAMP_W / 2
        cl = ring(r_t + WCLAMP_CUSH + WCLAMP_T, r_t + WCLAMP_CUSH, WCLAMP_W, z0_)
        cl += Pos(0, inch((WALL_Y + (-(r_t + WCLAMP_CUSH))) / 2), inch(zc)) * Box(
            inch(1.8), inch(-(r_t + WCLAMP_CUSH) - WALL_Y), inch(WCLAMP_W))
        cl -= cyl(r_t + WCLAMP_CUSH, WCLAMP_W + 0.2, z0_ - 0.1)
        mount.append(_w(tag(cl, f"wall_clamp_{i+1}_3in_standoff_(generic)", "silver")))
        mount.append(_w(tag(ring(r_t + WCLAMP_CUSH, r_t, WCLAMP_W, z0_), f"wall_clamp_{i+1}_cushion_EPDM", "black")))
    zt = H_ENC_ZT + PLATE_T
    y_f = H_ENC_YB + ENC_W / IN
    mount.append(tag(_wbox(x_e0, H_ENC_X1, H_ENC_YB, y_f, H_ENC_ZT, zt), "enclosure_hanger_plate_HDPE_(custom)", "khaki"))
    aw, ah = H_HANGER_ARM
    for i, xc in enumerate(H_HANGER_X):
        mount.append(tag(_wbox(xc - aw / 2, xc + aw / 2, WALL_Y + PLATE_T, H_ENC_YB - 0.01, zt - ah, zt),
                         f"enclosure_hanger_arm_{i+1}_HDPE_(custom)", "khaki"))
    mount.append(tag(_wbox(min(H_HANGER_X) - 0.6, max(H_HANGER_X) + 0.6, WALL_Y, WALL_Y + PLATE_T, zt - 2.0, zt),
                     "enclosure_hanger_wall_plate_HDPE_(custom)", "khaki"))

    layers = {"shell": shell, "ports": ports, "internals": internals, "safety": safety,
              "valve": valve, "electronics": elec, "mount": mount}

    # ---------------- insulation (optional): sleeve between the 3" clamps + far-cap pad
    if insulation:
        zf0 = z_jb + CLAMP3_W / 2 + 0.02
        zf1 = z_jt - CLAMP3_W / 2 - 0.02
        foam = _w(tag(ring(r_t + FOAM_T, r_t, zf1 - zf0, zf0), "f", "lightgreen"))
        for x_c, ang in ((x_in, H_IN_ANG), (x_sn, H_SN_ANG)):                  # open collars at the ports
            foam -= _w(Pos(0, 0, inch(x_c)) * radial(Cylinder(inch(HC_OD / 2 + 0.15), inch(6), align=(C, C, MIN)), ang))
        for zc in list(wcz) + list(v["joints"]):                               # wall clamps + mid 3" clamps
            w_ = WCLAMP_W if zc in wcz else CLAMP3_W
            foam -= _w(ring(r_t + FOAM_T + 1.0, r_t - 0.01, w_ + 0.06, zc - w_ / 2 - 0.03))
        foam = tag(foam, "foam_sleeve_0.5in_closed_cell", "lightgreen")
        pad = cyl(CAP_FACE_R - 0.02, FOAM_T, z_top) - cyl(FER15_FLANGE_OD / 2 + 0.1, 2, z_top - 0.5, x=-H_OUT_OFFSET)
        pad = _w(tag(pad, "foam_far_cap_pad_0.5in_closed_cell", "lightgreen"))
        layers["insulation"] = [foam, pad]

    groups = [Compound(children=vv, label=k) for k, vv in layers.items()]
    unit = Compound(children=groups, label=f"jimmy_shower_v2_tank_{variant}_{L:g}in_horizontal")
    tw_tip = r_th0 - TW_PEN
    R = SPOOL_ID / 2
    bore_top = H_OUT_OFFSET + FER15_ID / 2               # air can only sit above the outlet bore top
    d = min(bore_top, R)
    seg = R * R * math.acos(d / R) - d * math.sqrt(R * R - d * d)
    info = {"variant": variant, "orient": "horizontal", "tank_len": L, "joints": len(v["joints"]) + 2,
            "sections": [(k, round(a_, 3), round(b_, 3)) for k, a_, b_ in v["secs"]],
            "elem_offset": eoff, "x_in": x_in, "x_sn": x_sn, "x_in_from_el_face": x_in - z_sp0,
            "x_sn_from_el_face": x_sn - z_sp0, "tw_tip_r": tw_tip,
            "tw_to_upper_leg_top": eoff - ELEM_SHEATH_D / 2 - TW_TUBE_OD / 2,
            "solenoid_port_z": z2, "coil_top": z2 + SOL_TOTAL - SOL_BODY_X / 2, "sol_bottom": z2 - SOL_BODY_X / 2,
            "outlet_bore_top": bore_top, "air_ml": seg * L * 16.387,
            "tank_ml": math.pi * R * R * L * 16.387, "cord_loop_r": loop_r, "enc_x0": x_e0, "wall_clamps": wcz}
    return unit, layers, info


CLEARANCE_PAIRS_H = [("cutoff", "clamp_3in_element_end"), ("cutoff", "clamp_1.5in_element"), ("cutoff", "ferrule_1.5in_element"),
                     ("cutoff", "enclosure_base"), ("cutoff", "gland_M16_cutoff"),
                     ("coupling_cold_inlet", "clamp_3in_element_end"), ("coupling_cold_inlet", "clamp_3in_mid_1"),
                     ("coupling_sensor", "clamp_3in_mid_1"), ("coupling_sensor", "clamp_3in_mid_2"),
                     ("thermowell", "element"), ("ntc_probe", "element"), ("element", "spool"), ("element", "ferrule"),
                     ("coupling_cold_inlet", "wall_clamp_1_3in"), ("coupling_sensor", "wall_clamp_1_3in"),
                     ("coupling_sensor", "wall_clamp_2_3in"), ("wall_clamp_1_3in", "clamp_3in_mid_2"), ("wall_clamp_2_3in", "clamp_3in_far_end"),
                     ("clamp_1.5in_far", "clamp_3in_far_end"), ("street_elbow_1", "clamp_1.5in_far"),
                     ("solenoid", "clamp_1.5in_far"), ("solenoid", "adapter_1.5in"), ("solenoid", "clamp_3in_far_end"),
                     ("solenoid", "end_cap_far_end"), ("street_elbow_2", "clamp_3in_far_end"),
                     ("clamp_1.5in_element", "clamp_3in_element_end"), ("clamp_1.5in_element", "enclosure_base"),
                     ("clamp_1.5in_element", "enclosure_hanger"), ("enclosure_base", "clamp_3in_element_end"),
                     ("enclosure_base", "port_bung_cold_inlet"),
                     ("gland_M16_cutoff", "clamp_3in_element_end"), ("gland_M12_solenoid", "clamp_3in_element_end"),
                     ("enclosure_hanger_arm_1", "cord_connector_L6-30R"), ("enclosure_hanger_arm_2", "cord_connector_L6-30R"),
                     ("enclosure_hanger_arm_1", "element"), ("cord_element", "cord_power"),
                     ("cord_element", "enclosure_base"), ("cord_element", "cord_connector_L6-30R"),
                     ("cord_element", "enclosure_hanger_wall"), ("connector_control", "enclosure_base"),
                     ("relay", "psu"), ("relay", "gland_M12_ntc"), ("psu", "gland_M16_cutoff_leads")]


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
                   ("coupling_hot_outlet", "wall_clamp_2_3in"), ("coupling_cold_inlet", "wall_clamp_1_3in"),
                   ("coupling_sensor", "enclosure_saddle_block_2"), ("coupling_sensor", "enclosure_base"),
                   ("coupling_hot_outlet", "clamp_3in_top"), ("coupling_hot_outlet", "clamp_3in_mid_4"),
                   ("coupling_cold_inlet", "clamp_3in_bottom"), ("coupling_cold_inlet", "clamp_3in_mid_1"),
                   ("coupling_sensor", "clamp_3in_mid_2"), ("coupling_sensor", "clamp_3in_mid_3"),
                   ("solenoid", "enclosure_base"), ("solenoid", "thermowell"), ("solenoid", "wall_clamp_2_3in"),
                   ("close_nipple", "clamp_3in_top"), ("solenoid", "clamp_3in_top"), ("solenoid", "clamp_3in_mid_4"),
                   ("cord_element", "cord_connector_L6-30R"), ("cord_element", "clamp_1.5in"),
                   ("thermowell", "element"), ("ntc_probe", "element"), ("element", "spool"), ("element", "ferrule"),
                   ("wall_clamp_1_3in", "clamp_3in_mid_1"), ("wall_clamp_1_3in", "clamp_3in_mid_2"),
                   ("wall_clamp_2_3in", "clamp_3in_mid_3"), ("wall_clamp_2_3in", "clamp_3in_mid_4"),
                   ("enclosure_saddle_block_1", "clamp_3in_mid_3"), ("enclosure_saddle_block_2", "clamp_3in_mid_4"),
                   ("enclosure_base", "spool"), ("enclosure_base", "clamp_3in_mid_3"), ("enclosure_base", "clamp_3in_mid_4"),
                   ("enclosure_backing_plate", "spool"), ("enclosure_backing_plate", "clamp_3in_mid_4"),
                   ("cord_element", "clamp_3in_bottom"), ("cord_element", "gland_M20_power_cord"),
                   ("relay", "psu"), ("relay", "gland_M12_ntc"), ("psu", "gland_M16_cutoff_leads"),
                   ("wago_221-413_ground", "gland_M16_DT06-6S_control"), ("psu", "enclosure_lid"),
                   ("connector_control", "thermowell"), ("cord_power", "cord_element")]


def clearances(layers, pairs=None):
    parts = {s.label: s for v in layers.values() for s in v}
    res = []
    for a, b in (pairs or CLEARANCE_PAIRS):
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
    horiz = info.get("orient") == "horizontal"
    if horiz:
        band = TC3_FLANGE_OD / 2 if False else CLAMP3_OD / 2
        print("HORIZONTAL: L x H x D = %.2f x %.2f x %.2f in (X along wall x Z x Y from the wall plane)"
              % (bb.size.X / IN, bb.size.Z / IN, bb.max.Y / IN - WALL_Y))
        print("parts outside the 3in clamp-ring height band (z +-%.3f):" % band)
        for k, v in layers.items():
            for s_ in v:
                b_ = s_.bounding_box()
                if b_.max.Z / IN > band + 1e-3 or b_.min.Z / IN < -band - 1e-3:
                    print("   %-44s z %.3f .. %.3f" % (s_.label, b_.min.Z / IN, b_.max.Z / IN))
    else:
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
    for c in clearances(layers, CLEARANCE_PAIRS_H if horiz else None):
        print("   %-28s %-28s %6.3f" % c)
