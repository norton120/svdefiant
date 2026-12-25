"""Jimmy Shower V2 - wiring schematic (tank unit + control box #1).

    python schematics/wiring.py            -> schematics/wiring.svg  (+ wiring.png preview)

Text source for wiring.svg (schemdraw). Part numbers from cad/jimmy-shower-v2/bom.md.
Connector pinout follows the wiki (Jimmy-Shower-V2, Architecture and controls): DT 6-pin.
"""
import os
import sys
import schemdraw
import schemdraw.elements as elm

HERE = os.path.dirname(os.path.abspath(__file__))
FS = 9      # label font size
FSS = 7.5   # small font


def draw(d):
    def line(*pts, color="black", lw=1.2):
        for a, b in zip(pts, pts[1:]):
            d.add(elm.Line(color=color, lw=lw).at(a).to(b))

    def dot(p):
        d.add(elm.Dot().at(p))

    def text(p, s, size=FS, halign="center", valign="center", color="black"):
        d.add(elm.Label().at(p).label(s, fontsize=size, halign=halign, valign=valign, color=color))

    def rect(x0, y0, x1, y1, title=None, ls="-", color="black", tsize=FS, tpos="top"):
        for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            d.add(elm.Line(ls=ls, color=color, lw=1.0).at(a).to(b))
        if title:
            if tpos == "top":
                text(((x0 + x1) / 2, y1 + 0.45), title, tsize, color=color)
            else:
                text(((x0 + x1) / 2, (y0 + y1) / 2), title, tsize, color=color)

    def pin(p, name, side, size=FSS):
        dx = {"l": 0.15, "r": -0.15, "t": 0, "b": 0}[side]
        dy = {"l": 0, "r": 0, "t": -0.3, "b": 0.3}[side]
        ha = {"l": "left", "r": "right", "t": "center", "b": "center"}[side]
        text((p[0] + dx, p[1] + dy), name, size, halign=ha)

    # ------------------------------------------------------------ frames
    rect(-1, -3.5, 47.5, 33.5, None, ls="--", color="gray")
    text((-0.6, 33.0), "TANK UNIT  (Hammond 1554J2GY enclosure on the tank, plus tank-mounted parts)", 10, halign="left", color="gray")
    rect(52, -8.2, 96, 24.5, None, ls="--", color="gray")
    text((52.4, 24.0), "CONTROL BOX #1  (Carlon B114R single-gang box, protoboard)", 10, halign="left", color="gray")

    # ------------------------------------------------------------ 120 V AC
    yG, yN, yL = 30, 27, 24
    rect(0, 22.5, 4.5, 31.5, "P1  power cord")
    text((2.2, 22.0), "14/3 SJOOW, NEMA 5-20P*\nto a dedicated 20 A GFCI outlet", FSS)
    for y, n in ((yG, "G (green)"), (yN, "N (white)"), (yL, "L (black)")):
        pin((4.5, y), n, "r")
    # buses to the element
    line((4.5, yG), (36, yG), color="green")
    line((4.5, yN), (36, yN))
    line((4.5, yL), (7, yL), color="black")
    dot((7, yL)); text((7, yL + 0.6), "W1 hot\n221-413", FSS)
    dot((9, yN)); text((9, yN + 0.6), "W2 neutral\n221-413", FSS)
    dot((11, yG)); text((11, yG + 0.6), "W3 ground\n221-413", FSS)
    # cutoff in series, then relay contact, then element X blade
    d.add(elm.Switch(nc=True).endpoints((7, yL), (13, yL)).label("S1  Senasys 432-301A15-617\n160 °F ±8 °F, manual reset, NC\n15 A @ 120 VAC  (on top cap)", fontsize=FSS, loc="bottom", ofst=0.3))
    line((13, yL), (18, yL))
    d.add(elm.Switch().endpoints((18, yL), (24, yL)).label("K1  TE T9AP1D52-12  contact\nSPST-NO, 25 A res @ 240 VAC\nswitches the hot leg", fontsize=FSS, loc="bottom", ofst=0.3))
    line((24, yL), (36, yL))
    text((30, yL - 0.7), "14 AWG", FSS)
    # element + L6-30R
    rect(36, 22.5, 44, 31.5, "E1  BrewHardware ELEMENT1650_TC")
    text((40, 22.0), "1650 W / 120 V = 13.75 A, 304 SS\nmated by L6-30R (Leviton 2623)", FSS)
    pin((36, yG), "G", "l"); pin((36, yN), "Y", "l"); pin((36, yL), "X", "l")
    line((36, yL), (39, yL))
    d.add(elm.ResistorIEC().endpoints((39, yL), (39, yN)).label("1650 W", fontsize=FSS, loc="bottom"))
    line((36, yN), (39, yN))
    line((36, yG), (42.5, yG), (42.5, 28.5))
    d.add(elm.Ground(lead=False, color="green").at((42.5, 28.5)))
    text((44.5, 27.6), "flange /\nsheath", FSS, halign="left")
    line((11, yG), (11, 32.2), (14, 32.2), color="green")
    d.add(elm.Ground(lead=False, color="green").at((14, 32.2)).theta(90))
    text((14.6, 32.2), "tank shell bond (clamp ear / cap)", FSS, halign="left", color="green")

    # ------------------------------------------------------------ PSU
    rect(2, 15, 12, 19.5, "PSU1  Mean Well IRM-30-12ST", tsize=FS)
    text((7, 17.3), "120 VAC → 12 VDC, 2.5 A (30 W)\nload ≈ 1.95 A in a burst", FSS)
    # PSU AC pins on top
    pin((7, 19.5), "L", "t"); pin((9, 19.5), "N", "t")
    line((7, yL), (7, 19.5))
    line((9, yN), (9, 19.5))  # crosses L without a dot
    text((5.2, 21.2), "PSU taps the hot BEFORE S1:\n12 V stays up when S1 trips", FSS)
    # DC pins on bottom
    pin((4, 15), "−V", "b"); pin((10, 15), "+V", "b")

    # ------------------------------------------------------------ 12 V buses
    # control-cable levels (tank J1 -> box J3), shared by both sides
    yP, yS, yR, yT, ySp, y0 = 14, 11, 8, 4, 2, 0
    line((10, 15), (10, yP), (40, yP), color="red")
    text((33.5, yP + 0.45), "+12 V  (W4, 221-415)", FSS, color="red")
    line((4, 15), (4, y0), (40, y0), color="blue")
    text((30, y0 - 0.5), "GND  (W5, 221-415)", FS, color="blue")

    # ---- relay coil branch (low side switched by the control box)
    xK = 18
    dot((xK, yP))
    d.add(elm.Inductor2(loops=3).endpoints((xK, yP), (xK, yR + 1)).label("K1 coil\n12 VDC, 144 Ω\n83 mA, 1 W", fontsize=FSS, loc="bottom", ofst=0.2))
    line((xK, yR + 1), (xK, yR), (40, yR))
    dot((xK, yR + 1))
    line((xK, yR + 1), (20.5, yR + 1)); dot((20.5, yP))
    d.add(elm.Diode().endpoints((20.5, yR + 1), (20.5, yP)).label("D1 1N4007", fontsize=FSS, loc="bottom", ofst=0.2))
    text((26, yR + 0.45), "RELAY DRIVE (coil low side)", FSS)

    # ---- solenoid branch (low side switched by the control box)
    xS = 31
    dot((xS, yP))
    d.add(elm.Inductor2(loops=3).endpoints((xS, yP), (xS, yS + 0.6)).label("SOL1  U.S. Solid USS2-00069\n12 VDC NC, 20 W, 1.67 A\n(on top outlet)", fontsize=FSS, loc="top", ofst=0.25))
    line((xS, yS + 0.6), (xS, yS), (40, yS))
    dot((xS, yS + 0.6)); dot((34, yP))
    line((xS, yS + 0.6), (34, yS + 0.6))
    d.add(elm.Diode().endpoints((34, yS + 0.6), (34, yP)).label("D2 1N4007\nat the coil", fontsize=FSS - 0.5, loc="bottom", ofst=0.15))
    text((37, yS - 0.45), "SOLENOID DRIVE", FSS)

    # ---- NTC
    xR = 35
    d.add(elm.Thermistor().endpoints((xR, yT), (xR, y0)).label("RT1  NTC 10 kΩ @25 °C, B 3435\nThermoMart NTC10K-C in\nthermowell PETF1202 (8.5\" up)", fontsize=FSS, loc="bottom", ofst=0.3))
    dot((xR, y0))
    line((xR, yT), (40, yT))
    text((37.5, yT + 0.45), "TEMP SENSE", FSS)
    text((39.6, ySp), "n/c", FSS - 0.5, halign="right")

    # ---- J1 control connector (tank side)
    rect(40, -1.5, 43, 15.5, None)
    text((41.5, 16.0), "J1 DT06-6S", FS)
    text((41.5, -2.2), "control, tank side\n(sockets: carry +12 V)", FSS)
    pins = ((yP, "1 +12V"), (y0, "2 GND"), (yR, "3 RLY"), (yT, "4 SENSE"), (yS, "5 SOL"), (ySp, "6 spare"))
    for y, n in pins:
        pin((40, y), n, "l", FSS - 1)
    for y, c in ((yP, "red"), (y0, "blue"), (yR, "black"), (yT, "black"), (yS, "black")):
        line((43, y), (54, y), color=c)
    d.add(elm.Line(ls=":", color="gray", lw=1.0).at((43, ySp)).to((54, ySp)))
    text((48.5, 6.2), "control cable\n6 × 18 AWG\n(pin 6 spare)\nlength per install", FSS)
    rect(54, -1.5, 57, 15.5, None)
    text((55.5, 16.6), "J3 DT04-6P\ncable side (pins)", FSS)
    for y, n in pins:
        pin((57, y), n.split()[0], "r")

    # ------------------------------------------------------------ control box
    def gnd(p):
        d.add(elm.Ground(color="blue").at(p))

    def v33(p):
        d.add(elm.Vdd(color="darkorange").at(p).label("3V3", fontsize=FSS, color="darkorange"))

    def net12(p, side="l"):
        line((p[0] - 0.8, p[1]), p, color="red") if side == "l" else None
        text((p[0] - 0.9, p[1]), "+12V", FSS - 0.5, halign="right", color="red")

    line((57, y0), (58.5, y0), color="blue"); gnd((58.5, y0))
    text((66, -7.6), "ground symbols in the control box = J3-2 (tank GND)", FSS, color="blue")
    # +12 V from J3-1 to the buck
    line((57, yP), (58.5, yP), (58.5, 18), (60, 18), color="red")
    # U2 buck
    rect(60, 16.5, 66, 21, "U2  Adafruit 4739", tsize=FSS + 0.5)
    text((63, 19.2), "MPM3610 buck\n12 V → 5 V, 1.2 A", FSS)
    pin((60, 18), "VIN", "l"); pin((66, 20), "5V", "r"); pin((63, 16.5), "GND", "b")
    line((63, 16.5), (63, 16.0)); gnd((63, 16.0))
    xL, xRr = 74, 82
    line((66, 20), (xL, 20)); text((70, 20.45), "+5V", FSS)
    # U5 solenoid driver, U3 relay driver
    for yo, ref, what in ((yS, "U5", "solenoid"), (yR, "U3", "relay")):
        rect(60, yo - 1.0, 66, yo + 1.6, None)
        text((63, yo + 0.75), f"{ref}  Adafruit 5648\n({what}, AO3406)", FSS - 1)
        pin((60, yo), "OUT−", "l", FSS - 1.5); pin((60, yo + 1.1), "V+", "l", FSS - 1.5)
        pin((66, yo + 0.5), "SIG", "r", FSS - 1.5); pin((63, yo - 1.0), "", "b")
        line((57, yo), (60, yo))
        line((59.2, yo + 1.1), (60, yo + 1.1), color="red"); text((59.1, yo + 1.1), "+12V", FSS - 1.5, halign="right", color="red")
        line((65.2, yo - 1.0), (65.2, yo - 1.4)); gnd((65.2, yo - 1.4))
        # SIG -> pull-down -> XIAO
        line((66, yo + 0.5), (xL, yo + 0.5))
        dot((68, yo + 0.5))
        d.add(elm.Resistor().endpoints((68, yo + 0.5), (68, yo - 1.2)).label("10 kΩ", fontsize=FSS - 1.5, loc="bottom", ofst=0.05))
        gnd((68, yo - 1.2))
    text((63, 13.9), "U5 GND to J3-2: 18 AWG jumper (1.67 A return)", FSS - 1.5)
    # XIAO
    rect(xL, -6.5, xRr, 22, "U1  Seeed XIAO ESP32-C3", tsize=FS)
    text(((xL + xRr) / 2, 1.0), "ESPHome\nseeed_xiao_esp32c3", FSS)
    pins_l = {"5V": 20, "D10 / GPIO10  SOL": yS + 0.5, "D7 / GPIO20  RLY": yR + 0.5, "D1 / GPIO3  ADC": yT,
              "D3 / GPIO5  TRIG": -3.5, "GND": -5.5}
    pins_r = {"3V3": 20, "D4 / GPIO6  SDA": 17, "D5 / GPIO7  SCL": 15.5, "D2 / GPIO4  HEAT": 11,
              "D9 / GPIO9  UP*": 9, "D8 / GPIO8  DOWN*": 7}
    for n, y in pins_l.items():
        pin((xL, y), n, "l", FSS - 1.5)
    for n, y in pins_r.items():
        pin((xRr, y), n, "r", FSS - 1.5)
    line((xL, -5.5), (73, -5.5), (73, -6.1)); gnd((73, -6.1))
    line((xRr, 20), (83.5, 20)); v33((83.5, 20))
    # SENSE: NTC divider + RC filter
    line((57, yT), (xL, yT))
    dot((70, yT)); dot((72, yT))
    d.add(elm.Resistor().endpoints((70, yT), (70, yT + 2.2)).label("R1 10 kΩ 1%", fontsize=FSS - 1, loc="top", ofst=0.1))
    v33((70, yT + 2.2))
    d.add(elm.Capacitor().endpoints((72, yT), (72, yT - 2.0)).label("C1\n0.1 µF", fontsize=FSS - 1, loc="bottom", ofst=0.1))
    gnd((72, yT - 2.0))
    # trigger input J4 -> R3 -> node(C3) -> GPIO5 (internal pull-up)
    yTr, yTg = -3.5, -5.8
    rect(54, -6.8, 57, -2.5, None)
    text((55.5, -2.0), "J4  Adafruit 2138", FSS - 0.5)
    pin((57, yTr), "1", "r"); pin((57, yTg), "2", "r")
    d.add(elm.Resistor().endpoints((57, yTr), (63, yTr)).label("R3 1 kΩ", fontsize=FSS - 1, loc="top", ofst=0.1))
    dot((66, yTr))
    line((63, yTr), (xL, yTr))
    d.add(elm.Capacitor().endpoints((66, yTr), (66, yTr - 1.8)).label("C3 0.1 µF", fontsize=FSS - 1, loc="bottom", ofst=0.1))
    gnd((66, yTr - 1.8))
    line((57, yTg), (59, yTg), (59, -6.4)); gnd((59, -6.4))
    # external trigger
    line((54, yTr), (50.5, yTr), color="gray"); line((54, yTg), (50.5, yTg), color="gray")
    d.add(elm.Button(color="gray").endpoints((50.5, yTr), (50.5, yTg)).label("trigger (external, 2-wire)\nsink: foot switch (TBD)\nshower: Presair TVM111A\nunder the tub floor", fontsize=FSS - 1, loc="bottom", ofst=0.2, color="gray"))
    # OLED
    rect(87, 14, 93, 22, "U4  Adafruit 326", tsize=FSS + 0.5)
    text((90, 18.8), "SSD1306 OLED\n128×64 I²C", FSS)
    pin((87, 20), "VIN", "l"); pin((87, 17), "SDA", "l"); pin((87, 15.5), "SCL", "l"); pin((90, 14), "GND", "b")
    line((86, 20), (87, 20)); v33((86, 20))
    line((xRr, 17), (87, 17)); line((xRr, 15.5), (87, 15.5))
    line((90, 14), (90, 13.4)); gnd((90, 13.4))
    for y, lab in ((11, "SW2 HEAT on/off"), (9, "SW3 UP"), (7, "SW4 DOWN")):
        d.add(elm.Button().endpoints((xRr, y), (88.5, y)).label(lab, fontsize=FSS - 0.5, loc="top", ofst=0.05))
        gnd((88.5, y))
    text((87.5, 4.6), "Adafruit 1010 12 mm tact\n(internal pull-ups)", FSS - 0.5)

    # ------------------------------------------------------------ notes
    notes = ("NOTES\n"
             "1. S1 and K1 are in series in the element hot leg only. S1 opens even if K1 welds or the control box\n"
             "    commands heat on; it is manual reset (press after a ≥25 °F drop).\n"
             "2. Triggers are signal-level inputs to the control box (J4 → R3/C3 → GPIO5, internal pull-up, switch to GND).\n"
             "    The box opens the solenoid through U5 (low side, J1/J3 pin 5). Water releases with the heat off.\n"
             "3. FIRMWARE RULES (ESPHome):  a) heat off if SENSE reads open (≈3.3 V), shorted (0 V) or out of range;\n"
             "    b) idle heat-off: once the tank reaches setpoint, heat turns off after 10 min with no trigger press;\n"
             "        every trigger press restarts the timer; the HEAT button turns heat back on;\n"
             "    c) valve open-time cap: close the solenoid after ~15 s of continuous open (watchdog reset drops\n"
             "        the outputs; the 10 kΩ pull-downs hold U3/U5 off, so the valve closes).\n"
             "4. Pins: SENSE D1/GPIO3, SOL D10/GPIO10, RLY D7/GPIO20, TRIG D3/GPIO5 avoid the strapping pins and\n"
             "    GPIO21 (TX, toggles at boot). * UP/DOWN sit on strapping pins GPIO9/GPIO8: harmless unless held at power-up.\n"
             "5. * Cord plug type is not in bom.md; 5-20P shown for the 20 A circuit. Use 14 AWG minimum.\n"
             "6. Tank enclosure (Hammond 1554J2GY): cords through two bottom-wall M20 glands, the J1 pigtail through an M16\n"
             "    gland on the front wall; cutoff leads, solenoid leads and the NTC cable through top-wall glands.")
    text((-0.5, -10.0), notes, FSS, halign="left", valign="center")


def main():
    for fmt in ("svg", "png"):
        schemdraw.use("svg" if fmt == "svg" else "matplotlib")
        with schemdraw.Drawing(show=False, unit=2.5) as d:
            d.config(fontsize=FS, lw=1.1)
            draw(d)
        d.save(os.path.join(HERE, f"wiring.{fmt}"), dpi=110) if fmt == "png" else d.save(os.path.join(HERE, "wiring.svg"))


if __name__ == "__main__":
    main()
