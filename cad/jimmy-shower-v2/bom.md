# Jimmy Shower V2: tank unit and control box BOM

Researched 2026-12-24; **rev B** the same day (triggers wire to the control box; the tank has one DT 6-pin connector and no air switch); **rev C** the same day (height re-layout: hot outlet moved to a spool side port, plain top cap carrying only the cutoff, close nipple replaces the hex nipple); **rev C sink** the same day (the 12" sink unit lies HORIZONTAL: offset element ferrule, three offset horizontal couplings cut from forged full couplings, two street elbows to the solenoid). The spec is wiki page **Jimmy-Shower-V2**. Prices and stock were read from the vendor pages on that date. Shipping and the welding labour are not included.

## 1. Port layout check (bottom cap)

Real dimensions used:
- 3" TC end cap (Glacier 16AMP-R300): flange 3.583", tube 3.000", **0.250" thick**.
- Spool bore: 3.000" − 2×0.065" wall = **2.870"**.
- 1.5" TC ferrule (Glacier 14AMP-R150): 1.500" OD, 1.988" flange, 1.126" (28.6 mm) long.
- The element goes in through the ferrule bore, about 1.37" (BrewHardware states the element is fitted through a 1.5" TC port).

**Concentric 1.5" port:** the ring of cap face left between the ferrule OD and the spool bore is (2.870 − 1.500)/2 = **0.685"** wide.
- A 1/2" NPT male thread alone is **0.840"** across (ASME B1.20.1), so no 1/2" port fits.
- A 1/4" NPT thread (0.540") fits in that width, but it can't be tapped into a 0.25" cap: its effective thread length is 0.40".
- Directly below that ring sit the 1.5" clamp (Glacier 13MHM-G150 envelope: 3.5" × 3.75") and the L6-30R cord end.

**Offset port (Glacier B3155MP-G300-150-OFFSET, 304, offset not published):**
- The element limits the offset to 0.685" at most, because the 1.5" tube has to stay inside the 2.87" bore.
- At that offset, the strip between the far edge of the 1.988" ferrule flange and the bore is 1.13" wide, before the clamp ring overhang is taken off. The clamp envelope is about 0.75" per side wider than the flange, so a port over 0.84" still doesn't fit.

**Verdict: the cold inlet won't fit on the bottom cap. It goes in a side port just above the bottom cap.**
- That side port, and the sensor port, are 316 1/2" NPT half-couplings TIG-welded to the spool. No off-the-shelf 3" spool has side ports.

Resulting layout (heights measured from the inside face of the bottom cap):
- **Element:** concentric, tip at about 9.0 − 1.126 − 0.25 ≈ **7.6"**.
- **Cold inlet:** side coupling centred about **1.75"** up, clear of the spool ferrule and the 0.65"-wide 3" clamp. The flow enters horizontally and hits the element sheath 0.7" away. At 2 GPM it moves at about 2 ft/s through the 0.62" bore. No separate baffle part is listed.
- **Temp sensor:** side coupling at about **8.5"**, just above the element tip.
  - On the 18" spool that is 47% of the height, not the lower third. The lower third (below 6") is beside the element.
  - On the 12" spool it is at 71% of the height.
- **Over-temp cutoff (Senasys 432, surface-mount bracket):** at the **centre** of the top cap's flat outer face (rev C). The top cap is a plain 3" cap with nothing else on it.
  - Bracket (Senasys 432 catalogue, "432 Series Bracket Options"): mounting holes **0.937" (23.80 mm)** apart, hole radius 0.075" (Ø0.150", clears #6), end radius 0.156", bracket width **0.687" (17.45 mm)**, disc body Ø0.625". Overall envelope ≈ 1.25" × 0.687".
  - Centred, the bracket ends reach r 0.625", well inside the 3" clamp lip at r ≈ 1.45" (0.79" clear in the model). The rev A/B bracket-trim fit fix is no longer needed.
  - Fasteners: two blind-tapped #6-32 holes in the 0.25" cap, ±0.469" either side of centre, hole line parallel to the wall.
  - Terminals: the **90° bent 1/4" QC** variant (−A15) keeps it low (≈0.61" above the cap in the model).
- **Hot outlet (rev C):** a 1/2" half-coupling welded to the **side of the spool, centred 1.25" below the top ferrule face**, pointing at the room/fixture side (90°, +Y) → 1/2" × 1-1/8" 316 **close nipple** → solenoid inlet. The valve body lies horizontal beside the tank.
  - Height set by the clamp and the sealing face: coupling edge 0.70" below the face (0.40" clear of the 3" clamp lip), fillet toe 0.58" below it.
  - Close nipple: 2 × 0.53" thread makeup (assumed) = 1.06" ≤ 1.125", so both threads make up fully. It's 0.85" shorter than the 1.97" hex nipple.
  - **Solenoid coil orientation:** U.S. Solid's product page for this valve says: "install it horizontally with the coil facing vertically upward. Avoid vertical or backward coil orientation." The coil therefore stands upright. Its top is ≈3.53" above the outlet centre (assumed: port at mid-height of a 1.60" body), so **≈1.97" above the top cap's outer face**. That makes it the tallest part of the unit, above the cutoff at ≈0.61".
  - Air trapped above the port: about 1.0" × 6.47 in² ≈ 106 mL at fill, compressed to about 26 mL at 45 psi.

Welding work, per unit (quote from a local TIG shop, not priced):
- (a) Bore the bottom cap and weld in the 1.5" ferrule.
- (b) Weld three 1/2" couplings onto the spool: cold inlet, sensor and hot outlet.
- (c) Top cap: **no welding**. Machining only: two #6-32 blind-tapped holes for the cutoff.

### Sink unit (12", HORIZONTAL, rev C)

The sink tube lies along the wall (wiki spec: "Sink: 3" × 12" spool, mounted HORIZONTALLY"). Same parts as the shower except the spool, the three couplings (row 4b) and two street elbows (row 5b). Weld sheets JS2-W4/W5/W6.
- **Element:** the 1.5" ferrule is bored **0.550" below the cap centre** (geometric max 0.685"). The outside fillet (3/32" max) sets the limit: its toe at r 1.394" stays 0.056" inside the 3" clamp lip (r 1.45", assumed). The inside flush bead edge is at r 1.335", 0.100" inside the 3" gasket ID. The element is clocked with its loop plane vertical, so the lower leg is 0.31" above the tube bottom.
- **Couplings:** all three have **horizontal axes pointing at the room, offset from the tube centreline** (not radial):
  - cold inlet 0.75" below the axis, 1.69" from the element-end ferrule face;
  - sensor 0.55" below (element height), 5.50";
  - hot outlet 0.75" above, 10.75" (1.25" from the far face).
- **Why offset:** a 6 o'clock inlet or a 12 o'clock outlet points the coupling and its fitting up or down. That adds about 1.8–2" of height each.
- **Coupling blanks:** the deep side of an offset saddle is 1.64" (inlet, outlet) or 1.84" (sensor). That is longer than a 0.875" half coupling, so each is cut from a 1.88" forged full coupling (row 4b).
- **Hot outlet → solenoid:** coupling → street elbow turned down → street elbow turned back along the tube → close nipple → solenoid. Flow is horizontal and the coil is UP (U.S. Solid). The solenoid's 4.33" body and coil sits 0.11" below the clamp rings and its coil top is 2.07" above the axis.
- **Air:** the outlet bore top is 0.37" below the tube crown, so up to ≈98 mL can sit along the top: ≈24 mL when first filled and compressed, more as heating releases dissolved air. Anything beyond that leaves with bursts. The far-cap cutoff is centred 0.75" above the axis so its disc stays below that air.
- **Thermowell:** with the coupling face 2.85" out, the fixed 2" thermowell stops 0.16" in front of the element legs (0.28" to the modelled legs).
- **Enclosure:** the same Hammond box and gland drilling, hung lid-down in front of the element stack from an HDPE hanger (top plate, two arms, wall plate; custom, unpriced). It replaces the saddle blocks and worm clamps.
- Welding per sink unit: (a) offset bore in the element-end cap + ferrule; (b) three offset couplings; (c) far-end cap machining only (two #6-32 holes, 0.75" above centre).

## 2. Bill of materials (per unit)

### Tank shell and plumbing

| # | Part | Part no. | Vendor | Price | Stock (2026-12-24) | Key dims / ratings | Source |
|---|---|---|---|---|---|---|---|
| 1a | Spool 3"×18", 316 (shower) | SP-R300-018 | Glacier Tanks | $113.29 | 7 | 2.87" ID, 0.065" wall, 3A | https://www.glaciertanks.com/fittings/stainless-steel-316-fittings/tri-clamp-fittings/spools.html |
| 1b | Spool 3"×12", 316 (sink) | SP-R300-012 | Glacier Tanks | $85.47 | 3 | same | same |
| 2 | End cap 3" TC, 316 ×2 (bottom / element end: element ferrule, offset 0.55" on the sink; top / far end: plain, cutoff only) | 16AMP-R300 | Glacier Tanks | 2 × $23.58 | **3** (one shower plus one sink unit needs 4) | 3.583" flange, 0.25" thick | https://www.glaciertanks.com/tri-clamp-ss316-fittings-end-caps-16amp-r300.html |
| 3 | Weld ferrule 1.5" TC, 316 (welded into bottom cap) | 14AMP-R150 | Glacier Tanks | $8.83 | 52 | 1.5" OD, 1.988" flange, 28.6 mm long | https://www.glaciertanks.com/fittings/stainless-steel-316-fittings.html |
| 4a | **Shower:** half coupling 1/2" FNPT, 316 cast 150# ×3, all on the spool (cold inlet, sensor, hot outlet) | 34-P | BuyFittingsOnline | 3 × $4.09 | "Available" ($40 order minimum) | 300 psi @ 72 °F, CF8M | https://www.buyfittingsonline.com/pipe-fittings-stainless-steel-1-2-in-half-coupling-316-ss-threaded-npt-34-p/ |
| 4b | **Sink:** full coupling 1/2" FNPT, 316/316L class 3000 forged ×3, each saddle-cut to an OFFSET horizontal coupling (cold inlet, sensor, hot outlet) | K3FC0.5SS | Pipe Fittings Direct | 3 × $10.06 | 1,896 in stock | ASME B16.11: 1.88" long, 1.12" OD | https://www.pipefittingsdirect.com/12inchnpt316stainlesssteelclass3000fullcouplings |
| 5 | Close nipple 1/2" MNPT × 1-1/8", 316/316L sch 40 welded (hot outlet → solenoid; replaces the 27-P hex nipple, rev C) | 27-6P1-1/8 | BuyFittingsOnline | $3.75 | listed (category page, 2026-12-24) | 1.125" long, fully threaded; standard welded sch 40 316 nipples are rated about 150 psi WOG | https://www.buyfittingsonline.com/stainless-steel-pipe-nipples-close-316-ss-npt-schedule-40-1-2-in-x-1-1-8-in-27-6p1-1-8/ |
| 5b | **Sink:** street elbow 90° 1/2" NPT, 316 cast class 150 ×2 (hot outlet: down, then along the tube to the solenoid) | K90ESS.5SS | Pipe Fittings Direct | 2 × $10.42 | 741 in stock | MSS SP-114; centre to female end 1.12", to male end 1.62" | https://pipefittingsdirect.com/1-2-inch-NPT-threaded-90-deg-316-Stainless-Steel-street-elbow |
| 6 | Clamp 3" single hinge, 316 ×2 | 13MHM-R300 | Glacier Tanks | 2 × $23.70 | 127 | 0.65" wide. Glacier gives no pressure rating. A heavy single-pin 3" (13MHHM) is rated 350 psi @ 70 °F / 195 psi @ 250 °F (Steel & O'Brien). | https://www.glaciertanks.com/tri-clamp-ss316-fittings-single-hinge-pressure-clamps-13mhm-r300.html |
| 7 | Clamp 1.5" single pin, heavy duty, **316** (element), wing nut | VARMHUS 1.5" SS316 (ASIN B0BSLFSRNQ) | Amazon | $9.99 | "In Stock" | For 50.5 mm (1.988") ferrule flange. No pressure rating published; the 13MHHM 1.5" equivalent is rated 500/300 psi. | https://www.amazon.com/dp/B0BSLFSRNQ |
| 8 | Gasket 3" TC, platinum-cured silicone, FDA ×2 | 40RXPX-300-FDA | Glacier Tanks | 2 × $2.60 | 281 | FDA | https://www.glaciertanks.com/fittings/tri-clamp-fittings-gaskets/gaskets-screens/silicone-gaskets.html |
| 9 | Gasket 1.5" TC, platinum-cured silicone, FDA | 40RXPX-150-FDA | Glacier Tanks | $1.75 | 2,143 | FDA | same |

The FDA EPDM alternatives are 40MPFE-150-FDA ($1.30, 281 in stock) and 40MPFE-300-FDA ($3.05, **out of stock**). Their rated range is −30 to 300 °F.

The Glacier 316 1.5" clamp (13MHM-R150, $14.69) shows **0 in stock**, which is why row 7 comes from Amazon.

### Heat

| # | Part | Part no. | Vendor | Price | Stock | Key dims / ratings | Source |
|---|---|---|---|---|---|---|---|
| 10 | Element 1650 W / 120 V, 1.5" TC flange, L6-30P blades, 304 (fixed; no upgrade path) | ELEMENT1650_TC | BrewHardware | $65.00 | 80 | 13.75 A, ~9" to flange, ULWD | https://www.brewhardware.com/product_p/element1650_tc.htm |
| 11 | Cord connector L6-30R (mates with element blades) | Leviton 2623 | Zoro | $41.59 | "Delivery by Jan 6" | 30 A 250 V, 2P3W grounding | https://www.zoro.com/leviton-locking-connector-l6-30r-30-a-250v-ac-single-phase-2-pole-screw-terminals-black-white-c2623-0pb/i/G1945173/ |
| 12 | Over-temp cutoff, ½" snap disc, **manual reset, open on rise 160 °F**, SPST-NC, surface-mount bracket, 1/4" QC terminals bent 90° | **Senasys 432-301A15-617** (calibration L617) | Senasys | $16.79 | In stock (web store shows "in stock" for this variant; no quantity given) | **15 A resistive @ 120 VAC** (10 A @ 240, 8.7 A @ 277), 5.8 FLA inductive; UL 873/353, UL E46315; 6,000 cycles; open 160 ± 8 °F; reset after a drop of at least 25 °F | https://senasys.com/product/432-301a1-1-2-manual-reset-thermostat-surface-mount-l/ · catalogue: https://senasys.com/wp-content/uploads/2017/02/432-Manual-Reset-Snap-Disc-Thermostat-Catalog.pdf |
| 13 | Element relay, SPST-NO, 12 VDC coil (1 W), flange mount, 0.250" QC contacts / 0.187" QC coil, dust cover | **TE T9AP1D52-12** (TE 6-1419102-0) | Heilind (via Findchips) | $3.16 | 2,169 | 30 A GP @ 240 VAC; **25 A resistive @ 240 VAC** (UL 508/873, 6k cycles; factory 100k), which covers a 120 VAC resistive load; coil **144 Ω → 83 mA, 1.0 W @ 12 V** | https://www.findchips.com/search/T9AP1D52-12 · datasheet: https://www.bc-robotics.com/datasheets/T9A-Relay.pdf |

Notes:
- **Cutoff tolerance:** the 432 L617 calibration is ±8 °F, so it trips at 152–168 °F. The wiki's ±11 °F (149–171 °F) is the old Selco figure.
- **Cutoff rating:** the element draws 13.75 A against the 15 A rating, 92% of it.
- **Relay rating:** the T9A datasheet gives resistive ratings at 240/250/277 VAC only, with no separate 120 VAC line. The 240 VAC rating covers 120 VAC, and the 30 A carry current covers the 13.75 A load.
- **Relay switching:** it is single-pole and switches the hot leg, in series with the cutoff.
- **Relay at other distributors:** Newark 17M3058 is $9.21 with 505 in stock; RS 70198757 is $4.08 with 1,053 listed but a 3-week lead time.
- **Why not a cheaper relay:** the cheaper 30 A sugar-cube relays (e.g. Song Chuan 832A-1A-F-C, about $1.66–3.35) are PCB-mount only. The tank unit is wired point to point, so it needs the QC-tab T9AP.

### Water valve

| # | Part | Part no. | Vendor | Price | Stock | Key dims / ratings | Source |
|---|---|---|---|---|---|---|---|
| 14 | Solenoid, NC, 12 VDC, 1/2" NPT, stainless body, **Viton (FKM)** seal, **semi-direct, 0 bar minimum**, lead-wire coil | **U.S. Solid USS2-00069** (U.S. Solid SKU JFSV00069, NPT; ASIN B00APDA6Z6) | Amazon (U.S. Solid store) | $48.73 | "In Stock" | Pressure 0–7 bar (0–101 psi) water; Cv 4.8; 16 mm orifice; **20 W (1.67 A)**; 14–248 °F; IP65; 4.33" × 2.96" × 2.25", 1.68 lb | https://www.amazon.com/dp/B00APDA6Z6 · vendor: https://ussolid.com/products/u-s-solid-electric-solenoid-valve-1-2-12v-dc-solenoid-valve-stainless-steel-body-normally-closed-viton-seal-html |

Check against the requirement:
- **Min differential 0 bar**, so it opens fully at 45 psi (3.1 bar), and at any lower supply pressure.
- **Max fluid temperature** 248 °F, above 125 °F.
- **Pressure drop at 2 GPM** = (2/4.8)² = **0.17 psi**.
- **Coil:** 20 W. It is energised only during a burst.

Sourcing:
- **U.S. Solid's own site** rate-limited every request today (HTTP 429), so I couldn't read its price or stock live. The Wayback snapshot of 2025-10-08 shows $40.77 with the NPT variant available, and the specs above. **The $48.73 Amazon buy box is the price used.**
- **Amazon listing error:** the spec table copies "Body Material: Brass" from the brass sibling. The selected variant, the title and U.S. Solid's page all say stainless steel. Check the listing before ordering.
- **Body grade not published:** U.S. Solid says only "Stainless Steel", not 316. Its 1/2" 145 psi pilot sibling is sold as **304**. Ask U.S. Solid before ordering if the body has to be 316.
- **Alternative: USS2-01005** (SKU JFSV01005, junction-box coil, ASIN B0CXWLG7SZ, $40.39 on Amazon, 10 in stock). It is semi-direct with a **0.1 bar** minimum, Cv 4.5, 17 W (1.42 A), 14–302 °F, 3.37" × 1.94" × 3.64", and its body grade is also unstated. It too opens fully at 45 psi. Not chosen, because the brief asked for the 0-differential version.

### Temperature sensing

| # | Part | Part no. | Vendor | Price | Stock | Key dims / ratings | Source |
|---|---|---|---|---|---|---|---|
| 15 | Thermowell (protection tube), 1/2" MNPT, 2" penetration, 316 | PETF1202 | Brewers Hardware | $10.00 | Orderable | 1/4" OD × 0.020" wall → 0.21" ID | https://www.brewershardware.com/Temperature-Probe-Ends/NPT-Threaded-Protection-Tubes/2-penetration-1-2-mpt-316ss-protection-tube-1.html |
| 16 | NTC thermistor probe, 10 kΩ @ 25 °C, B = 3435, 5 mm SS tip, 10 ft cable | NTC10K-C | ThermoMart | $7.99 | In stock | −50 to 150 °C; 20 × 5 mm tip fits the 0.21" (5.3 mm) well. Tolerance not published: one-point calibrate. | https://www.thermomart.com/temperature-sensor-cylinder-tip |

**Why an NTC thermistor and not a DS18B20:**
- **Wiring:** the control connector has one sense pin plus GND and no 3.3/5 V rail. A 2-wire NTC needs nothing more. A DS18B20 would need parasite power with a strong pull-up, or an extra pin.
- **Cable error:** at 125 °F the NTC is about 3.88 kΩ and changes about 3.3 %/K (≈126 Ω/K). A few metres of 22 AWG round trip is under 1 Ω, an error well under 0.01 °C.
- **Fault detection:** an open sensor reads at the ADC rail and a shorted sensor reads at ground. That maps directly onto the wiki's firmware fault rule (heat off on open, short or out of range).
- **Cost to the control box:** it needs one ADC input with a pull-up/divider and an RC filter, because the line runs past the 120 VAC element wiring.

### Low-voltage power

| # | Part | Part no. | Vendor | Price | Stock | Key dims / ratings | Source |
|---|---|---|---|---|---|---|---|
| 17 | 120 VAC → 12 VDC encapsulated supply, screw terminals | IRM-30-12ST | Digi-Key (Mean Well) | $14.40 | In stock ("ships today") | 12 V, 2.5 A, 30 W | https://www.digikey.com/en/products/detail/mean-well-usa-inc/IRM-30-12ST/7704673 |
| 18 | Flyback diode ×2 (across the relay coil, and across the solenoid coil at the solenoid) | 1N4007-T | Digi-Key | 2 × $0.22 | 27,247 | 1 A, 1000 V | https://www.digikey.com/en/products/detail/diodes-incorporated/1N4007-T/607 |

12 V load, all on during a hot-water burst:

| Load | Current |
|---|---|
| Solenoid USS2-00069 (20 W) | 1.67 A |
| Relay coil T9AP1D52-12 (1.0 W) | 0.08 A |
| Control box (§4): XIAO ESP32-C3 75 mA Wi-Fi active + OLED ~20 mA at 3.3 V, through the 5 V buck. About 0.05 A average at 12 V, ~0.2 A on Wi-Fi TX peaks. | 0.20 A (peak allowance) |
| **Total** | **≈1.95 A (≈23.5 W)** |

**The PSU stays IRM-30-12ST** (2.5 A, so the load is 78% of its rating).
- **Downsizing doesn't fit:** the IRM-20-12 (1.67 A) can't carry the 1.67 A solenoid plus the relay, and the IRM-15-12 is smaller still.
- **Why the load went up:** the semi-direct valve's coil draws twice the GC valve's 10 W.

### Connectors (BuyDeutsch prices, 2026-12-24)

One 6-way DT connector between the tank and the control box. Sockets go on the tank side, because those pins carry +12 V. **The cable side (DT04-6P set) belongs to the control box and is counted in §4 (C9), not in the tank-unit total.**

Pinout (wiki): 1 +12 V, 2 GND, 3 element relay drive, 4 temp sense, 5 solenoid drive (low side), 6 spare.

| # | Part | Part no. | Price | Stock |
|---|---|---|---|---|
| 19 | Control, tank side: 6-way plug | DT06-6S | $3.30 | Available |
| 20 | Wedgelock for DT06-6S | W6S | $0.25 | Available |
| 21 | Socket contacts ×6, size 16, 16–20 AWG, 13 A (pin 6 populated as a spare) | 0462-201-16141 | 6 × $0.59 | Available |

Source: https://www.buydeutsch.com/products/dt06-6s · /w6s · /0462-201-16141 (BuyDeutsch is closed Dec 24–25 and ships from Dec 28). DT06-6S body: 30.94 × 18.19 × 22.63 mm (TE product page).

Rev A rows removed: the DT06-4S/DT04-4P control set and the whole DT06-2S/DT04-2P trigger set.

**Solenoid wiring:** solenoid + goes to the tank's +12 V (W4) and solenoid − goes to pin 5, with D2 (row 18) across the coil at the solenoid. The control box switches pin 5 to ground through the second Adafruit 5648 (C13). Water still releases with the heat off, because the heat button gates only the relay.

**Control cable: 6-core 18 AWG** (5 used, pin 6 spare), because it carries the solenoid's 1.67 A. Over a 3 m run the round trip is 6 m × 20.9 mΩ/m × 1.67 A ≈ **0.21 V**. 18 AWG is inside the size-16 contacts' 16–20 AWG range. Not priced: the length depends on the install.

### Stand-alone shower trigger (separate assembly, shower only)

The shower's air button, air line and air switch form a **stand-alone unit under the tub floor**. Only two signal wires run from it to the shower control box's trigger input (C14). It is not part of the tank unit.

| # | Part | Part no. | Vendor | Price | Stock | Key dims / ratings | Source |
|---|---|---|---|---|---|---|---|
| T1 | Pneumatic air switch, momentary, SPDT (wire C + NO) | Presair TVM111A (Tinytrol) | PresAir / Senasys | $21.95 | "In Stock" | 1/2" mounting thread with flats, centre air spout; 21 A, 1 hp @ 125 VAC (no DC rating published; the load is now a 3.3 V GPIO at <1 mA); operating range −22 to 150 °F | https://presair.com/presair-part-number-index/tvm111a-tinytrol-miniature-air-switch/ |

- The spout's fit with the existing disposal-button tubing is not confirmed. Check the tube ID against the spout before ordering.
- The mounting bracket or box under the tub floor and the 2-wire run to the control box are not priced.
- **Sink trigger:** a foot switch in the kick plate, wired the same way to the sink control box. **Not chosen yet; unpriced.**

## 3. Cost per unit (tank unit)

Shipping and welding are excluded. Shared tank parts (rows 2–21, without 4a/4b/5b) come to **$339.27**. Both variants have the identical tank enclosure. They differ in the spool, the couplings (4a vs 4b) and the sink's street elbows (5b).

| Variant | Tank unit | + control box (§4, $55.34) | + trigger | **Total** |
|---|---|---|---|---|
| **Shower** (3"×18" spool) | **$464.83** | $520.17 | + TVM111A stand-alone trigger (T1) $21.95 | **$542.12** |
| **Sink** (3"×12" spool, horizontal) | **$475.76** | $531.10 | + foot switch (not chosen, unpriced) | **$531.10 + foot switch** |

How the rev B totals were reached from rev A ($366.82 shared):
- Removed the DT06-4S set (rows 19–21, $4.94) and the DT06-2S/DT04-2P trigger sets (rows 25–30, $4.67): −$9.61.
- Added the DT06-6S set (rows 19–21, $7.09): → $364.30.
- The TVM111A ($21.95) moved out of the tank unit into the stand-alone shower trigger (T1).
- The control box went from $48.74 to $55.34 (see §4).
- (rev C) Row 5: the $16.51 hex nipple became a $3.75 close nipple (−$12.76) → shared $351.54. Row 4 stays at 3 couplings: the top-cap coupling is gone and the hot outlet coupling moved to the spool.
- (rev C sink, horizontal) Row 4 split: the shower keeps 3 × 34-P ($12.27, now 4a); the sink takes 3 × K3FC0.5SS ($30.18, 4b) and adds 2 × K90ESS.5SS street elbows ($20.84, 5b). Shared → $339.27; shower $113.29 + $339.27 + $12.27 = **$464.83** (unchanged); sink $85.47 + $339.27 + $30.18 + $20.84 = **$475.76** (was $437.01, +$38.75).

Still unpriced:
- **Welding:** the four TIG operations in §1 (ferrule into the bottom cap, three spool couplings) plus the top-cap tapping need a local shop quote. The sink's are the same count, but with an offset bore and three offset saddles.
- **Sink foot switch:** not chosen.
- **Wire and cable:** the tank wiring, the 6-core 18 AWG control cable and the 2-wire trigger run (lengths depend on the install).
- **Shower trigger mounting** under the tub floor.
- **Small fasteners.**

What changed the totals:
- (rev A) The solenoid went from a $449 placeholder to $48.73, and the relay from $35.03 to $3.16.
- (rev B) DT 6-pin replaces the 4-pin and 2-pin sets; the solenoid driver and trigger input moved into the control box.

## 4. Control box BOM (sink control box #1)

Off-the-shelf modules on a 4 × 6 cm protoboard behind a Decora blank insert in a single-gang box. Firmware is ESPHome:
- `esp32` with board `seeed_xiao_esp32c3`
- `ssd1306_i2c`
- `adc` + `resistance` + `ntc`
- `binary_sensor` GPIO buttons
- `output`/`switch` GPIO for the relay and the solenoid
- `binary_sensor` GPIO for the trigger (pull-up, inverted, ~20 ms `delayed_on` debounce)

| # | Part | Part no. | Vendor | Price | Stock (2026-12-24) | Key dims / ratings | Source |
|---|---|---|---|---|---|---|---|
| C1 | Display, 0.96" 128×64 monochrome OLED, SSD1306, I²C (STEMMA QT) | Adafruit 326 | Adafruit | $14.00 (holiday price; list $17.50) | In stock | PCB 29.2 × 26.7 mm, screen 26.6 × 19 mm, mounting holes 24 mm apart, ~20 mA, 3.3 V | https://www.adafruit.com/product/326 |
| C2 | MCU, ESP32-C3, Wi-Fi/BLE | Seeed XIAO ESP32-C3 (SKU 113991054) | Seeed Studio | $4.41 (list $4.90) | Orderable (no stock count shown) | 21 × 17.8 mm; 5 V VIN; 3V3 out 500 mA max; 75 mA Wi-Fi active | https://www.seeedstudio.com/Seeed-XIAO-ESP32C3-p-5431.html |
| C3 | Buck 12 V → 5 V (feeds XIAO 5 V pin; XIAO's 3V3 runs the OLED and NTC divider) | Adafruit 4739 (MPM3610 5 V) | Adafruit | $5.56 (list $6.95) | In stock | 21 V max in, 5 V 1.2 A out | https://www.adafruit.com/product/4739 |
| C4 | Low-side MOSFET driver for the relay-drive pin, J3-3 (sinks the 83 mA T9A coil) | Adafruit 5648 (AO3406) | Adafruit | $3.16 | In stock | 3 V logic; 30 V / 3.6 A peak, 70 mΩ; on-board 1N4007 flyback; terminal blocks; 25.4 × 17.7 × 7.2 mm | https://www.adafruit.com/product/5648 |
| C5 | NTC divider resistor 10 kΩ 1% ¼ W metal film (3V3 → sense; NTC sense → GND) | Yageo MFR-25FBF52-10K | Newark 49AK5968 | $0.10 | 10,338 | 1%, 100 ppm/°C | https://www.newark.com/yageo/mfr-25fbf52-10k/res-10k-0-25w-axial-metal-film/dp/32AK0424 |
| C6 | ADC filter cap 0.1 µF 50 V X7R radial (sense → GND; τ = 10k ∥ NTC × 0.1 µF ≈ 0.3 ms) | TDK FG28X7R1H104KNT06 | Digi-Key | $0.25 | 72,275 | 50 V X7R | https://www.digikey.com/en/products/detail/tdk-corporation/FG28X7R1H104KNT06/5803202 |
| C7 | Buttons ×3, 12 mm square tactile with snap-on caps (heat, up, down). The pack has 15. | Adafruit 1010 | Adafruit | $4.76 (list $5.95) | In stock | 12 × 12 mm switches | https://www.adafruit.com/product/1010 |
| C8 | Carrier, 4 × 6 cm protoboard. The pack has 3. | Adafruit 4785 | Adafruit | $2.00 (list $2.50) | In stock | 40 × 60 mm | https://www.adafruit.com/product/4785 |
| C9 | Control cable connector, cable side: DT04-6P ($2.87) + W6P ($0.28) + 6 × 0460-202-16141 pin, size 16, 16–20 AWG ($0.25) | DT04-6P / W6P / 0460-202-16141 | BuyDeutsch | $4.65 | Available | 6-way receptacle, mates with row 19 | https://www.buydeutsch.com/products/dt04-6p |
| C10 | Single-gang box, old work, PVC, 14 cu in | Carlon B114R-UPC | Amazon (ASIN B0002HLYLK) | $7.50 | In stock | 4-1/8" × 2-1/4" × **2-3/4" deep** (outside) | https://www.amazon.com/dp/B0002HLYLK |
| C11 | Decora blank insert (cut a display window and 3 button holes) | Leviton 80414-W | Home Depot | $3.61 (search-listing price; page not fetchable) | not verified | Fills a Decora opening; screws included | https://www.homedepot.com/p/Leviton-Decora-1-Gang-White-Decora-Rocker-Nylon-Standard-Wall-Plate-1-Pack-80414-W-R52-80414-00W/202059798 |
| C12 | Decora 1-gang wallplate | Leviton 80401-W | EMI Supply | $0.68 | Orderable | Standard size; Decora opening 1.31" × 2.62" (33.3 × 66.7 mm) | https://www.emisupply.com/lev-80401-w-leviton-80401-w-decora-wallplate-standard-size-gang-1-white |
| C13 | Second low-side MOSFET driver, for the **solenoid** (J3-5, 1.67 A for ~3 s bursts, 15 s firmware cap) | Adafruit 5648 (AO3406) | Adafruit | $3.16 | In stock | same as C4; wire its GND with 18 AWG to J3-2 (header pin, not the 2 A JST) | https://www.adafruit.com/product/5648 |
| C14 | Trigger input terminal, 2-pin, 0.1" pitch (fits the 0.1" protoboard; the 3.5 mm Adafruit 724 does not) | Adafruit 2138 (2-pin) | Adafruit | $0.95 | In stock | 26–20 AWG; ~9 × 6 × 5 mm | https://www.adafruit.com/product/2138 |
| C15 | Trigger series resistor 1 kΩ 1% ¼ W (J4-1 → GPIO5) | Yageo MFR-25FBF52-1K | Digi-Key | $0.10 (price not read: Digi-Key/Newark blocked the fetch; same series and price as C5) | 63,274 (Digi-Key search listing) | 1%, 100 ppm/°C | https://www.digikey.com/en/products/detail/yageo/MFR-25FBF52-1K/13011 |
| C16 | Trigger filter cap 0.1 µF 50 V X7R (GPIO5 → GND) | TDK FG28X7R1H104KNT06 | Digi-Key | $0.25 | 72,275 | same part as C6 | https://www.digikey.com/en/products/detail/tdk-corporation/FG28X7R1H104KNT06/5803202 |
| C17 | Gate pull-downs 10 kΩ ×2 (GPIO20 and GPIO10 → GND), so both drivers stay off while the XIAO is in reset | Yageo MFR-25FBF52-10K | Newark 49AK5968 | 2 × $0.10 | 10,338 | same part as C5 | https://www.newark.com/yageo/mfr-25fbf52-10k/res-10k-0-25w-axial-metal-film/dp/32AK0424 |
| | **Control box total** | | | **$55.34** | | | |

**Solenoid driver rating (C13):**
- **The AO3406 itself covers it.** Its datasheet rates it 3.6 A continuous at 25 °C and 2.9 A at 70 °C (both at VGS 10 V), 15 A pulsed, RDS(on) < 70 mΩ at 4.5 V. That is about 2.2× and 1.7× the 1.67 A load. At ~0.1 Ω with the 3.3 V gate it dissipates about 0.28 W, roughly +35 °C at 125 °C/W, and only for 3–15 s.
- **The Adafruit board rating does not cover it continuously.** Adafruit rates the 5648 board for **1.5 A continuous, 3 A peak** (the JST input is 2 A). The 1.67 A solenoid is 11% over the continuous figure and under the peak. It is acceptable here only because the duty is intermittent (≈3 s typical, firmware cap ≈15 s).
- **Gate drive:** the datasheet gives VGS(th) 1.5–2.5 V and no RDS(on) figure at 3.3 V. Check that the board runs cool on a bench test at 1.67 A for 15 s.

**Trigger input (C14–C16):** J4 pin 1 → 1 kΩ → GPIO5, with 0.1 µF to GND at the pin. J4 pin 2 is GND. The internal pull-up (~45 kΩ) holds it high, and the switch pulls it low.
- The RC gives about 0.1 ms on press and 4.5 ms on release. With ESPHome debounce this rejects pickup on the long switch run, and the 1 kΩ limits ESD current into the pin.
- **Not on a strapping pin:** at power-up the 0.1 µF would hold the pin low, and on GPIO9 that would force download mode.

**Display fit, in the 33 × 67 mm portrait opening:**
- **Display:** the OLED PCB is 26.7 mm wide × 29.2 mm tall, so it fits inside 33 mm with about 3 mm each side. The window cut in the insert only needs to clear the 26.6 × 19 mm glass.
- **Text:** "125" in a ~40 px font fills about half the 128 × 64 panel.
- **Buttons:** that leaves about 37 mm of height. Up and down go side by side (2 × 12 mm caps plus a 3 mm gap = 27 mm across) with heat centred below (27 mm tall in total).
- **Burn-in:** the display shows the temperature continuously, and OLED pixels left lit dim unevenly over time. Firmware should dim it, or shift the digits a pixel now and then.

**Depth fit:**

| Layer | Depth |
|---|---|
| Insert | ~3 mm |
| Gap: OLED module on 5 mm standoffs and button caps (cap height not published; set at assembly) | ~6 mm |
| Protoboard | 1.6 mm |
| Rear components: XIAO on headers ~10 mm (tallest), trigger terminal ~9 mm, two MOSFET boards 7.2 mm, buck ~5 mm | ~12 mm |
| **Total** | **≈ 23 mm (0.9")** |

- The B114R is 2-3/4" (70 mm) deep outside, leaving about 40 mm for the cable and the strain relief.
- Inside, the box is about 51 mm wide. The 40 × 60 mm carrier fits between the screw bosses, whose screws are 3.28" (83 mm) apart.
- **Rev B rear layout** (model/control_box.py, no clashes): the XIAO and buck are side by side at the top, the two 5648 boards side by side at the bottom (1.6 mm apart), and a 6 mm strip between them holds the NTC divider, the pull-downs, the trigger RC and J4. The board standoffs moved to (±15.4, 9.5) mm (M2) and (±12, −28) mm, where the rear face is free. Stack depth is still 22.6 mm, leaving 50.6 mm behind it for the 6-core cable and the trigger pair.

**Pin plan (XIAO ESP32-C3):**
The XIAO has 11 GPIOs. Only 7 are clean: GPIO3, 4, 5, 6, 7, 10 and 20. GPIO2, 8 and 9 are strapping pins, and GPIO21 (TX) toggles at boot. Rev B needs 9 signals, so two of the panel buttons go on strapping pins, where a button only matters if it is held at power-up.
- **NTC:** D1/GPIO3 (ADC1_CH3). Avoid D0/GPIO2, a strapping pin that the divider would hold mid-rail at boot.
- **I²C:** D4/GPIO6 (SDA) and D5/GPIO7 (SCL).
- **Relay drive:** D7/GPIO20 into C4.
- **Solenoid drive:** D10/GPIO10 into C13 (moved from the HEAT button).
- **Trigger:** D3/GPIO5 via C14–C16, internal pull-up (moved from the DOWN button).
- **Buttons, internal pull-ups:** HEAT D2/GPIO4. UP D9/GPIO9 (the XIAO's own BOOT button is already on this pin, so held at power-up it enters download mode, exactly like BOOT). DOWN D8/GPIO8 (a strap only for download mode).
- **Unused:** D0/GPIO2 and D6/GPIO21.
- **Outputs at reset:** C17 holds both driver inputs low, so the relay and solenoid are off while the XIAO is in reset or reboots. This is what the wiki's "watchdog → valve closes" rule relies on.
- **Power:** 12 V → C3 → XIAO 5 V. The tank's 12 V and GND come in on the DT04-6P (pins 1 and 2).

**NTC voltages:** the sense pin reads about 0.92 V at 125 °F (NTC ≈ 3.88 kΩ) and about 1.7 V at 70 °F, within the ADC's 0–2.5 V range at 12 dB attenuation.
- Open sensor: 3.3 V, above the range.
- Shorted sensor: 0 V.
- Both are easy to detect for the firmware fault rule.
