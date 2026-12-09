#!/usr/bin/env bash
set -u
echo "=== GATE M1 MOSS BATCH 2 (4 parallel) ==="
PIDS=()
bash /mnt/d/GameDev/game_dev/tools/v9/moss_m1/run_m1_seam_moss_02_stepped_mortar_l.sh &
PIDS+=($!)
bash /mnt/d/GameDev/game_dev/tools/v9/moss_m1/run_m1_seam_moss_03_vertical_crack_seam.sh &
PIDS+=($!)
bash /mnt/d/GameDev/game_dev/tools/v9/moss_m1/run_m1_surface_colony_01_velvet_archipelago.sh &
PIDS+=($!)
bash /mnt/d/GameDev/game_dev/tools/v9/moss_m1/run_m1_surface_colony_02_aged_ring_patina.sh &
PIDS+=($!)
FAIL=0
for pid in "${PIDS[@]}"; do wait "$pid" || FAIL=$((FAIL+1)); done
echo "=== GATE M1 MOSS BATCH 2 DONE (failures=$FAIL) ==="
exit $FAIL
