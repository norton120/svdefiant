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
| `model/tank_unit.py` | Parametric tank unit. One parameter: spool length (`18` = shower, `12` = sink). Both variants have the identical enclosure (rev B: no trigger connector, no air switch). Layers: shell, ports, internals, safety, valve, electronics, mount, insulation (toggle `insulation=False`). Prints the envelope, a solid-vs-solid clash check and key clearances. |
| `model/control_box.py` | Control box #1: Decora plate + cut insert, OLED, 3 buttons, protoboard stack (XIAO, buck, two 5648 drivers, trigger terminal + RC), Carlon B114R box. Prints a clash and fit report. |
| `model/render_views.py` | Orthographic iso / front / side / plan PNG renderer for the per-layer STLs (`--skip=`, `--box=` clip, `--wallbox` views). |
| `model/build_all.sh` | Rebuilds every model, render and schematic. Run from this directory. |
| `out/tank_unit_shower_18in.step`, `out/tank_unit_sink_12in.step` | Assemblies with named parts grouped by layer. |
| `out/tank_unit_{shower_18in,sink_12in}.png` | 4-view renders without insulation. |
| `out/tank_unit_{shower_18in,sink_12in}_insulated.png` | The same, with the foam layer. |
| `out/detail_top_cap_shower.png` | Top cap close-up: outlet, cutoff, solenoid. |
| `out/control_box.step`, `out/control_box.png`, `out/control_box_internals.png` | Control box assembly and renders. |
| `out/stl/*.stl` | Per-layer meshes used by the renderer. |
| `schematics/wiring.py` → `wiring.svg` (`wiring.png` preview) | 120 V, 12 V, DT 6-pin pinout, box-driven solenoid, trigger input, control box internals, firmware rules. |
| `weld/weld_drawings.py` → `weld/JS2-W1…W4_*.svg`, `weld/jimmy_shower_v2_weld_drawings.pdf` | Dimensioned weld sheets for the welder: W1 bottom cap + ferrule, W2 top cap + coupling + tapped holes, W3 18" spool, W4 12" spool. |
| `schematics/plumbing.py` → `plumbing.svg` (`plumbing.png` preview) | Supply → side inlet → tank → top outlet → solenoid → spigot / rain head; expansion path back to the accumulator. |

Build: `source /data/workspace/cad/env.sh && bash model/build_all.sh` (build123d 0.15, schemdraw 0.23).

## Envelope (H × W × D, inches)

W is along X (solenoid coil ↔ enclosure lid). D is along Y, from the wall plane to the front of the hanging DT06-6S plug.

| Variant | Rigid unit (cap ferrule + element housing to solenoid top) | Including the L6-30R | Including the element cord U-bend |
|---|---|---|---|
| Shower, 18" | 26.0 × 8.39 × 5.92 | 29.6 × 8.39 × 5.92 | 32.1 × 8.39 × 5.92 |
| Sink, 12" | 20.0 × 8.39 × 5.92 | 23.6 × 8.39 × 5.92 | 26.1 × 8.39 × 5.92 |

Rev B changed only D (5.70 → 5.92). The 90 mm enclosure is narrower, but the control pigtail now leaves the front wall, so the plug, not the thermowell head (y 3.30), sets the front face (y 3.52). The pigtail is flexible, so this is an install choice.

Control box: stack depth 22.6 mm behind the plate face, leaving 50.6 mm free in the B114R. The electronics footprint is 40 × 61.4 mm in a 51 × 99 mm cavity.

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
- **Height is still over the wiki's 22–24" estimate:** shower 29.6" to the bottom of the L6-30R plus ~2.5" for the cord bend; sink 23.6" plus 2.5".
- **Control box rev B:**
  - Two Adafruit 5648 boards side by side at the bottom of the protoboard rear (1.6 mm apart). The XIAO and buck are side by side at the top, and a 6 mm strip between them carries the NTC divider, the 10 kΩ gate pull-downs, the trigger RC and the Adafruit 2138 2-pin terminal (J4).
  - The board standoffs moved to (±15.4, 9.5) mm (M2, clear of the OLED and the insert strap) and (±12, −28) mm, so their screw heads land on free board.
  - No clashes; the stack depth is unchanged.
- **Solenoid driver:** the AO3406 die covers the 1.67 A (3.6 A at 25 °C, 2.9 A at 70 °C), but Adafruit's board rating is 1.5 A continuous / 3 A peak. That is acceptable for 3–15 s bursts; bench-check its temperature at 1.67 A for 15 s.

## Weld drawings (weld/)

| Sheet | Part | Key dimensions |
|---|---|---|
| JS2-W1 | Bottom cap + 1.5" TC ferrule | Bore Ø1.505 +.005/−.000, concentric to the 3" flange OD within 0.010 TIR. Ferrule end flush with the inside face; ferrule flange face 0.876 below the outer face. WELD-1 inside, flush, full penetration; WELD-2 outside fillet ≤ 1/8. |
| JS2-W2 | Top cap + centre 1/2" coupling + 2 × #6-32 | Ø0.62 thru; coupling (OD 1.10, 0.875 long, ASSUMED) centred within 0.015, fillet ≤ 0.12 (WELD-3). Holes at X ±0.469 (0.937 apart), Y +1.080; #36 × 0.18 deep, 0.15 min full thread, ≥ 0.07 floor. |
| JS2-W3 / W4 | 18" / 12" spool + inlet and sensor couplings | From the bottom ferrule face: inlet centre 1.69, sensor centre 8.44 (±1/32). Clocking CCW from the top, 0° = enclosure: sensor 90° (front, 180° from the wall), inlet 180° (90° from the wall). Ø0.62 radial wall holes; coupling face 2.375 from the axis. Inlet coupling edge 1.14 from the ferrule face, 0.845 from the clamp. |

General notes on every sheet: 316/316L, TIG with ER316L, argon back-purge of wetted welds, full penetration with a smooth interior and no spatter, passivate, protect the ferrule sealing faces, 70 psi water leak test, quantities per variant.

## Assumed (unverified) dimensions

Every assumed value is tagged `ASSUMED` in the source. Summary:
- Tri-clamp: flange lip thickness 0.14", gasket 0.06", 3" clamp ring OD 4.30" and ear reach 2.90", 1.5" clamp ring OD 2.60" × 0.50".
- 1/2" half coupling OD 1.10" × 0.875" long, NPT makeup 0.53", hex nipple hex 7/8" × 0.5".
- Element: sheath Ø0.315", leg spacing 0.84", flange 0.14", blade housing Ø1.50" × 1.75".
- Thermowell: thread 0.75", hex 7/8" × 0.40", head Ø0.50" × 0.30".
- Cutoff: bracket 0.04" thick, body 0.45" high, reset button Ø0.20" × 0.12", QC tab reach 0.30".
- Solenoid orientation: 2.96" port-to-port, 4.33" body + coil, body block 1.60" × 1.75".
- Enclosure wall 3 mm, panel bosses 6 mm, WAGO 221-415 width 29.7 mm, cable gland dimensions, 14/3 SJOOW OD 0.45", DT pigtail OD 0.25".
- Weld sheets: compressed 3" gasket 0.06" (sets the 1.69 / 8.44 heights from the spool face), 3" clamp 0.65" wide × Ø4.30, 1.5" clamp 0.50" wide, TC flange lip 0.14", coupling OD 1.10" × 0.875" projection; the spool's factory ferrule weld position is unknown.
- Control box: Adafruit 2138 axis order (9 mm taken as height).
- Mounts: wall clamp band 0.75" × 1/16" + 1/16" EPDM, worm band 0.50" × 0.035", saddle blocks 1.0" high, backing plate 0.25" thick, wall plane 2.40" behind the tank axis.
- Control box: plate rim depth 0.25", insert strap form, box wall 3 mm, boss Ø7, OLED PCB thickness and glass 1.4 mm, OLED vertical hole spacing, button body 3.5 mm and stem 6.5 × 3.8 mm, XIAO height 3.5 mm on 6.5 mm headers, Adafruit 4739 size 17.8 × 15.2 × 4.5 mm.
