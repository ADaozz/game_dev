#!/usr/bin/env bash
set -u
export PATH="/home/neo/.nvm/versions/node/v26.13.1/bin:$PATH"
if [ -z "${https_proxy:-}" ]; then
  _wsl_host_ip="$(ip route show 2>/dev/null | awk '/default/ {print $3; exit}')"
  if [ -n "$_wsl_host_ip" ]; then
    export http_proxy="http://${_wsl_host_ip}:12450"
    export https_proxy="http://${_wsl_host_ip}:12450"
    export all_proxy="http://${_wsl_host_ip}:12450"
    export HTTP_PROXY="$http_proxy"
    export HTTPS_PROXY="$https_proxy"
    export ALL_PROXY="$all_proxy"
    export no_proxy="localhost,127.0.0.1,::1"
    export NO_PROXY="$no_proxy"
  fi
fi
mkdir -p "$HOME/.codex/generated_images"
cd /mnt/d/GameDev/game_dev
if [ -s "assets/environment/cathedral_v9/raw_masters/v9_floor_combat_cand_b_ash_basalt_slabs_raw.png" ]; then echo "[V9-P] SKIP existing v9_floor_combat_cand_b_ash_basalt_slabs"; exit 0; fi
echo "[V9-P] >>> Generating v9_floor_combat_cand_b_ash_basalt_slabs via local WSL Codex CLI (gpt-5.6-sol + image_gen)..."
codex exec -m gpt-5.6-sol -s workspace-write --add-dir "$HOME/.codex/generated_images" \
  -i "assets/characters_and_weapons/combat_benchmark_01/gate_a2/character_native/128px/knight_body_128px_4x.png" \
  -i "assets/characters_and_weapons/combat_benchmark_01/gate_a3/character_combat_128px/knight_combat_body_128px_4x.png" \
  -i "assets/environment/cathedral_v9/references/user_target_hd2d_cathedral_ref.jpg" \
  -i "assets/environment/cathedral_v9/concepts/v9_a_dir_b_decayed_liturgical_beauty_raw.png" \
  --json \
  -o "assets/environment/cathedral_v9/generation_logs/materials/v9_floor_combat_cand_b_ash_basalt_slabs_last_msg.txt" \
  - < "assets/environment/cathedral_v9/prompts/materials/v9_floor_combat_cand_b_ash_basalt_slabs.md" \
  > "assets/environment/cathedral_v9/generation_logs/materials/v9_floor_combat_cand_b_ash_basalt_slabs.jsonl" \
  2> "assets/environment/cathedral_v9/generation_logs/materials/v9_floor_combat_cand_b_ash_basalt_slabs_stderr.log"
EC=$?
echo "[V9-P] <<< v9_floor_combat_cand_b_ash_basalt_slabs exit=$EC file=$(ls -lh "assets/environment/cathedral_v9/raw_masters/v9_floor_combat_cand_b_ash_basalt_slabs_raw.png" 2>&1 || echo MISSING)"
exit $EC
