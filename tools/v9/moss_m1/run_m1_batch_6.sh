#!/usr/bin/env bash
set -u
echo "=== GATE M1 MOSS BATCH 6 (1 parallel) ==="
PIDS=()
bash /mnt/d/GameDev/game_dev/tools/v9/moss_m1/run_m1_floor_carpet_moss_03_pooled_corner_carpet.sh &
PIDS+=($!)
FAIL=0
for pid in "${PIDS[@]}"; do wait "$pid" || FAIL=$((FAIL+1)); done
echo "=== GATE M1 MOSS BATCH 6 DONE (failures=$FAIL) ==="
exit $FAIL
