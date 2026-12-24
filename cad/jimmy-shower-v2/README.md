# Jimmy Shower V2 — CAD

CAD source and exports for V2 of the Jimmy Shower water heater.
Design notes and requirements: https://github.com/norton120/svdefiant/wiki/Jimmy-Shower-V2

Not yet published on the site.

## Layout

- `model/` — build123d (Python) source; the model is generated from these scripts
- `out/` — exported STEP (open in FreeCAD), PNG renders and per-layer STL files
- `calcs/` — sizing calculations (not started)
- `schematics/` — plumbing and wiring diagrams (SVG, generated from Python/schemdraw source)
- `bom.md` — bill of materials (draft)

## Files

| File | What it is |
|---|---|
| `model/tank_unit.py` | Parametric tank unit. One parameter: spool length (`18` = shower, `12` = sink; the TVM111A air switch is added when the spool is 15" or longer). Layers: shell, ports, internals, safety, valve, electronics, mount, insulation (toggle `insulation=False`). Prints the envelope, a solid-vs-solid clash check and key clearances. |
| `model/control_box.py` | Control box #1: Decora plate + cut insert, OLED, 3 buttons, protoboard stack, Carlon B114R box. Prints a clash and fit report. |
| `model/render_views.py` | Orthographic iso / front / side / plan PNG renderer for the per-layer STLs (`--skip=`, `--box=` clip, `--wallbox` views). |
| `model/build_all.sh` | Rebuilds every model, render and schematic. Run from this directory. |
| `out/tank_unit_shower_18in.step`, `out/tank_unit_sink_12in.step` | Assemblies with named parts grouped by layer. |
| `out/tank_unit_{shower_18in,sink_12in}.png` | 4-view renders without insulation. |
| `out/tank_unit_{shower_18in,sink_12in}_insulated.png` | The same, with the foam layer. |
| `out/detail_top_cap_shower.png` | Top cap close-up: outlet, cutoff, solenoid. |
| `out/control_box.step`, `out/control_box.png`, `out/control_box_internals.png` | Control box assembly and renders. |
| `out/stl/*.stl` | Per-layer meshes used by the renderer. |
| `schematics/wiring.py` → `wiring.svg` (`wiring.png` preview) | 120 V, 12 V, connector pinouts, control box internals. |
| `schematics/plumbing.py` → `plumbing.svg` (`plumbing.png` preview) | Supply → side inlet → tank → top outlet → solenoid → spigot / rain head; expansion path back to the accumulator. |

Build: `source /data/workspace/cad/env.sh && bash model/build_all.sh` (build123d 0.15, schemdraw 0.23).

## Envelope (H × W × D, inches)

W is along X (solenoid coil ↔ enclosure lid). D is along Y, from the wall plane to the thermowell head.

| Variant | Rigid unit (cap ferrule + element housing to solenoid top) | Including the L6-30R | Including the element cord U-bend |
|---|---|---|---|
| Shower, 18" | 26.0 × 8.39 × 5.70 | 29.6 × 8.39 × 5.70 | 32.1 × 8.39 × 5.70 |
| Sink, 12" | 20.0 × 8.39 × 5.70 | 23.6 × 8.39 × 5.70 | 26.1 × 8.39 × 5.70 |

## Fit findings (first drawings, 2026-12-24)

- **Cutoff bracket vs. 3" clamp lip.** The Senasys 432 bracket laid as a chord at r 1.08" has its rounded ends at r 1.507". That overlaps the clamp lip at the bom's r 1.45". Modelled fix: file the bracket's outer edge to an r 1.42" arc, which takes off at most 0.087" at the ends and leaves the #6 holes intact. That leaves 0.030" to the lip and 0.066" to the outlet weld. **Measure the real clamp lip ID and the coupling OD and weld before drilling.**
- **The L6-30R can't be inside the enclosure.** It has to twist onto the element blades below the bottom cap. It's modelled there, with a 14/3 cord that U-bends up into an M20 gland on the enclosure.
- **The DT06 plugs have no panel-mount flange.** They're modelled as 2" pigtails through M16 glands.
- **Height is over the wiki's 22–24" estimate.** The shower unit is 29.6" to the bottom of the L6-30R, plus about 2.5" for the cord bend. The sink unit is 23.6" plus 2.5".
- **Enclosure.** It is a Hammond 1554H2GY (180 × 120 × 60 mm, IP66). The smaller 1554J (160 × 90) holds the parts but not the 8 wall penetrations. It mounts on a custom HDPE backing plate and two saddle blocks held by 3" worm clamps, which gives a 1.0" standoff from the tube. The bottom sits 3.5" above the bottom cap, so it is out of the drip path.

## Assumed (unverified) dimensions

Every assumed value is tagged `ASSUMED` in the source. Summary:
- Tri-clamp: flange lip thickness 0.14", gasket 0.06", 3" clamp ring OD 4.30" and ear reach 2.90", 1.5" clamp ring OD 2.60" × 0.50".
- 1/2" half coupling OD 1.10" × 0.875" long, NPT makeup 0.53", hex nipple hex 7/8" × 0.5".
- Element: sheath Ø0.315", leg spacing 0.84", flange 0.14", blade housing Ø1.50" × 1.75".
- Thermowell: thread 0.75", hex 7/8" × 0.40", head Ø0.50" × 0.30".
- Cutoff: bracket 0.04" thick, body 0.45" high, reset button Ø0.20" × 0.12", QC tab reach 0.30".
- Solenoid orientation: 2.96" port-to-port, 4.33" body + coil, body block 1.60" × 1.75".
- Enclosure wall 3 mm, panel bosses 6 mm, WAGO 221-415 width 29.7 mm, TVM111A body 38 × 28 × 25 mm, cable gland dimensions, 14/3 SJOOW OD 0.45", DT pigtail OD 0.25".
- Mounts: wall clamp band 0.75" × 1/16" + 1/16" EPDM, worm band 0.50" × 0.035", saddle blocks 1.0" high, backing plate 0.25" thick, wall plane 2.40" behind the tank axis.
- Control box: plate rim depth 0.25", insert strap form, box wall 3 mm, boss Ø7, OLED PCB thickness and glass 1.4 mm, OLED vertical hole spacing, button body 3.5 mm and stem 6.5 × 3.8 mm, XIAO height 3.5 mm on 6.5 mm headers, Adafruit 4739 size 17.8 × 15.2 × 4.5 mm.
