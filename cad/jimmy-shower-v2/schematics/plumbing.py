"""Jimmy Shower V2 - plumbing schematic.

    python schematics/plumbing.py        -> schematics/plumbing.svg (+ plumbing.png preview)

Text source for plumbing.svg (schemdraw). Spec: wiki Jimmy-Shower-V2 ("Tank and plumbing").
"""
import os
import schemdraw
import schemdraw.elements as elm
import schemdraw.flow as flow

HERE = os.path.dirname(os.path.abspath(__file__))
FS = 9


def draw(d):
    def box(c, w, h, txt, **kw):
        b = flow.Box(w=w, h=h, **kw).anchor("center").at(c).label(txt, fontsize=FS)
        d.add(b)
        return b

    def arrow(a, b, txt=None, color="black", ls="-", loc="top"):
        e = elm.Arrow(color=color, ls=ls, lw=1.6).at(a).to(b)
        if txt:
            e.label(txt, fontsize=FS - 1, loc=loc, color=color)
        d.add(e)

    def text(p, s, size=FS - 1, color="black", ha="left"):
        d.add(elm.Label().at(p).label(s, fontsize=size, color=color, halign=ha))

    # house supply
    box((0, 8), 5.5, 2.4, "House fresh-water pump\n(cut-off ~45 psi, assumed)")
    box((0, 3), 5.5, 2.4, "SEAFLO accumulator\n125 psi max\n(house expansion tank)")
    d.add(elm.Line(lw=1.6).at((0, 6.8)).to((0, 4.2)))
    d.add(elm.Line(lw=1.6).at((2.75, 5.5)).to((0, 5.5)))
    d.add(elm.Dot().at((0, 5.5)))
    # supply line to the tank
    arrow((2.75, 5.5), (10.5, 5.5), "cold supply, 1/2\"\nNO check valve, NO heat trap", loc="top")
    # tank
    tank = box((14, 9), 7, 12, "")
    text((10.8, 14.4), "TANK  3\" 316 tri-clamp spool\n18\" shower (≈1.9 L) / 12\" sink (≈1.27 L)", FS)
    text((11.0, 12.2), "hot layer (stratified)", FS - 1, color="firebrick")
    text((11.0, 9.3), "RT1 NTC in thermowell\nside port 8.5\" up", FS - 1)
    text((11.0, 7.2), "E1 1650 W element,\n~9\", up from the bottom cap\n(1.5\" TC ferrule)", FS - 1, color="darkgoldenrod")
    text((11.0, 5.0), "cold inlet: 1/2\" NPT side port\n1.75\" up, no dip tube", FS - 1, color="steelblue")
    text((11.0, 3.6), "bottom cap (no ports besides element)", FS - 2, color="gray")
    d.add(elm.Line(color="darkgoldenrod", lw=3).at((16.3, 3.0)).to((16.3, 7.9)))
    # outlet stack
    text((17.9, 14.6), "S1 cutoff 160 °F manual reset\non top cap face (in series with element)", FS - 1, color="orangered")
    arrow((14, 15), (14, 17.2), "1/2\" coupling (top centre)\n+ 1/2\" 316 hex nipple", loc="bottom")
    box((14, 18.4), 6, 2.4, "SOL1  U.S. Solid USS2-00069\n12 VDC NC, 0 bar min, Cv 4.8\n(threaded straight on)")
    arrow((14, 19.6), (14, 21.6), "very short run", loc="bottom")
    box((10.5, 24.0), 5.0, 2.0, "Sink: fixed spigot")
    box((17.5, 24.0), 5.0, 2.0, "Shower: fixed rain head")
    d.add(elm.Line(lw=1.6).at((14, 21.6)).to((14, 22.2)))
    d.add(elm.Line(lw=1.6).at((10.5, 22.2)).to((17.5, 22.2)))
    arrow((10.5, 22.2), (10.5, 23.0)); arrow((17.5, 22.2), (17.5, 23.0))
    text((14.4, 22.6), "one or the other per unit", FS - 2, color="gray")
    # expansion path (dashed, reverse)
    arrow((10.5, 4.6), (2.75, 4.6), "thermal expansion back-feeds to the accumulator\n≈1.2 % (60→125 °F) ≈ 24 mL per 2 L", color="royalblue", ls="--", loc="bottom")
    # notes
    text((-2.8, -3.0),
         "NOTES\n"
         "• No check valve on the supply: the open supply line is the tank's expansion path.\n"
         "• No relief (T-and-P) valve: overheating is prevented by the 160 °F manual-reset cutoff S1,\n"
         "   which opens the element feed independently of the relay.\n"
         "• Supply enters from below, so heat cannot rise into the supply line (no heat trap needed).\n"
         "• Top outlet purges trapped air on the first bursts. No hoses after the solenoid.\n"
         "• Solenoid opens on the trigger (foot switch / air switch) whether or not heat is on.", FS)


def main():
    for fmt in ("svg", "png"):
        schemdraw.use("svg" if fmt == "svg" else "matplotlib")
        with schemdraw.Drawing(show=False) as d:
            d.config(fontsize=FS)
            draw(d)
        if fmt == "png":
            d.save(os.path.join(HERE, "plumbing.png"), dpi=110)
        else:
            d.save(os.path.join(HERE, "plumbing.svg"))


if __name__ == "__main__":
    main()
