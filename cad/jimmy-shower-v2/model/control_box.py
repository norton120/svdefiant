"""Jimmy Shower V2 - control box #1 (sinks), build123d model.

    python model/control_box.py

Decora wallplate + blank insert (display window and 3 button holes), Adafruit 326
OLED on standoffs, 3 x 12 mm tactile buttons, 4 x 6 cm protoboard carrying the
XIAO ESP32-C3, MPM3610 buck, two AO3406 MOSFET drivers (element relay, solenoid),
the trigger input terminal and its RC filter, all in a Carlon B114R
single-gang old-work box. Rev B (2026-12-24): the solenoid and the trigger moved
to the control box. Dimensions are from cad/jimmy-shower-v2/bom.md s4.
Anything tagged "ASSUMED" is not from a datasheet: measure before cutting.

Units mm. Origin: centre of the plate opening, z = 0 at the plate / insert front
face, -z into the wall. +Y up, +X right (viewed from the room).
"""
import os
from build123d import Align, Box, Color, Compound, Cylinder, Pos, export_step, export_stl

IN = 25.4
C, MIN, MAX = Align.CENTER, Align.MIN, Align.MAX

# ---- wallplate / insert (bom C11, C12)
PLATE_W, PLATE_H = 2.75 * IN, 4.50 * IN   # Leviton 80401 standard-size 1-gang (2-3/4 x 4-1/2 in)
PLATE_DEPTH = 0.25 * IN                    # ASSUMED plate rim depth
PLATE_SKIN = 1.5                           # ASSUMED moulding thickness
OPEN_W, OPEN_H = 33.3, 66.7                # bom C12, Decora opening 1.31 x 2.62 in
INSERT_T = 3.0                             # bom s4 depth table (~3 mm)
STRAP_W, STRAP_H, STRAP_T = 44.0, 92.0, 1.0  # ASSUMED strap frame on the 80414 insert
STRAP_WIN = (36.0, 70.0)                   # ASSUMED strap window
SCREW_CC = 3.28 * IN                       # bom s4 (box screws 3.28 in apart)

# ---- box (bom C10): Carlon B114R, 4-1/8 x 2-1/4 x 2-3/4 in deep outside
BOX_H, BOX_W, BOX_D = 4.125 * IN, 2.25 * IN, 2.75 * IN
BOX_WALL = 3.0                             # ASSUMED -> ~51 mm inside width (bom s4 says ~51)
BOSS_D = 7.0                               # ASSUMED screw boss diameter

# ---- display (bom C1): Adafruit 326
OLED_PCB = (26.7, 29.2, 1.6)               # W x H from bom C1; 1.6 mm FR4 ASSUMED
OLED_GLASS = (26.6, 19.0, 1.4)             # active glass 26.6 x 19 (bom); 1.4 thick ASSUMED
OLED_HOLES = (24.0, 24.2)                  # 24 mm apart (bom) horizontally; vertical ASSUMED
OLED_STANDOFF = 5.0                        # bom s4 (5 mm standoffs)

# ---- buttons (bom C7): Adafruit 1010, 12 x 12 mm
BTN = 12.0
BTN_BODY_H = 3.5                           # ASSUMED switch body height
BTN_STEM = (6.5, 3.8)                      # ASSUMED stem size / height (7.3 mm total)
BTN_PROUD = 1.0                            # cap stands 1 mm proud of the insert (assembly choice)
BTN_HOLE = 12.6                            # insert cut-out (cap + 0.3 mm each side)

# ---- carrier and modules (bom C2, C3, C4, C8)
PB = (40.0, 60.0, 1.6)                     # protoboard 4 x 6 cm
XIAO = (17.8, 21.0, 3.5)                   # 21 x 17.8 (bom); 3.5 mm with shield ASSUMED
XIAO_HDR = 6.5                             # ASSUMED header height (module total ~10 mm, bom)
BUCK = (17.8, 15.2, 4.5)                   # Adafruit 4739: size not published, ASSUMED
MOSFET = (17.7, 25.4, 7.2)                 # Adafruit 5648, bom C4 (25.4 x 17.7 x 7.2)
TERM2 = (5.0, 6.0, 9.0)                    # Adafruit 2138 2-pin 0.1" terminal, "9 x 6 x 5 mm"; axis order ASSUMED (9 = height)

# ---- stack (z)
Z_INS_B = -INSERT_T
GAP = 8.0                                  # insert back -> board front; set by the button height
Z_PB_F = Z_INS_B - GAP
Z_PB_B = Z_PB_F - PB[2]
Z_BOX_F = -PLATE_DEPTH


def box(sx, sy, sz, x, y, z, align=(C, C, MIN)):
    return Pos(x, y, z) * Box(sx, sy, sz, align=align)


def tag(s, label, color):
    s.label = label
    s.color = Color(color)
    return s


def build():
    # layout on the front face
    oled_y = OPEN_H / 2 - 2.0 - OLED_PCB[1] / 2     # top of the opening
    btn = {"up": (7.5, -8.5), "down": (-7.5, -8.5), "heat": (0.0, -23.5)}

    # ---------------- plate
    plate = box(PLATE_W, PLATE_H, PLATE_DEPTH, 0, 0, 0, (C, C, MAX))
    plate -= box(PLATE_W - 2 * PLATE_SKIN, PLATE_H - 2 * PLATE_SKIN, PLATE_DEPTH - PLATE_SKIN, 0, 0, -PLATE_SKIN, (C, C, MAX))
    plate -= box(OPEN_W, OPEN_H, 20, 0, 0, 5, (C, C, MAX))
    plate = tag(plate, "wallplate_Leviton_80401-W", "white")
    ins = box(OPEN_W, OPEN_H, INSERT_T, 0, 0, 0, (C, C, MAX))
    ins -= box(OLED_GLASS[0] + 0.4, OLED_GLASS[1] + 0.4, 10, 0, oled_y + 2.0, 5, (C, C, MAX))   # display window
    for x, y in btn.values():
        ins -= box(BTN_HOLE, BTN_HOLE, 10, x, y, 5, (C, C, MAX))
    ins = tag(ins, "insert_Leviton_80414-W_cut", "white")
    strap = box(STRAP_W, STRAP_H, STRAP_T, 0, 0, Z_BOX_F, (C, C, MIN))
    strap -= box(STRAP_WIN[0], STRAP_WIN[1], 5, 0, 0, Z_BOX_F - 1, (C, C, MIN))
    for s in (-1, 1):
        strap -= Pos(0, s * SCREW_CC / 2, Z_BOX_F - 1) * Cylinder(1.9, 5, align=(C, C, MIN))
    strap = tag(strap, "insert_strap_(ASSUMED_form)", "silver")

    # ---------------- box
    bx = box(BOX_W, BOX_H, BOX_D, 0, 0, Z_BOX_F, (C, C, MAX))
    bx -= box(BOX_W - 2 * BOX_WALL, BOX_H - 2 * BOX_WALL, BOX_D - BOX_WALL + 1, 0, 0, Z_BOX_F + 1, (C, C, MAX))
    for s in (-1, 1):
        boss = Pos(0, s * SCREW_CC / 2, Z_BOX_F) * Cylinder(BOSS_D / 2, BOX_D - BOX_WALL, align=(C, C, MAX))
        boss += box(BOSS_D, BOX_H / 2 - BOX_WALL - SCREW_CC / 2 + 0.5, BOX_D - BOX_WALL, 0,
                    s * (SCREW_CC / 2 + (BOX_H / 2 - BOX_WALL - SCREW_CC / 2) / 2), Z_BOX_F, (C, C, MAX))
        boss -= Pos(0, s * SCREW_CC / 2, Z_BOX_F + 1) * Cylinder(1.6, 30, align=(C, C, MAX))
        bx += boss
    bx = tag(bx, "box_Carlon_B114R", "lightskyblue")

    # ---------------- display
    z_glass_f = Z_INS_B
    glass = tag(box(*OLED_GLASS, 0, oled_y + 2.0, z_glass_f, (C, C, MAX)), "oled_glass_Adafruit_326", "black")
    z_opcb_f = z_glass_f - OLED_GLASS[2]
    opcb = tag(box(*OLED_PCB, 0, oled_y, z_opcb_f, (C, C, MAX)), "oled_pcb_Adafruit_326", "navy")
    z_opcb_b = z_opcb_f - OLED_PCB[2]
    so = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            so.append(Pos(sx * OLED_HOLES[0] / 2, oled_y + sy * OLED_HOLES[1] / 2, Z_PB_F) * Cylinder(2.0, z_opcb_b - Z_PB_F, align=(C, C, MIN)))
    display = [glass, opcb] + [tag(s, f"oled_standoff_M2_{i+1}", "goldenrod") for i, s in enumerate(so)]
    assert abs((z_opcb_b - Z_PB_F) - OLED_STANDOFF) < 0.6, "OLED standoff height drifted"

    # ---------------- buttons
    buttons = []
    cap_top = BTN_PROUD
    z_body_t = Z_PB_F + BTN_BODY_H
    z_stem_t = z_body_t + BTN_STEM[1]
    for name, (x, y) in btn.items():
        sw = box(BTN, BTN, BTN_BODY_H, x, y, Z_PB_F)
        sw += box(BTN_STEM[0], BTN_STEM[0], BTN_STEM[1], x, y, z_body_t)
        buttons.append(tag(sw, f"button_{name}_switch_Adafruit_1010", "dimgray"))
        cap = box(BTN - 0.5, BTN - 0.5, cap_top - z_body_t - 0.2, x, y, z_body_t + 0.2)
        cap -= box(BTN_STEM[0] + 0.1, BTN_STEM[0] + 0.1, BTN_STEM[1] - 0.2, x, y, z_body_t + 0.2)
        buttons.append(tag(cap, f"button_{name}_cap_Adafruit_1010", "royalblue"))

    # ---------------- boards
    pb = tag(box(*PB, 0, 0, Z_PB_B), "protoboard_Adafruit_4785", "seagreen")
    boards = [pb]
    # standoffs sit where the rear face is free, so their screw heads clear the rear modules
    for i, (x, y, d) in enumerate([(15.4, 9.5, 3.0), (-15.4, 9.5, 3.0), (12.0, -28.0, 4.0), (-12.0, -28.0, 4.0)]):
        boards.append(tag(Pos(x, y, Z_PB_F) * Cylinder(d / 2, GAP, align=(C, C, MIN)), f"board_standoff_{i+1}", "white"))
    # rear side (towards -z)
    xy_xiao = (-11.1, 18.0)
    for s in (-1, 1):
        boards.append(tag(box(2.54, 17.8, XIAO_HDR, xy_xiao[0] + s * 7.62, xy_xiao[1], Z_PB_B, (C, C, MAX)),
                          f"xiao_header_{'L' if s < 0 else 'R'}", "black"))
    boards.append(tag(box(*XIAO, *xy_xiao, Z_PB_B - XIAO_HDR, (C, C, MAX)), "mcu_Seeed_XIAO_ESP32-C3", "dimgray"))
    boards.append(tag(box(*BUCK, 10.5, 19.4, Z_PB_B, (C, C, MAX)), "buck_Adafruit_4739_MPM3610", "purple"))
    boards.append(tag(box(*MOSFET, -9.6, -12.7, Z_PB_B, (C, C, MAX)), "mosfet_driver_relay_Adafruit_5648", "purple"))
    boards.append(tag(box(*MOSFET, 9.6, -12.7, Z_PB_B, (C, C, MAX)), "mosfet_driver_solenoid_Adafruit_5648", "purple"))
    boards.append(tag(box(6.0, 2.5, 2.5, -11.0, 3.6, Z_PB_B, (C, C, MAX)), "ntc_divider_10k_+_0.1uF", "tan"))
    boards.append(tag(box(6.0, 2.5, 2.5, -2.5, 3.6, Z_PB_B, (C, C, MAX)), "gate_pulldowns_10k_x2", "tan"))
    boards.append(tag(box(6.0, 2.5, 2.5, 5.0, 3.6, Z_PB_B, (C, C, MAX)), "trigger_rc_1k_+_0.1uF", "tan"))
    boards.append(tag(box(*TERM2, 11.0, 4.5, Z_PB_B, (C, C, MAX)), "trigger_terminal_Adafruit_2138", "green"))

    layers = {"plate": [plate, ins, strap], "box": [bx], "display": display, "buttons": buttons, "boards": boards}
    asm = Compound(children=[Compound(children=v, label=k) for k, v in layers.items()], label="jimmy_shower_v2_control_box_1")
    return asm, layers


def fit_report(layers):
    import itertools
    parts = [s for v in layers.values() for s in v]
    hits = []
    for a, b in itertools.combinations(parts, 2):
        v = (a & b).volume
        if v > 0.05:
            hits.append((a.label, b.label, round(v, 2)))
    inner = box(BOX_W - 2 * BOX_WALL, BOX_H - 2 * BOX_WALL, BOX_D - BOX_WALL, 0, 0, Z_BOX_F, (C, C, MAX))
    rear = [s for k in ("display", "buttons", "boards") for s in layers[k]]
    behind = Compound(children=rear)
    bb = behind.bounding_box()
    depth_used = -bb.min.Z
    out_of_box = []
    for s in rear:
        sb = s.bounding_box()
        if sb.max.Z <= Z_BOX_F + 1e-6:      # fully behind the wall plane must be inside the box
            if (s - inner).volume > 0.05:
                out_of_box.append(s.label)
    return hits, depth_used, out_of_box, bb


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "..", "out")
    asm, layers = build()
    export_step(asm, os.path.join(out, "control_box.step"))
    for k, v in layers.items():
        export_stl(Compound(children=v), os.path.join(out, "stl", f"control_box_{k}.stl"), tolerance=0.05, angular_tolerance=0.3)
    hits, depth, oob, bb = fit_report(layers)
    print("clashes:", hits)
    print("parts behind the wall outside the box cavity:", oob)
    print(f"stack depth from plate face: {depth:.1f} mm; box inside back at {-(PLATE_DEPTH + BOX_D - BOX_WALL):.1f} mm "
          f"-> {PLATE_DEPTH + BOX_D - BOX_WALL - depth:.1f} mm free for cable / strain relief")
    print(f"electronics footprint {bb.size.X:.1f} x {bb.size.Y:.1f} mm vs box inside {BOX_W - 2*BOX_WALL:.1f} x {BOX_H - 2*BOX_WALL:.1f} mm")
