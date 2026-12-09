#!/usr/bin/env bash
set -u
echo "=== GATE M1 MOSS BATCH 5 (4 parallel) ==="
PIDS=()
bash /mnt/d/GameDev/game_dev/tools/v9/moss_m1/run_m1_plinth_moss_02_base_groove_pocket.sh &
PIDS+=($!)
bash /mnt/d/GameDev/game_dev/tools/v9/moss_m1/run_m1_plinth_moss_03_aged_collar_ring.sh &
PIDS+=($!)
bash /mnt/d/GameDev/game_dev/tools/v9/moss_m1/run_m1_floor_carpet_moss_01_flagstone_web.sh &
PIDS+=($!)
bash /mnt/d/GameDev/game_dev/tools/v9/moss_m1/run_m1_floor_carpet_moss_02_damp_margin_mat.sh &
PIDS+=($!)
FAIL=0
for pid in "${PIDS[@]}"; do wait "$pid" || FAIL=$((FAIL+1)); done
echo "=== GATE M1 MOSS BATCH 5 DONE (failures=$FAIL) ==="
exit $FAIL
