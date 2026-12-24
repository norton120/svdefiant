# Jimmy Shower V2: tank unit and control box BOM

Researched 2026-12-24. The spec is wiki page **Jimmy-Shower-V2**. Prices and stock were read from the vendor pages on that date. Shipping and the welding labour are not included.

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
- **Over-temp cutoff (Senasys 432, surface-mount bracket):** on the flat outer face of the top cap, beside the centre outlet. Fit check:
  - Bracket (Senasys 432 catalogue, "432 Series Bracket Options"): mounting holes **0.937" (23.80 mm)** apart, hole radius 0.075" (Ø0.150", clears #6), end radius 0.156", bracket width **0.687" (17.45 mm)**, disc body Ø0.625". Overall envelope ≈ 1.25" × 0.687".
  - Usable flat face: from the outlet coupling's keep-out out to the 3" clamp lip at about r 1.45". BuyFittingsOnline doesn't publish the 34-P OD. Assuming a typical 1/2" 150# cast coupling of about 1.10" OD plus a 0.12" fillet weld, the keep-out is r ≈ 0.67". That leaves a 0.78"-wide band.
  - Laid tangentially (as a chord) with the disc centre at r ≈ 1.08", the bracket spans r 0.74"–1.42". The holes sit at r ≈ 1.18" and the hole ends reach r ≈ 1.33". **It fits, with about 0.07" clearance to the weld and 0.03" to the clamp lip.** That is tight, so confirm with the measured coupling OD and weld size in CAD. It doesn't fit laid radially.
  - Fasteners: two blind-tapped #6-32 holes in the 0.25" cap.
  - Terminals: order the **90° bent 1/4" QC** variant (−A15) to keep the height low under the solenoid body.
- **Hot outlet:** 1/2" half-coupling welded at the centre of the top cap → 1/2" 316 hex nipple → solenoid inlet.

Welding work, per unit (quote from a local TIG shop, not priced):
- (a) Bore the bottom cap and weld in the 1.5" ferrule.
- (b) Weld a 1/2" coupling at the centre of the top cap.
- (c) Weld two 1/2" couplings onto the spool.

## 2. Bill of materials (per unit)

### Tank shell and plumbing

| # | Part | Part no. | Vendor | Price | Stock (2026-12-24) | Key dims / ratings | Source |
|---|---|---|---|---|---|---|---|
| 1a | Spool 3"×18", 316 (shower) | SP-R300-018 | Glacier Tanks | $113.29 | 7 | 2.87" ID, 0.065" wall, 3A | https://www.glaciertanks.com/fittings/stainless-steel-316-fittings/tri-clamp-fittings/spools.html |
| 1b | Spool 3"×12", 316 (sink) | SP-R300-012 | Glacier Tanks | $85.47 | 3 | same | same |
| 2 | End cap 3" TC, 316 ×2 (bottom: element port; top: outlet) | 16AMP-R300 | Glacier Tanks | 2 × $23.58 | **3** (one shower plus one sink unit needs 4) | 3.583" flange, 0.25" thick | https://www.glaciertanks.com/tri-clamp-ss316-fittings-end-caps-16amp-r300.html |
| 3 | Weld ferrule 1.5" TC, 316 (welded into bottom cap) | 14AMP-R150 | Glacier Tanks | $8.83 | 52 | 1.5" OD, 1.988" flange, 28.6 mm long | https://www.glaciertanks.com/fittings/stainless-steel-316-fittings.html |
| 4 | Half coupling 1/2" FNPT, 316 cast 150# ×3 (cold inlet, sensor, top outlet) | 34-P | BuyFittingsOnline | 3 × $4.09 | "Available" ($40 order minimum) | 300 psi @ 72 °F, CF8M | https://www.buyfittingsonline.com/pipe-fittings-stainless-steel-1-2-in-half-coupling-316-ss-threaded-npt-34-p/ |
| 5 | Hex nipple 1/2" MNPT, 316 (top outlet → solenoid) | 27-P | BuyFittingsOnline | $16.51 | "Available" | 300 psi @ 72 °F | https://www.buyfittingsonline.com/pipe-fittings-stainless-steel-1-2-in-hex-nipple-316-ss-threaded-npt-27-p/ |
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
| 18 | Flyback diode ×2 (across relay coil and solenoid coil) | 1N4007-T | Digi-Key | 2 × $0.22 | 27,247 | 1 A, 1000 V | https://www.digikey.com/en/products/detail/diodes-incorporated/1N4007-T/607 |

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

### Connectors (BuyDeutsch prices and stock)

Sockets go on the tank side, because those pins carry +12 V. **Rows 22–24 (cable side of the control connector) belong to the control box and are counted in §4, not in the tank-unit total.**

| # | Part | Part no. | Price | Stock |
|---|---|---|---|---|
| 19 | Control, tank side: 4-way plug | DT06-4S | $2.33 | 3,183 |
| 20 | Wedgelock for DT06-4S | W4S | $0.25 | 4,241 |
| 21 | Socket contacts ×4, size 16, 16–20 AWG, 13 A | 0462-201-16141 | 4 × $0.59 | 106,240 |
| 22 | Control, cable side: 4-way receptacle (control box, §4) | DT04-4P | $1.42 | 6,887 |
| 23 | Wedgelock for DT04-4P (control box, §4) | W4P | $0.29 | 4,885 |
| 24 | Pin contacts ×4 (control box, §4) | 0460-202-16141 | 4 × $0.25 | 114,077 |
| 25 | Trigger, tank side: 2-way plug | DT06-2S | $1.39 | 8,049 |
| 26 | Wedgelock | W2S | $0.21 | 2,975 |
| 27 | Socket contacts ×2 | 0462-201-16141 | 2 × $0.59 | (above) |
| 28 | Trigger, switch side: 2-way receptacle | DT04-2P | $1.21 | 4,643 |
| 29 | Wedgelock | W2P | $0.18 | 3,120 |
| 30 | Pin contacts ×2 | 0460-202-16141 | 2 × $0.25 | (above) |

Source: https://www.buydeutsch.com/collections/dt-series

The control pinout has no trigger line, so the trigger contacts switch the solenoid's 12 V directly (1.67 A, within the 13 A contacts). That is why the foot trigger still releases water with the heat off.

### Shower trigger (shower unit only)

| # | Part | Part no. | Vendor | Price | Stock | Key dims / ratings | Source |
|---|---|---|---|---|---|---|---|
| 31 | Pneumatic air switch, momentary, SPDT | Presair TVM111A (Tinytrol) | PresAir / Senasys | $21.95 | "In Stock" | 1/2" mounting thread with flats, centre air spout; 21 A, 1 hp @ 125 VAC (no DC rating published; the load is 1.67 A at 12 VDC); operating range −22 to 150 °F | https://presair.com/presair-part-number-index/tvm111a-tinytrol-miniature-air-switch/ |

The spout's fit with the existing disposal button tubing is not confirmed. Check the tube ID against the spout before ordering.

## 3. Cost per unit (tank unit)

Shipping and welding are excluded. Shared tank parts (rows 2–21 and 25–30, excluding rows 22–24) come to **$366.82**.

| Variant | Tank unit | With control box (§4, $48.74) |
|---|---|---|
| **Shower** (3"×18" spool + TVM111A) | **$502.06** | **$550.80** |
| **Sink** (3"×12" spool, no trigger switch) | **$452.29** | **$501.03** |

Still unpriced:
- **Welding:** the four TIG operations in §1 need a local shop quote.
- **Sink foot switch:** the 2-way DT04-2P connector half is in the BOM, but the switch itself isn't chosen.
- **Wire and cable:** the tank wiring and the control-box cable (length depends on the install).
- **Small fasteners.**

What changed the totals:
- The solenoid went from a $449 placeholder to $48.73.
- The relay went from $35.03 to $3.16.
- The control-side DT04-4P set ($2.71) moved into §4.

## 4. Control box BOM (sink control box #1)

Off-the-shelf modules on a 4 × 6 cm protoboard behind a Decora blank insert in a single-gang box. Firmware is ESPHome:
- `esp32` with board `seeed_xiao_esp32c3`
- `ssd1306_i2c`
- `adc` + `resistance` + `ntc`
- `binary_sensor` GPIO buttons
- `output`/`switch` GPIO for the relay

| # | Part | Part no. | Vendor | Price | Stock (2026-12-24) | Key dims / ratings | Source |
|---|---|---|---|---|---|---|---|
| C1 | Display, 0.96" 128×64 monochrome OLED, SSD1306, I²C (STEMMA QT) | Adafruit 326 | Adafruit | $14.00 (holiday price; list $17.50) | In stock | PCB 29.2 × 26.7 mm, screen 26.6 × 19 mm, mounting holes 24 mm apart, ~20 mA, 3.3 V | https://www.adafruit.com/product/326 |
| C2 | MCU, ESP32-C3, Wi-Fi/BLE | Seeed XIAO ESP32-C3 (SKU 113991054) | Seeed Studio | $4.41 (list $4.90) | Orderable (no stock count shown) | 21 × 17.8 mm; 5 V VIN; 3V3 out 500 mA max; 75 mA Wi-Fi active | https://www.seeedstudio.com/Seeed-XIAO-ESP32C3-p-5431.html |
| C3 | Buck 12 V → 5 V (feeds XIAO 5 V pin; XIAO's 3V3 runs the OLED and NTC divider) | Adafruit 4739 (MPM3610 5 V) | Adafruit | $5.56 (list $6.95) | In stock | 21 V max in, 5 V 1.2 A out | https://www.adafruit.com/product/4739 |
| C4 | Low-side MOSFET driver for the relay-drive pin (sinks the 83 mA T9A coil) | Adafruit 5648 (AO3406) | Adafruit | $3.16 | In stock | 3 V logic; 30 V / 3.6 A peak, 70 mΩ; on-board 1N4007 flyback; terminal blocks; 25.4 × 17.7 × 7.2 mm | https://www.adafruit.com/product/5648 |
| C5 | NTC divider resistor 10 kΩ 1% ¼ W metal film (3V3 → sense; NTC sense → GND) | Yageo MFR-25FBF52-10K | Newark 49AK5968 | $0.10 | 10,338 | 1%, 100 ppm/°C | https://www.newark.com/yageo/mfr-25fbf52-10k/res-10k-0-25w-axial-metal-film/dp/32AK0424 |
| C6 | ADC filter cap 0.1 µF 50 V X7R radial (sense → GND; τ = 10k ∥ NTC × 0.1 µF ≈ 0.3 ms) | TDK FG28X7R1H104KNT06 | Digi-Key | $0.25 | 72,275 | 50 V X7R | https://www.digikey.com/en/products/detail/tdk-corporation/FG28X7R1H104KNT06/5803202 |
| C7 | Buttons ×3, 12 mm square tactile with snap-on caps (heat, up, down). The pack has 15. | Adafruit 1010 | Adafruit | $4.76 (list $5.95) | In stock | 12 × 12 mm switches | https://www.adafruit.com/product/1010 |
| C8 | Carrier, 4 × 6 cm protoboard. The pack has 3. | Adafruit 4785 | Adafruit | $2.00 (list $2.50) | In stock | 40 × 60 mm | https://www.adafruit.com/product/4785 |
| C9 | Control cable connector, cable side: DT04-4P + W4P + 4 × 0460-202-16141 | rows 22–24 | BuyDeutsch | $2.71 | see rows 22–24 | — | https://www.buydeutsch.com/collections/dt-series |
| C10 | Single-gang box, old work, PVC, 14 cu in | Carlon B114R-UPC | Amazon (ASIN B0002HLYLK) | $7.50 | In stock | 4-1/8" × 2-1/4" × **2-3/4" deep** (outside) | https://www.amazon.com/dp/B0002HLYLK |
| C11 | Decora blank insert (cut a display window and 3 button holes) | Leviton 80414-W | Home Depot | $3.61 (search-listing price; page not fetchable) | not verified | Fills a Decora opening; screws included | https://www.homedepot.com/p/Leviton-Decora-1-Gang-White-Decora-Rocker-Nylon-Standard-Wall-Plate-1-Pack-80414-W-R52-80414-00W/202059798 |
| C12 | Decora 1-gang wallplate | Leviton 80401-W | EMI Supply | $0.68 | Orderable | Standard size; Decora opening 1.31" × 2.62" (33.3 × 66.7 mm) | https://www.emisupply.com/lev-80401-w-leviton-80401-w-decora-wallplate-standard-size-gang-1-white |
| | **Control box total** | | | **$48.74** | | | |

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
| Rear components: XIAO on headers ~10 mm (tallest), buck ~5 mm, MOSFET board 7.2 mm | ~12 mm |
| **Total** | **≈ 23 mm (0.9")** |

- The B114R is 2-3/4" (70 mm) deep outside, leaving about 40 mm for the cable and the strain relief.
- Inside, the box is about 51 mm wide. The 40 × 60 mm carrier fits between the screw bosses, whose screws are 3.28" (83 mm) apart.

**Pin plan (XIAO ESP32-C3):**
- **NTC:** D1/GPIO3 (ADC1_CH3). Avoid D0/GPIO2, a strapping pin that the divider would hold mid-rail at boot.
- **I²C:** D4/GPIO6 (SDA) and D5/GPIO7 (SCL).
- **Buttons:** D2/GPIO4, D3/GPIO5 and D10/GPIO10, with internal pull-ups.
- **Relay drive:** D7/GPIO20 into C4. GPIO21 (TX) toggles at boot.
- **Power:** 12 V → C3 → XIAO 5 V. The tank's 12 V and GND come in on the DT04-4P.

**NTC voltages:** the sense pin reads about 0.92 V at 125 °F (NTC ≈ 3.88 kΩ) and about 1.7 V at 70 °F, within the ADC's 0–2.5 V range at 12 dB attenuation.
- Open sensor: 3.3 V, above the range.
- Shorted sensor: 0 V.
- Both are easy to detect for the firmware fault rule.
