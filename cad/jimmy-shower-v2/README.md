# Jimmy Shower V2 — CAD

CAD source and exports for V2 of the Jimmy Shower water heater.
Design notes and requirements: https://github.com/norton120/svdefiant/wiki/Jimmy-Shower-V2

Not yet published on the site.

## Layout

- `model/` — build123d (Python) source; the model is generated from these scripts
- `out/` — exported STEP (open in FreeCAD), PNG renders and per-layer STL files
- `calcs/` — sizing calculations (not started)
- `schematics/` — plumbing and wiring diagrams (SVG, generated from Python/schemdraw source)
- `weld/` — weld fabrication drawings (SVG per sheet + combined PDF), generated from the model by `weld/weld_drawings.py`
- `bom.md` — bill of materials (draft)

## Files

| File | What it is |
|---|---|
| `model/tank_unit.py` | Parametric tank unit. Parameters: spool length (`18` = shower, `12` = sink) and orientation (`build(L, orient=...)`; default: shower VERTICAL, sink HORIZONTAL, rev C). Both variants use the identical enclosure and gland drilling. Layers: shell, ports, internals, safety, valve, electronics, mount, insulation (toggle `insulation=False`). Prints the envelope, the parts outside the height limit, a solid-on-solid clash check and the closest clearances. |
| `model/control_box.py` | Control box #1: Decora plate + cut insert, OLED, 3 buttons, protoboard stack (XIAO, buck, two 5648 drivers, trigger terminal + RC), Carlon B114R box. Prints a clash and fit report. |
| `model/render_views.py` | Orthographic iso / front / side / plan PNG renderer for the per-layer STLs (`--skip=`, `--box=` clip, `--wallbox` views, `--grid` 2 × 2 layout for the long horizontal sink). |
| `model/build_all.sh` | Rebuilds every model, render and schematic. Run from this directory. |
| `out/tank_unit_shower_18in.step`, `out/tank_unit_sink_12in.step` | Assemblies with named parts grouped by layer. |
| `out/tank_unit_{shower_18in,sink_12in}.png` | 4-view renders without insulation. |
| `out/tank_unit_{shower_18in,sink_12in}_insulated.png` | The same, with the foam layer. |
| `out/detail_top_cap_shower.png` | Shower top end close-up: side outlet, cutoff, solenoid. |
| `out/detail_sink_far_end.png`, `out/detail_sink_element_end.png` | Sink close-ups: outlet, street elbows, solenoid and far-cap cutoff; element stack, cord loop and the lid-down enclosure on its hanger. |
| `out/control_box.step`, `out/control_box.png`, `out/control_box_internals.png` | Control box assembly and renders. |
| `out/stl/*.stl` | Per-layer meshes used by the renderer. |
| `schematics/wiring.py` → `wiring.svg` (`wiring.png` preview) | 120 V, 12 V, DT 6-pin pinout, box-driven solenoid, trigger input, control box internals, firmware rules. |
| `weld/weld_drawings.py` → `weld/JS2-W1…W6_*.svg`, `weld/jimmy_shower_v2_weld_drawings.pdf` | Dimensioned weld sheets, rev C. Shower: W1 bottom cap + ferrule, W2 top cap (machining only), W3 18" spool. Sink: W4 12" spool with offset couplings, W5 element-end cap with an OFFSET ferrule bore, W6 far-end cap (machining only). |
| `schematics/plumbing.py` → `plumbing.svg` (`plumbing.png` preview) | Supply → side inlet → tank → side outlet → solenoid → spigot / rain head; expansion path back to the accumulator. Drawn for the vertical shower, with a sink-horizontal variant note. |

Build: `source /data/workspace/cad/env.sh && bash model/build_all.sh` (build123d 0.15, schemdraw 0.23).

## Envelope (inches, rev C)

**Shower, 18", VERTICAL: H × W × D.** W is along X (cold inlet side ↔ enclosure). D is along Y, from the wall plane to the front of the solenoid.

| Shower | Rigid unit (element housing bottom → solenoid coil top) | Including the L6-30R | Including the element cord's sideways bend |
|---|---|---|---|
| H × W × D | 23.42 × 7.24 × 7.80 | 26.98 × 7.24 × 7.80 | 29.03 × 7.24 × 7.80 |

Above the top cap's outer face (z 18.62) there is only the 3" clamp lip (+0.05), the cutoff (top +0.61, z 19.23) and the upright solenoid coil (top +1.97, z 20.59). The L6-30R's bottom is 6.39" below the bottom cap's outer face.

**Sink, 12", HORIZONTAL: L × H × D.** L is along the wall (X), H is vertical, and D is from the wall plane out into the room.

| Sink | Rigid unit (enclosure end → far-cap cutoff) | Including the element cord loop and the hanging DT06-6S plug |
|---|---|---|
| L × H × D | 19.98 × **4.41** × 8.53 | 23.06 × **4.41** × 9.53 |

The height runs from z −2.26 to +2.15. The tube with its 3" clamp rings (Ø4.30 ASSUMED) is 4.30 of that; only the solenoid goes outside it (body bottom −2.26, coil top +2.07). The cord loop and the DT plug are flexible, so their extra length and depth is an install choice.

Control box: stack depth 22.6 mm behind the plate face, leaving 50.6 mm free in the B114R. The electronics footprint is 40 × 61.4 mm in a 51 × 99 mm cavity.

## Fit findings (rev C, 2026-12-24)

**Solenoid coil orientation (both variants):** U.S. Solid's product page for the USS2-00069 says to "install it horizontally with the coil facing vertically upward. Avoid vertical or backward coil orientation." So the flow is horizontal and the coil stands up in both units.

**Shower (vertical), side outlet:**
- The hot outlet is a radial side coupling 1.25" below the top ferrule face, at 90° (front). It feeds a 1-1/8" close nipple and then the solenoid.
- The top cap is plain (machining only), with the cutoff at its centre, 0.79" from the clamp lip.
- Outlet coupling ↔ 3" top clamp 0.41"; solenoid ↔ top clamp 0.33". No clashes.

**Sink (horizontal), new layout:**
- **Element:** the ferrule bore is offset **0.55" below** the cap centre. The geometric maximum is 0.685", but the outside fillet (3/32" max) sets the limit. Its toe lands at r 1.394", 0.056" inside the 3" clamp lip (r 1.45, ASSUMED). The inside flush bead is 0.10" inside the 3" gasket ID.
  - The 1.5" element clamp is axially clear of the 3" clamp (0.61"), and its ear points straight up (top z +1.90).
  - The element loop plane is vertical: the lower leg sits 0.31" above the tube bottom, in the cold makeup layer.
- **Ports:** all three are offset couplings with horizontal axes, perpendicular to the wall and pointing at the room. Positions are from the element-end ferrule face:
  - cold inlet 1.69", 0.75" below the axis;
  - sensor 5.50", 0.55" below (element height);
  - hot outlet 10.75" (1.25" from the far face), 0.75" above.
- **Trade-offs:**
  - A 6 o'clock inlet or a 12 o'clock outlet puts the coupling and its fitting below or above the clamp rings. That adds about 2" each (a 12 o'clock outlet plus elbow reaches ≈ +4.0" above the axis, against +2.15 now).
  - The cost of the offset outlet is air. Its bore top is 0.37" below the crown, so up to ≈98 mL of air (≈8% of the tank) can sit along the top. It is ≈24 mL when first filled and compressed, and grows as heating releases dissolved air. Anything beyond that leaves with bursts as sputter.
  - The sensor sits 0.5" short of mid-length, which leaves 0.67" between its thermowell head and the solenoid outlet fitting.
- **Solenoid train:** outlet coupling → street elbow down → street elbow back along the tube (−X) → close nipple → solenoid. The solenoid lies in front of the tube with its coil up and its outlet facing the element end.
- **Thermowell:** the sensor coupling face is 2.85" out, so the fixed 2" thermowell stops 0.16" in front of the element legs (0.28" to the modelled legs).
- **Cutoff:** on the far cap, 0.75" above centre, with the hole line horizontal. The geometric maximum is 0.98"; it is held lower so the disc stays wetted below the air layer. It is 0.25" from the clamp.
- **Electronics:** the same Hammond 1554J2GY with the same gland drilling, hung **lid-down** in front of the element stack from an HDPE hanger (top plate, two arms over the element housing, wall plate). It stays 0.50" off the 1.5" clamp ring and 0.41" off the element-end 3" clamp.
  - The element cord leaves the L6-30R straight along the axis and makes one horizontal U-turn (R 1.98") into the +10 mm M20 gland. That adds no height, and the loop gives the unplug slack. The power cord uses the −24 mm M20.
  - The DT06-6S pigtail leaves the front wall.
- **Mount:** two wall clamps at 3.60" and 8.10" from the element-end face, between the ports. The optional 1/2" foam sleeve fits inside the clamp-ring height, with collars at the three ports and a far-cap pad cut around the cutoff (reset button exposed).
- **Hand:** seen from the room, the element end is on the RIGHT. A left-hand install needs a mirrored spool (W4).
- **Shower unchanged:** the vertical code path is untouched. The 18" build's info and all 51 parts (labels, volumes, bounding boxes) diff identical to the pre-change build.

## Fit findings (rev B, 2026-12-24)

- **Enclosure: Hammond 1554J2GY** (160 × 90 × 60 mm, panel 1554JPL 147 × 76), down from the 1554H2GY (180 × 120). With the DT06-2S and TVM111A gone, there are 6 wall penetrations:
  - two M20 cord glands on the bottom wall, at v −24 / +10 mm;
  - the M16 DT06-6S pigtail gland on the front (+Y) side wall, 30 mm up;
  - the cutoff (M16), solenoid (M12) and NTC (M12) glands on the top wall.
- **Why not smaller:** the 90 mm bottom wall can't take a third gland (2 × M20 + M16 hexes = 77 mm in an 84 mm inside width). The 1554F (120 × 90, panel 109 × 79) would be about 82% filled by the PSU, relay and WAGOs, leaving no wiring room.
- **Closest internal gaps:** relay ↔ NTC gland locknut 0.185", PSU ↔ cutoff gland 0.157", 120 V ground WAGO ↔ control gland 0.222", relay ↔ PSU 0.256". No clashes in either variant.
- **Mounting:** the enclosure is centred on the tank (0.63" off the wall plane). The backing plate, saddles and worm clamps are unchanged, and the box spans z 3.5–9.8".
- **Cutoff bracket vs. 3" clamp lip** (unchanged from rev A): the bracket is filed to an r 1.42" arc, leaving 0.030" to the lip and 0.066" to the outlet weld. Measure the real clamp lip ID, coupling OD and weld before drilling. The two #6-32 blind holes are now in the model (#36 × 0.18" deep, ≥ 0.07" floor).
- **The L6-30R can't be inside the enclosure** (unchanged). It twists onto the element blades below the bottom cap, with a 14/3 cord that U-bends up into an M20 gland.
- (rev B) Height was over the wiki's 22–24" estimate. Rev C: the shower is 26.98" to the bottom of the L6-30R (29.03" with the cord bend). The sink is now horizontal, 4.41" tall.
- **Control box rev B:**
  - Two Adafruit 5648 boards side by side at the bottom of the protoboard rear (1.6 mm apart). The XIAO and buck are side by side at the top, and a 6 mm strip between them carries the NTC divider, the 10 kΩ gate pull-downs, the trigger RC and the Adafruit 2138 2-pin terminal (J4).
  - The board standoffs moved to (±15.4, 9.5) mm (M2, clear of the OLED and the insert strap) and (±12, −28) mm, so their screw heads land on free board.
  - No clashes; the stack depth is unchanged.
- **Solenoid driver:** the AO3406 die covers the 1.67 A (3.6 A at 25 °C, 2.9 A at 70 °C), but Adafruit's board rating is 1.5 A continuous / 3 A peak. That is acceptable for 3–15 s bursts; bench-check its temperature at 1.67 A for 15 s.

## Weld drawings (weld/, rev C)

| Sheet | Part | Key dimensions |
|---|---|---|
| JS2-W1 | Shower bottom cap + 1.5" TC ferrule | Bore Ø1.505 +.005/−.000, concentric to the 3" flange OD within 0.010 TIR. Ferrule end flush with the inside face; ferrule flange face 0.876 below the outer face. WELD-1 inside, flush, full penetration; WELD-2 outside fillet ≤ 1/8. |
| JS2-W2 | Shower top cap: MACHINING ONLY | 2 × #6-32 blind at the centre, 0.937 apart; #36 × 0.18 deep, 0.15 min full thread, ≥ 0.07 floor. |
| JS2-W3 | 18" spool + 3 radial half couplings | From the bottom ferrule face: inlet 1.69, sensor 8.44, hot outlet 16.75 (±1/32). Clocking (CCW from the top, 0° = enclosure): inlet 180°, sensor and outlet 90° (front). Ø0.62 radial wall holes; coupling face 2.375 from the axis. |
| JS2-W4 | 12" sink spool + 3 OFFSET couplings | From the element-end ferrule face: inlet 1.69 / sensor 5.50 / outlet 10.75 (±1/32). All axes horizontal and perpendicular to the wall, offset from the tube axis by −0.75 / −0.55 / +0.75. They pierce the OD at 120.0° / 111.5° / 60.0° from UP (150.0° / 158.5° / 150.0° from the wall side). Faces 2.375 / 2.850 / 2.375 from the axis. Ø0.62 hole through the front wall along each coupling axis. Blanks cut from 1.88" class-3000 full couplings (OD 1.12); saddle sides 0.89/1.64, 1.35/1.84, 0.89/1.64. |
| JS2-W5 | Sink element-end cap + 1.5" ferrule, OFFSET bore | Bore Ø1.505 +.005/−.000 centred 0.550 ±0.005 below the cap centre (datum: the 3" flange OD); 0.147 thinnest ligament to the flat-face edge. WELD-1 inside flush; WELD-2 outside 3/32 fillet MAX. Scribe a DOWN mark. |
| JS2-W6 | Sink far-end cap: MACHINING ONLY | 2 × #6-32 blind, hole line horizontal, 0.750 ±0.010 above centre, 0.937 apart; same drill/tap/floor as W2. Scribe an UP mark. |

General notes and title block on every sheet (rev C, 2026-12-24): 316/316L, TIG with ER316L, argon back-purge of wetted welds, full penetration with a smooth interior and no spatter, passivate, protect the ferrule sealing faces, 70 psi water leak test, quantities per variant.

## Assumed (unverified) dimensions

Every assumed value is tagged `ASSUMED` in the source. Summary:
- Tri-clamp: flange lip thickness 0.14", gasket 0.06", 3" clamp ring OD 4.30" and ear reach 2.90", 1.5" clamp ring OD 2.60" × 0.50".
- 1/2" half coupling OD 1.10" × 0.875" long, NPT makeup 0.53", hex nipple hex 7/8" × 0.5".
- Element: sheath Ø0.315", leg spacing 0.84", flange 0.14", blade housing Ø1.50" × 1.75".
- Thermowell: thread 0.75", hex 7/8" × 0.40", head Ø0.50" × 0.30".
- Cutoff: bracket 0.04" thick, body 0.45" high, reset button Ø0.20" × 0.12", QC tab reach 0.30".
- Solenoid: 2.96" port-to-port, 4.33" body + coil (vertical), body block 1.60" × 1.75", port centreline at mid body height. This sets the sink height (4.41").
- Sink: street elbow hub OD 1.06" (the centre-to-end 1.12"/1.62" are the vendor's); hanger arms 0.75" × 0.75"; element cord bend ≥ 4 × OD; element leg plane (the real element is a "partial foldback", so check its cross-section against the thermowell before welding the sensor coupling); 3" clamp lip r 1.45" (sets the 0.55" ferrule offset).
- Enclosure wall 3 mm, panel bosses 6 mm, WAGO 221-415 width 29.7 mm, cable gland dimensions, 14/3 SJOOW OD 0.45", DT pigtail OD 0.25".
- Weld sheets: compressed 3" gasket 0.06" (sets the 1.69 / 8.44 heights from the spool face), 3" clamp 0.65" wide × Ø4.30, 1.5" clamp 0.50" wide, TC flange lip 0.14", coupling OD 1.10" × 0.875" projection; the spool's factory ferrule weld position is unknown.
- Control box: Adafruit 2138 axis order (9 mm taken as height).
- Mounts: wall clamp band 0.75" × 1/16" + 1/16" EPDM, worm band 0.50" × 0.035", saddle blocks 1.0" high, backing plate 0.25" thick, wall plane 2.40" behind the tank axis.
- Control box: plate rim depth 0.25", insert strap form, box wall 3 mm, boss Ø7, OLED PCB thickness and glass 1.4 mm, OLED vertical hole spacing, button body 3.5 mm and stem 6.5 × 3.8 mm, XIAO height 3.5 mm on 6.5 mm headers, Adafruit 4739 size 17.8 × 15.2 × 4.5 mm.
