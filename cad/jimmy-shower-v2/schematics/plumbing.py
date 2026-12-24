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
    text((10.8, 14.4), "TANK  3\" 316 tri-clamp spool\ndrawn: 18\" shower (≈1.9 L), VERTICAL", FS)
    text((11.0, 12.2), "hot layer (stratified)", FS - 1, color="firebrick")
    text((11.0, 9.3), "RT1 NTC in thermowell\nside port 8.5\" up", FS - 1)
    text((11.0, 7.2), "E1 1650 W element,\n~9\", up from the bottom cap\n(1.5\" TC ferrule)", FS - 1, color="darkgoldenrod")
    text((11.0, 5.0), "cold inlet: 1/2\" NPT side port\n1.75\" up, no dip tube", FS - 1, color="steelblue")
    text((11.0, 3.6), "bottom cap (no ports besides element)", FS - 2, color="gray")
    d.add(elm.Line(color="darkgoldenrod", lw=3).at((16.3, 3.0)).to((16.3, 7.9)))
    # outlet stack
    text((10.6, 16.4), "S1 cutoff 160 °F manual reset, centre of the PLAIN top cap\n(only part on the cap; in series with element)", FS - 1, color="orangered")
    d.add(elm.Line(color="orangered", lw=3).at((13.2, 15.0)).to((14.8, 15.0)))
    text((14.6, 13.7), "hot outlet\nside port", FS - 2, color="firebrick")
    d.add(elm.Dot(color="firebrick").at((17.5, 13.8)))
    arrow((17.5, 13.8), (21.0, 13.8), "1/2\" NPT side coupling\n1.25\" below top ferrule\n+ 1/2\" close nipple", loc="bottom")
    box((24.5, 13.8), 7, 2.4, "SOL1  U.S. Solid USS2-00069\n12 VDC NC, 0 bar min, Cv 4.8\nflow horizontal, coil UP")
    arrow((24.5, 15.0), (24.5, 17.4), "very short run", loc="bottom")
    box((21.0, 20.0), 5.0, 2.0, "Sink: fixed spigot")
    box((28.0, 20.0), 5.0, 2.0, "Shower: fixed rain head")
    d.add(elm.Line(lw=1.6).at((24.5, 17.4)).to((24.5, 18.2)))
    d.add(elm.Line(lw=1.6).at((21.0, 18.2)).to((28.0, 18.2)))
    arrow((21.0, 18.2), (21.0, 19.0)); arrow((28.0, 18.2), (28.0, 19.0))
    text((24.9, 18.6), "one or the other per unit", FS - 2, color="gray")
    # sink variant (rev C): same circuit, horizontal layout
    text((18.8, 6.8),
         "SINK VARIANT — 12\" spool (≈1.27 L) lying HORIZONTAL along the wall\n"
         "Same parts and the same circuit; only the layout differs:\n"
         "• tank MIXED, not stratified (2.87\" of height to layer in)\n"
         "• E1 in the element-end cap, 0.55\" BELOW the axis (offset ferrule)\n"
         "• cold inlet: horizontal port 0.75\" below the axis, 1.69\" from the\n"
         "   element-end ferrule face, pointing at the room\n"
         "• RT1 at element height, 5.50\" from the element end\n"
         "• hot outlet: horizontal port 0.75\" ABOVE the axis, 1.25\" from the\n"
         "   far end → 2 × 1/2\" street elbow (down, then back along the tube)\n"
         "   → close nipple → SOL1 (flow horizontal, coil UP)\n"
         "• S1 on the far end cap, 0.75\" above centre\n"
         "• air: the outlet bore top is 0.37\" below the crown, so up to\n"
         "   ≈100 mL of air can sit along the top; extra leaves with bursts", FS - 1, color="dimgray")
    # expansion path (dashed, reverse)
    arrow((10.5, 4.6), (2.75, 4.6), "thermal expansion back-feeds to the accumulator\n≈1.2 % (60→125 °F) ≈ 24 mL per 2 L", color="royalblue", ls="--", loc="bottom")
    # notes
    text((-2.8, -3.0),
         "NOTES\n"
         "• No check valve on the supply: the open supply line is the tank's expansion path.\n"
         "• No relief (T-and-P) valve: overheating is prevented by the 160 °F manual-reset cutoff S1,\n"
         "   which opens the element feed independently of the relay.\n"
         "• Supply enters from below, so heat cannot rise into the supply line (no heat trap needed).\n"
         "• Hot outlet is a side port just below the top ferrule, so it still draws the hottest water. The air above it\n"
         "   (~25 mL once pressurised) stays as a small cushion; any extra leaves with the first bursts. No hoses after the solenoid.\n"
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
