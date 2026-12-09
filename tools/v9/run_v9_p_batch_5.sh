#!/usr/bin/env bash
set -u
echo "=== V9-P BATCH 5 (4 parallel) ==="
PIDS=()
bash /mnt/d/GameDev/game_dev/tools/v9/run_v9_p_v9_banner_cloth_cand_a_oxblood_suneye.sh &
PIDS+=($!)
bash /mnt/d/GameDev/game_dev/tools/v9/run_v9_p_v9_banner_cloth_cand_b_burgundy_eclipse.sh &
PIDS+=($!)
bash /mnt/d/GameDev/game_dev/tools/v9/run_v9_p_v9_stained_glass_cand_a_suneye_oracle.sh &
PIDS+=($!)
bash /mnt/d/GameDev/game_dev/tools/v9/run_v9_p_v9_stained_glass_cand_b_celestial_lancet.sh &
PIDS+=($!)
FAIL=0
for pid in "${PIDS[@]}"; do wait "$pid" || FAIL=$((FAIL+1)); done
echo "=== V9-P BATCH 5 DONE (failures=$FAIL) ==="
exit $FAIL
