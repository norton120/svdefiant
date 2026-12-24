# Jimmy Shower V2 — session handoff (2026-12-24)

**Spec (authoritative):** wiki page `Jimmy-Shower-V2`
**Files:** this dir, branch `jimmy-shower-v2-cad`, PR #143 (not merged)
**Writable clone:** /data/workspace/repos/sv · **CAD env:** `source /data/workspace/cad/env.sh`, then `bash model/build_all.sh`

## State
- Rev C models, schematics, BOM and weld sheets are done (`weld/jimmy_shower_v2_weld_drawings.pdf`, 6 sheets).
- **Shower:** vertical 18" spool, ~27" tall with the element plug.
- **Sink:** horizontal 12" spool, 4.41" H × 20" L × 8.5" D.

## Next
1. Measure the real parts, then update the model and weld sheets. Assumed values to replace:
   - 3" clamp lip radius 1.45" and ring diameter 4.30". The sink end-cap weld has only 0.056" margin.
   - Half-coupling OD.
   - Element base height (assumed 1.75").
2. Get a welding quote.
3. Pick the sink foot switch.
4. Write the ESPHome firmware: display UI, thermostat, 10-minute idle heat-off, 15 s valve cap, sensor-fault heat-off.
5. Design the shower control box (box #1 is the sink version). Ask the owner where it mounts.
6. Price wire and fasteners. Write the `calcs/` sizing script.

## Working with this owner
- Be brief.
- Push back with numbers.
- Design for normal operation and realistic failures only.
- Ask, don't list open items.
- Design to the install envelope.

Background jobs that edit this repo must be chained (each waits for the last). Keep every tool output under 1 MB: no full-size PNG reads.
