"""Jimmy Shower V2 - wiring schematic (tank unit + control box #1).

    python schematics/wiring.py            -> schematics/wiring.svg  (+ wiring.png preview)

Text source for wiring.svg (schemdraw). Part numbers from cad/jimmy-shower-v2/bom.md.
Connector pinouts follow the wiki (Jimmy-Shower-V2, "Connectors (Deutsch DT)").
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
    rect(-1, -3, 47.5, 33.5, None, ls="--", color="gray")
    text((-0.6, 33.0), "TANK UNIT  (Hammond 1554H2GY enclosure on the tank, plus tank-mounted parts)", 10, halign="left", color="gray")
    rect(52, -3, 92, 24, None, ls="--", color="gray")
    text((52.4, 23.5), "CONTROL BOX #1  (Carlon B114R single-gang box, protoboard)", 10, halign="left", color="gray")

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
    y12, y0 = 13, 0
    line((10, 15), (10, y12), (46, y12), color="red")
    text((44.5, y12 + 0.45), "+12 V  (W4, 221-415)", FSS, color="red")
    line((4, 15), (4, y0), (46, y0), color="blue")
    text((44.5, y0 - 0.5), "GND  (W5, 221-415)", FS, color="blue")

    # ---- trigger / solenoid branch
    xT = 14
    dot((xT, y12))
    line((xT, y12), (xT, 11.5))
    rect(13.2, 8.3, 14.8, 11.5, None)
    text((14.0, 11.9), "J2", FS)
    pin((xT, 11.5), "1", "t"); pin((xT, 8.3), "2", "b")
    text((12.9, 9.9), "DT06-2S\ntrigger\n(tank side,\nsockets)", FSS - 1.5, halign="right")
    # external trigger beyond J2 (dashed)
    line((14.8, 11.0), (18.5, 11.0))
    line((14.8, 8.8), (18.5, 8.8))
    d.add(elm.Button(color="gray").endpoints((18.5, 11.0), (18.5, 8.8)).label("sink: foot switch\n(DT04-2P, external)", fontsize=FSS, loc="bottom", ofst=0.2, color="gray"))
    # shower: TVM111A in parallel, inside the enclosure
    line((xT, 11.2), (11, 11.2))
    line((xT, 8.6), (11, 8.6))
    d.add(elm.Switch(color="purple").endpoints((11, 11.2), (11, 8.6)).label("SW1 Presair TVM111A\n(shower unit only)\nair line from the\nexisting air button", fontsize=FSS - 0.5, loc="top", ofst=0.2, color="purple"))
    line((xT, 8.3), (xT, 7.5))
    d.add(elm.Inductor2(loops=3).endpoints((xT, 7.5), (xT, 2.5)).label("SOL1  U.S. Solid USS2-00069\n12 VDC NC, 20 W, 1.67 A\n(on top outlet)", fontsize=FSS, loc="top", ofst=0.3))
    line((xT, 2.5), (xT, y0))
    dot((xT, 7.5 + 0.0)); dot((xT, 2.5))
    line((xT, 7.5), (17, 7.5)); line((xT, 2.5), (17, 2.5))
    d.add(elm.Diode().endpoints((17, 2.5), (17, 7.5)).label("D2 1N4007\nflyback", fontsize=FSS, loc="bottom", ofst=0.2))
    dot((xT, y0))

    # ---- relay coil branch
    xK = 25
    dot((xK, y12))
    d.add(elm.Inductor2(loops=3).endpoints((xK, y12), (xK, 7)).label("K1 coil\n12 VDC, 144 Ω\n83 mA, 1 W", fontsize=FSS, loc="bottom", ofst=0.2))
    dot((xK, 7))
    line((xK, y12 - 0.0), (27.5, y12)); dot((27.5, y12))
    line((xK, 7), (27.5, 7))
    d.add(elm.Diode().endpoints((27.5, 7), (27.5, y12)).label("D1 1N4007\nflyback", fontsize=FSS, loc="bottom", ofst=0.2))
    line((xK, 7), (xK, 6), (40, 6))
    text((32, 6.45), "RELAY DRIVE (coil low side)", FSS)

    # ---- NTC
    xR = 34
    d.add(elm.Thermistor().endpoints((xR, 4), (xR, y0)).label("RT1  NTC 10 kΩ @25 °C, B 3435\nThermoMart NTC10K-C\nin thermowell PETF1202\n(sensor port, 8.5\" up)", fontsize=FSS, loc="bottom", ofst=0.3))
    dot((xR, y0))
    line((xR, 4), (40, 4))
    text((37, 4.45), "TEMP SENSE", FSS)

    # ---- J1 control connector (tank side)
    rect(40, -1.5, 43, 14.5, None)
    text((41.5, 15.0), "J1 DT06-4S", FS)
    text((41.5, -2.1), "control, tank side\n(sockets: carry +12 V)", FSS)
    for y, n in ((y12, "1 +12V"), (y0, "2 GND"), (6, "3 RLY"), (4, "4 SENSE")):
        pin((40, y), n, "l")
    # cable to the control box
    for y, c in ((y12, "red"), (y0, "blue"), (6, "black"), (4, "black")):
        line((43, y), (54, y), color=c)
    text((48.5, 7.8), "control cable\n4 × 18 AWG\n(length per install)", FSS)
    rect(54, -1.5, 57, 14.5, None)
    text((55.5, 15.0), "J3 DT04-4P", FS)
    text((55.5, -2.1), "cable side (pins)", FSS)
    for y, n in ((y12, "1"), (y0, "2"), (6, "3"), (4, "4")):
        pin((57, y), n, "r")

    # ------------------------------------------------------------ control box
    def gnd(p):
        d.add(elm.Ground(color="blue").at(p))

    def v33(p):
        d.add(elm.Vdd(color="darkorange").at(p).label("3V3", fontsize=FSS, color="darkorange"))

    line((57, y0), (58.5, y0), color="blue"); gnd((58.5, y0))
    text((61.5, -1.6), "ground symbols in the control box = J3-2 (tank GND)", FSS, color="blue")
    # +12 V from J3-1 to buck VIN and driver V+
    line((57, y12), (58.5, y12), color="red"); dot((58.5, y12))
    line((58.5, y12), (58.5, 16), (60, 16), color="red")
    line((58.5, y12), (58.5, 10), (60, 10), color="red")
    # U2 buck
    rect(60, 14.5, 66, 19, "U2  Adafruit 4739", tsize=FSS + 0.5)
    text((63, 17.3), "MPM3610 buck\n12 V → 5 V, 1.2 A", FSS)
    pin((60, 16), "VIN", "l"); pin((66, 18), "5V", "r"); pin((63, 14.5), "GND", "b")
    line((63, 14.5), (63, 14.0)); gnd((63, 14.0))
    line((66, 18), (xL := 72, 18))
    text((69, 18.45), "+5V", FSS)
    # U3 MOSFET driver
    rect(60, 7, 66, 11.5, "U3  Adafruit 5648", tsize=FSS + 0.5)
    text((63, 9.4), "AO3406 low-side\ndriver + flyback", FSS - 0.5)
    pin((60, 10), "V+", "l"); pin((60, 8), "OUT−", "l"); pin((66, 9), "SIG", "r"); pin((63, 7), "GND", "b")
    line((57, 6), (59.2, 6), (59.2, 8), (60, 8))
    line((63, 7), (63, 6.6)); gnd((63, 6.6))
    # XIAO
    xRr = 80
    rect(xL, 1, xRr, 20, "U1  Seeed XIAO ESP32-C3", tsize=FS)
    text(((xL + xRr) / 2, 11), "ESPHome\nseeed_xiao_esp32c3", FSS)
    pins_l = {"5V": 18, "D7 / GPIO20": 9, "D1 / GPIO3 (ADC1_CH3)": 4, "GND": 2}
    pins_r = {"3V3": 18, "D4 / GPIO6  SDA": 15, "D5 / GPIO7  SCL": 13.5, "D2 / GPIO4": 9, "D3 / GPIO5": 7, "D10 / GPIO10": 5}
    for n, y in pins_l.items():
        pin((xL, y), n, "l", FSS - 1)
    for n, y in pins_r.items():
        pin((xRr, y), n, "r", FSS - 1)
    line((66, 9), (xL, 9))
    line((xL, 2), (71, 2), (71, 1.4)); gnd((71, 1.4))
    line((xRr, 18), (81.5, 18)); v33((81.5, 18))
    # SENSE: NTC divider + RC filter
    line((57, 4), (xL, 4))
    dot((67, 4)); dot((69.5, 4))
    d.add(elm.Resistor().endpoints((67, 4), (67, 6.5)).label("R1 10 kΩ 1%", fontsize=FSS, loc="top", ofst=0.15))
    v33((67, 6.5))
    d.add(elm.Capacitor().endpoints((69.5, 4), (69.5, 1.6)).label("C1 0.1 µF", fontsize=FSS, loc="bottom", ofst=0.1))
    gnd((69.5, 1.6))
    # OLED
    rect(85, 12, 91, 20, "U4  Adafruit 326", tsize=FSS + 0.5)
    text((88, 16.8), "SSD1306 OLED\n128×64 I²C", FSS)
    pin((85, 18), "VIN", "l"); pin((85, 15), "SDA", "l"); pin((85, 13.5), "SCL", "l"); pin((88, 12), "GND", "b")
    line((84, 18), (85, 18)); v33((84, 18))
    line((xRr, 15), (85, 15)); line((xRr, 13.5), (85, 13.5))
    line((88, 12), (88, 11.4)); gnd((88, 11.4))
    # buttons: GPIO (internal pull-up) -> switch -> GND
    for y, lab in ((9, "SW2 HEAT on/off"), (7, "SW3 UP"), (5, "SW4 DOWN")):
        d.add(elm.Button().endpoints((xRr, y), (85.5, y)).label(lab, fontsize=FSS - 0.5, loc="top", ofst=0.05))
        gnd((85.5, y))
    text((84, 2.8), "Adafruit 1010 12 mm tact\n(internal pull-ups)", FSS - 0.5)

    # ------------------------------------------------------------ notes
    notes = ("NOTES\n"
             "1. S1 and K1 are in series in the element hot leg only. S1 opens even if K1 welds or the control box\n"
             "    commands heat on; it is manual reset (press after a ≥25 °F drop).\n"
             "2. The trigger (J2 / SW1) switches the solenoid's +12 V directly; there is no trigger line to the\n"
             "    control box, so water releases with the heat off. Heat on/off only gates K1.\n"
             "3. Firmware: heat off if SENSE reads open (≈3.3 V), shorted (0 V) or out of range. 125 °F ≈ 0.92 V,\n"
             "    70 °F ≈ 1.7 V (ADC 12 dB atten.). Avoid D0/GPIO2 (strapping) and GPIO21 (toggles at boot).\n"
             "4. Button-to-pin assignment (HEAT D2, UP D3, DOWN D10) is chosen here; bom.md lists the pins only.\n"
             "5. * Cord plug type is not in bom.md; 5-20P shown for the 20 A circuit. Use 14 AWG minimum.\n"
             "6. Cutoff leads, solenoid leads and the NTC cable enter the enclosure through top-wall glands;\n"
             "    the cords and DT pigtails through the bottom wall (see model/tank_unit.py).")
    text((-0.5, -9.0), notes, FSS, halign="left", valign="center")


def main():
    for fmt in ("svg", "png"):
        schemdraw.use("svg" if fmt == "svg" else "matplotlib")
        with schemdraw.Drawing(show=False, unit=2.5) as d:
            d.config(fontsize=FS, lw=1.1)
            draw(d)
        d.save(os.path.join(HERE, f"wiring.{fmt}"), dpi=110) if fmt == "png" else d.save(os.path.join(HERE, "wiring.svg"))


if __name__ == "__main__":
    main()
