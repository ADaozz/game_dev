#!/usr/bin/env bash
set -u
echo "=== V9-P BATCH 4 (4 parallel) ==="
PIDS=()
bash /mnt/d/GameDev/game_dev/tools/v9/run_v9_p_v9_altar_relief_cand_a_gothic_arcade_sun.sh &
PIDS+=($!)
bash /mnt/d/GameDev/game_dev/tools/v9/run_v9_p_v9_altar_relief_cand_b_eclipse_sanctuary.sh &
PIDS+=($!)
bash /mnt/d/GameDev/game_dev/tools/v9/run_v9_p_v9_metal_bronze_cand_a_antique_armillary.sh &
PIDS+=($!)
bash /mnt/d/GameDev/game_dev/tools/v9/run_v9_p_v9_metal_bronze_cand_b_patinated_brass_iron.sh &
PIDS+=($!)
FAIL=0
for pid in "${PIDS[@]}"; do wait "$pid" || FAIL=$((FAIL+1)); done
echo "=== V9-P BATCH 4 DONE (failures=$FAIL) ==="
exit $FAIL
