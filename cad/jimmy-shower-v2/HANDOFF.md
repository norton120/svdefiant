# Jimmy Shower V2 — session handoff (2026-12-24, rev E)

**Spec (authoritative):** wiki page `Jimmy-Shower-V2`
**Files:** this dir, branch `jimmy-shower-v2-cad`, PR #143 (not merged)
**Writable clone:** /data/workspace/repos/sv · **CAD env:** `source /data/workspace/cad/env.sh`, then `bash model/build_all.sh`

## State
- **Rev E:** each tank is one stock spool between bought cap reducers, with ordinary radial ½" couplings welded on: 3 on the shower, 2 on the sink. No cap is welded.
  - Rev D's no-weld port spools were dropped: delivery around Feb 21–23.
- 304 is accepted for the tank parts.
- Weld/machining sheets: `weld/jimmy_shower_v2_weld_drawings.pdf`.
  - W1: shower spool, 3 couplings.
  - W2: shower top cap, drill/tap only.
  - W3: sink spool, 2 couplings.
  - W4: sink element-end cap, drill/tap only.
- **Shower:** 27.2" tall including the plug.
- **Sink:** 24.4" L × 4.56" H (owner accepted the length, 2026-12-24). The hot outlet is the far eccentric cap clocked UP.
- The model, BOM, README and plumbing schematic are updated. No clashes.

## Next
1. When parts arrive, check the assumed values against them: the half coupling OD/length, the eccentric cap's offset and depth, the cap face thickness, and the element base height. The numbers are generous, so these are checks, not risks.
2. Get a welding quote for W1–W4.
3. Pick the sink foot switch.
4. Write the ESPHome firmware: display UI, thermostat, 10-minute idle heat-off, 15 s valve cap, sensor-fault heat-off.
5. Design the shower control box (box #1 is the sink version). Ask the owner where it mounts.
6. Price the wire, fasteners and the sink outlet adapter. Write the `calcs/` sizing script.

## Working with this owner
- Be brief and plain. Explain any part name or trade term.
- Push back with numbers.
- Design for normal operation and realistic failures only.
- Ask, don't list open items.
- Design to the install envelope.
- Prefer stock parts and generous margins over precision work.

Background jobs that edit this repo must be chained (each waits for the last). Research jobs need a hard tool-call limit and must save notes as they go. Keep every tool output under 1 MB: no full-size PNG reads.
