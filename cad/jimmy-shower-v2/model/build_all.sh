#!/usr/bin/env bash
# Rebuild every model, export, render and schematic. Run from cad/jimmy-shower-v2/.
set -euo pipefail
source /data/workspace/cad/env.sh
PY=${CADPY:-python3}
mkdir -p out/stl
for L in 18 12; do $PY model/tank_unit.py $L; done
$PY model/control_box.py
for v in shower_18in sink_12in; do
  $PY model/render_views.py out/tank_unit_${v}.png out/stl/tank_unit_${v}_*.stl --skip=insulation
  $PY model/render_views.py out/tank_unit_${v}_insulated.png out/stl/tank_unit_${v}_*.stl
done
$PY model/render_views.py out/detail_top_cap_shower.png out/stl/tank_unit_shower_18in_*.stl --box=-4,4,-3,6,15.5,21.5 --skip=insulation
$PY model/render_views.py out/control_box.png out/stl/control_box_*.stl --wallbox
$PY model/render_views.py out/control_box_internals.png out/stl/control_box_*.stl --wallbox --skip=box,plate
$PY schematics/wiring.py
$PY schematics/plumbing.py
$PY weld/weld_drawings.py
