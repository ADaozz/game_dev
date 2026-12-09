#!/usr/bin/env bash
set -u
echo "=== V9-P BATCH 1 (4 parallel) ==="
PIDS=()
bash /mnt/d/GameDev/game_dev/tools/v9/run_v9_p_v9_wall_cand_a_warm_ash_ashlar.sh &
PIDS+=($!)
bash /mnt/d/GameDev/game_dev/tools/v9/run_v9_p_v9_wall_cand_b_cool_slate_ashlar.sh &
PIDS+=($!)
bash /mnt/d/GameDev/game_dev/tools/v9/run_v9_p_v9_column_shaft_cand_a_calm_ashlar_drum.sh &
PIDS+=($!)
bash /mnt/d/GameDev/game_dev/tools/v9/run_v9_p_v9_column_shaft_cand_b_weathered_monolith.sh &
PIDS+=($!)
FAIL=0
for pid in "${PIDS[@]}"; do wait "$pid" || FAIL=$((FAIL+1)); done
echo "=== V9-P BATCH 1 DONE (failures=$FAIL) ==="
exit $FAIL
