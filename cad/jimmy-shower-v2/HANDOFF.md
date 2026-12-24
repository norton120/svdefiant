# Jimmy Shower V2 — session handoff (2026-12-24, rev D)

**Spec (authoritative):** wiki page `Jimmy-Shower-V2`
**Files:** this dir, branch `jimmy-shower-v2-cad`, PR #143 (not merged)
**Writable clone:** /data/workspace/repos/sv · **CAD env:** `source /data/workspace/cad/env.sh`, then `bash model/build_all.sh`

## State
- **Rev D: no welding.** Both tanks are built only from bought tri-clamp parts. Each joint is a 3" clamp + gasket. The only shop work left is two #6-32 holes for the cutoff. The weld sheets are deleted.
- 304 is accepted for the tank parts.
- **Shower:** stock concentric cap reducer, then port spool / 4" / port spool / 6" / port spool, then a plain cap with the cutoff. 27.6" tall including the plug; 6 joints.
- **Sink:** stock eccentric cap (port DOWN, element) + cutoff, then port spool / port spool / 6", then the same eccentric cap (port UP = hot outlet), elbows and the solenoid. 24.0" L × 4.56" H rigid; 4 joints.
- The model, renders, BOM (bom.md §1 and §3) and plumbing schematic are all updated. No clashes.

## Next
1. When parts arrive, check the assumed values against them: the port spool's port position and projection, the eccentric cap's offset and depth, the cap face thickness, and the element base height. The numbers are generous, so these are checks, not risks.
2. Pick the sink foot switch.
3. Write the ESPHome firmware: display UI, thermostat, 10-minute idle heat-off, 15 s valve cap, sensor-fault heat-off.
4. Design the shower control box (box #1 is the sink version). Ask the owner where it mounts.
5. Price the wire, fasteners and the sink outlet adapter. Write the `calcs/` sizing script.

## Working with this owner
- Be brief and plain. Explain any part name or trade term.
- Push back with numbers.
- Design for normal operation and realistic failures only.
- Ask, don't list open items.
- Design to the install envelope.
- Prefer stock parts and generous margins over precision work.

Background jobs that edit this repo must be chained (each waits for the last). Research jobs need a hard tool-call limit and must save notes as they go. Keep every tool output under 1 MB: no full-size PNG reads.
