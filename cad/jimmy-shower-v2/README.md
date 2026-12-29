# Jimmy Shower V2 — CAD

CAD source and exports for V2 of the Jimmy Shower water heater.
Design notes and requirements: https://github.com/norton120/svdefiant/wiki/Jimmy-Shower-V2

Not yet published on the site.

## Layout

- `model/` — build123d (Python) source; the model is generated from these scripts
- `out/` — exported STEP (open in FreeCAD), PNG renders and per-layer STL files
- `calcs/` — sizing calculations (not started)
- `weld/` — weld and machining sheets (SVG per sheet + combined PDF), generated from the model by `weld/weld_drawings.py`
- `schematics/` — plumbing and wiring diagrams (SVG, generated from Python/schemdraw source)
- `bom.md` — bill of materials (draft)

## Files

| File | What it is |
|---|---|
| `model/tank_unit.py` | Parametric tank unit, rev E: one stock spool per tank (`SHOWER_LEN` / `SINK_LEN`) with radial 1/2" couplings welded on, between bought cap reducers. `build(18)` = shower, VERTICAL; `build(12)` = sink, HORIZONTAL. Both use the identical enclosure and gland drilling. Layers: shell, ports, internals, safety, valve, electronics, mount, insulation (toggle `insulation=False`). Prints the key heights, the envelope, the parts outside the height limit, a solid-on-solid clash check and the closest clearances. |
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
| `weld/weld_drawings.py` → `weld/JS2-W1…W4_*.svg`, `weld/jimmy_shower_v2_weld_drawings.pdf` | Rev F sheets (2026-12-29, after the welder's review: forged couplings, 0.12" fillet from outside only, saddle fit-up <= .010", 2° alignment, tapped-hole depth measured to the drill point, ferrule-weld rule, pressure note): W1 shower 18" spool + 3 radial couplings, W2 shower top cap (drill/tap only), W3 sink 12" spool + 2 radial couplings, W4 sink element-end cap (bought eccentric; drill/tap only). |
| `schematics/plumbing.py` → `plumbing.svg` (`plumbing.png` preview) | Supply → side inlet → tank → side outlet → solenoid → spigot / rain head; expansion path back to the accumulator. Drawn for the vertical shower, with a sink-horizontal variant note. |

Build: `source /data/workspace/cad/env.sh && bash model/build_all.sh` (build123d 0.15, schemdraw 0.23).

## Envelope (inches, rev E)

**Shower, VERTICAL: H × W × D.** W is along X (cold inlet side ↔ enclosure). D is along Y, from the wall plane to the front of the solenoid.

| Shower | Rigid unit (element housing bottom → solenoid coil top) | Including the L6-30R | Including the element cord's bend |
|---|---|---|---|
| H × W × D | 23.67 × 7.24 × 7.80 | 27.23 × 7.24 × 7.80 | 29.28 × 7.24 × 7.80 |

Rev C was 23.42 / 26.98 / 29.03 tall. The bought cap reducer puts the element 0.25" lower.

**Sink, HORIZONTAL: L × H × D.** L is along the wall (X), H is vertical, D is from the wall plane out into the room.

| Sink | Rigid unit (enclosure end → solenoid) | Including the element cord loop and the hanging DT06-6S plug |
|---|---|---|
| L × H × D | **24.40** × **4.56** × 9.53 | 27.48 × 4.56 × 9.53 |

Rev C was 19.98 (23.06) × 4.41 × 9.53. The extra length is the hot-outlet train beyond the far cap. Only the solenoid leaves the Ø4.30 clamp-ring band: z −2.41 to +1.92.

## Fit findings (rev E, 2026-12-24): stock parts + simple welds

**History:**
- Rev D removed all welding with factory "port spools" (short spool sections with a ½" port already on). Their delivery was ~Feb 21–23.
- Rev E keeps rev D's bought caps but goes back to one stock spool per tank, with ordinary radial ½" half couplings welded on.
- There is still no welding on any cap.

**Shower:** concentric cap reducer (bought) | 18" spool | plain top cap + cutoff.
- Couplings are rev C's: inlet 1.69 (−X), sensor 8.19 and hot outlet 16.75 (front), all from the bottom face.
- Sensor 0.69" above the element tip.
- Outlet coupling ↔ top clamp 0.41". Solenoid ↔ top clamp 0.33". Cutoff ↔ clamp lip 0.79".
- Enclosure back at z 3.5, as in rev C.

**Sink:** eccentric cap with its port DOWN (element) + cutoff | 12" spool | eccentric cap with its port UP (hot outlet).
- Couplings at 1.69 (30° below horizontal) and 5.50 (horizontal), both radial, toward the room.
- **Hot outlet:** the far eccentric cap → 1.5" TC × ½" FNPT adapter → street elbow down → street elbow toward the room → close nipple → solenoid (axis toward the room, coil up).
  - A radial port facing the room would sit at mid-height, and ≈35% of the cross-section would fill with air above it. Facing up, it adds ≈2" of height.
  - The high outlet traps ≈25 mL of air (bore top 1.29" above the axis), against ≈98 mL in rev C.
- **Cutoff:** on the element-end cap, 0.75" above centre, above the low 1.5" port. It is 0.25" from the 3" clamp and 0.30" from the 1.5" clamp.
- **Element:** loop plane horizontal (legs side by side). The radial thermowell reaches the tube centre and passes 0.32" above the legs.
- **Wall clamps:** rev C positions, 3.60 and 8.10 from the element-end face.
- **Enclosure and hanger:** unchanged.
- **Hand:** the element end is on the RIGHT seen from the room. A left-hand install needs a mirrored W3.

## Fit findings (rev B, 2026-12-24)

- **Enclosure: Hammond 1554J2GY** (160 × 90 × 60 mm, panel 1554JPL 147 × 76), down from the 1554H2GY (180 × 120). With the DT06-2S and TVM111A gone, there are 6 wall penetrations:
  - two M20 cord glands on the bottom wall, at v −24 / +10 mm;
  - the M16 DT06-6S pigtail gland on the front (+Y) side wall, 30 mm up;
  - the cutoff (M16), solenoid (M12) and NTC (M12) glands on the top wall.
- **Why not smaller:** the 90 mm bottom wall can't take a third gland (2 × M20 + M16 hexes = 77 mm in an 84 mm inside width). The 1554F (120 × 90, panel 109 × 79) would be about 82% filled by the PSU, relay and WAGOs, leaving no wiring room.
- **Closest internal gaps:** relay ↔ NTC gland locknut 0.185", PSU ↔ cutoff gland 0.157", 120 V ground WAGO ↔ control gland 0.222", relay ↔ PSU 0.256". No clashes in either variant.
- **Mounting:** the enclosure is centred on the tank (0.63" off the wall plane), on a backing plate, two saddles and two worm clamps. Rev E: the box spans z 3.5–9.8" (as rev C).
- (rev A/B only, superseded) The cutoff bracket had to be filed to clear the clamp lip. Since rev C the cutoff sits alone on a cap, 0.79" (shower) / 0.25" (sink) from the clamp.
- **The L6-30R can't be inside the enclosure** (unchanged). It twists onto the element blades below the bottom cap, with a 14/3 cord that U-bends up into an M20 gland.
- (rev B) Height was over the wiki's 22–24" estimate. Rev E: the shower is 27.23" to the bottom of the L6-30R (29.28" with the cord bend). The sink is horizontal, 4.56" tall.
- **Control box rev B:**
  - Two Adafruit 5648 boards side by side at the bottom of the protoboard rear (1.6 mm apart). The XIAO and buck are side by side at the top, and a 6 mm strip between them carries the NTC divider, the 10 kΩ gate pull-downs, the trigger RC and the Adafruit 2138 2-pin terminal (J4).
  - The board standoffs moved to (±15.4, 9.5) mm (M2, clear of the OLED and the insert strap) and (±12, −28) mm, so their screw heads land on free board.
  - No clashes; the stack depth is unchanged.
- **Solenoid driver:** the AO3406 die covers the 1.67 A (3.6 A at 25 °C, 2.9 A at 70 °C), but Adafruit's board rating is 1.5 A continuous / 3 A peak. That is acceptable for 3–15 s bursts; bench-check its temperature at 1.67 A for 15 s.

## Assumed (unverified) dimensions

Every assumed value is tagged `ASSUMED` in the source. Summary:
- Tri-clamp: flange lip thickness 0.14", gasket 0.06", 3" clamp ring OD 4.30" and ear reach 2.90", 1.5" clamp ring OD 2.60" × 0.50".
- 1/2" half coupling (forged class 3000, rev F) OD 1.10" × 0.945" long, 0.84" above the tube crest once saddle-cut (face 2.34" from the axis), wall hole 0.62", NPT makeup 0.53".
- Cap reducers: 3" face → 1.5" face 1.375" (Brewers Hardware OAL; the eccentric one is assumed the same), eccentric offset 0.60" (not published; geometric max 0.685"), cap face 0.25" thick (for the #6-32 holes).
- Outlet adapter body Ø1.25" (overall length 1.625" is the vendor's).
- Element: sheath Ø0.315", leg spacing 0.84", flange 0.14", blade housing Ø1.50" × 1.75".
- Thermowell: thread 0.75", hex 7/8" × 0.40", head Ø0.50" × 0.30".
- Cutoff: bracket 0.04" thick, body 0.45" high, reset button Ø0.20" × 0.12", QC tab reach 0.30".
- Solenoid: 2.96" port-to-port, 4.33" body + coil (vertical), body block 1.60" × 1.75", port centreline at mid body height. This sets the sink height (4.41").
- Sink: street elbow hub OD 1.06" (the centre-to-end 1.12"/1.62" are the vendor's); hanger arms 0.75" × 0.75"; element cord bend ≥ 4 × OD; element leg plane (the real element is a "partial foldback": check that the thermowell clears it, or turn the element).
- Enclosure wall 3 mm, panel bosses 6 mm, WAGO 221-415 width 29.7 mm, cable gland dimensions, 14/3 SJOOW OD 0.45", DT pigtail OD 0.25".
- Control box: Adafruit 2138 axis order (9 mm taken as height).
- Mounts: wall clamp band 0.75" × 1/16" + 1/16" EPDM, worm band 0.50" × 0.035", saddle blocks 1.0" high, backing plate 0.25" thick, wall plane 2.40" behind the tank axis.
- Control box: plate rim depth 0.25", insert strap form, box wall 3 mm, boss Ø7, OLED PCB thickness and glass 1.4 mm, OLED vertical hole spacing, button body 3.5 mm and stem 6.5 × 3.8 mm, XIAO height 3.5 mm on 6.5 mm headers, Adafruit 4739 size 17.8 × 15.2 × 4.5 mm.
