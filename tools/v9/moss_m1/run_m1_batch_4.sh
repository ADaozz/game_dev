#!/usr/bin/env bash
set -u
echo "=== GATE M1 MOSS BATCH 4 (4 parallel) ==="
PIDS=()
bash /mnt/d/GameDev/game_dev/tools/v9/moss_m1/run_m1_corner_moss_01_inner_vertical_l.sh &
PIDS+=($!)
bash /mnt/d/GameDev/game_dev/tools/v9/moss_m1/run_m1_corner_moss_02_recess_vertical_spine.sh &
PIDS+=($!)
bash /mnt/d/GameDev/game_dev/tools/v9/moss_m1/run_m1_corner_moss_03_upper_sill_angle.sh &
PIDS+=($!)
bash /mnt/d/GameDev/game_dev/tools/v9/moss_m1/run_m1_plinth_moss_01_stepped_chamfer.sh &
PIDS+=($!)
FAIL=0
for pid in "${PIDS[@]}"; do wait "$pid" || FAIL=$((FAIL+1)); done
echo "=== GATE M1 MOSS BATCH 4 DONE (failures=$FAIL) ==="
exit $FAIL
