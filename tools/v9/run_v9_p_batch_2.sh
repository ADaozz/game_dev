#!/usr/bin/env bash
set -u
echo "=== V9-P BATCH 2 (4 parallel) ==="
PIDS=()
bash /mnt/d/GameDev/game_dev/tools/v9/run_v9_p_v9_arch_trim_cand_a_gothic_foliate.sh &
PIDS+=($!)
bash /mnt/d/GameDev/game_dev/tools/v9/run_v9_p_v9_arch_trim_cand_b_occult_chamfer.sh &
PIDS+=($!)
bash /mnt/d/GameDev/game_dev/tools/v9/run_v9_p_v9_floor_combat_cand_a_dark_slate_flags.sh &
PIDS+=($!)
bash /mnt/d/GameDev/game_dev/tools/v9/run_v9_p_v9_floor_combat_cand_b_ash_basalt_slabs.sh &
PIDS+=($!)
FAIL=0
for pid in "${PIDS[@]}"; do wait "$pid" || FAIL=$((FAIL+1)); done
echo "=== V9-P BATCH 2 DONE (failures=$FAIL) ==="
exit $FAIL
