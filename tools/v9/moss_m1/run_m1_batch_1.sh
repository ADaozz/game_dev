#!/usr/bin/env bash
set -u
echo "=== GATE M1 MOSS BATCH 1 (4 parallel) ==="
PIDS=()
bash /mnt/d/GameDev/game_dev/tools/v9/moss_m1/run_m1_micro_moss_01_fissure_specks.sh &
PIDS+=($!)
bash /mnt/d/GameDev/game_dev/tools/v9/moss_m1/run_m1_micro_moss_02_mortar_pockets.sh &
PIDS+=($!)
bash /mnt/d/GameDev/game_dev/tools/v9/moss_m1/run_m1_micro_moss_03_weathered_spores.sh &
PIDS+=($!)
bash /mnt/d/GameDev/game_dev/tools/v9/moss_m1/run_m1_seam_moss_01_broken_horizontal.sh &
PIDS+=($!)
FAIL=0
for pid in "${PIDS[@]}"; do wait "$pid" || FAIL=$((FAIL+1)); done
echo "=== GATE M1 MOSS BATCH 1 DONE (failures=$FAIL) ==="
exit $FAIL
