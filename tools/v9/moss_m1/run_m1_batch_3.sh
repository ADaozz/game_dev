#!/usr/bin/env bash
set -u
echo "=== GATE M1 MOSS BATCH 3 (4 parallel) ==="
PIDS=()
bash /mnt/d/GameDev/game_dev/tools/v9/moss_m1/run_m1_surface_colony_03_seepage_fan.sh &
PIDS+=($!)
bash /mnt/d/GameDev/game_dev/tools/v9/moss_m1/run_m1_wall_base_moss_01_capillary_rise.sh &
PIDS+=($!)
bash /mnt/d/GameDev/game_dev/tools/v9/moss_m1/run_m1_wall_base_moss_02_mortar_climb.sh &
PIDS+=($!)
bash /mnt/d/GameDev/game_dev/tools/v9/moss_m1/run_m1_wall_base_moss_03_sparse_damp_apron.sh &
PIDS+=($!)
FAIL=0
for pid in "${PIDS[@]}"; do wait "$pid" || FAIL=$((FAIL+1)); done
echo "=== GATE M1 MOSS BATCH 3 DONE (failures=$FAIL) ==="
exit $FAIL
