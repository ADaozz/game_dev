#!/usr/bin/env bash
set -u
echo "=== V9-P BATCH 3 (4 parallel) ==="
PIDS=()
bash /mnt/d/GameDev/game_dev/tools/v9/run_v9_p_v9_floor_border_cand_a_carved_stone_trim.sh &
PIDS+=($!)
bash /mnt/d/GameDev/game_dev/tools/v9/run_v9_p_v9_floor_border_cand_b_astrolabe_inlay.sh &
PIDS+=($!)
bash /mnt/d/GameDev/game_dev/tools/v9/run_v9_p_v9_altar_mensa_cand_a_honed_sacred_limestone.sh &
PIDS+=($!)
bash /mnt/d/GameDev/game_dev/tools/v9/run_v9_p_v9_altar_mensa_cand_b_ivory_ash_slab.sh &
PIDS+=($!)
FAIL=0
for pid in "${PIDS[@]}"; do wait "$pid" || FAIL=$((FAIL+1)); done
echo "=== V9-P BATCH 3 DONE (failures=$FAIL) ==="
exit $FAIL
