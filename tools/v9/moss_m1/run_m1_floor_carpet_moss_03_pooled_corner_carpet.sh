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
if [ -s "assets/environment/cathedral_v9/moss_m1/raw_masters/floor_carpet_moss_03_pooled_corner_carpet_raw.png" ]; then echo "[M1] SKIP existing floor_carpet_moss_03_pooled_corner_carpet"; exit 0; fi
echo "[M1] >>> Generating floor_carpet_moss_03_pooled_corner_carpet via local WSL Codex CLI (gpt-5.6-sol + image_gen transparent RGBA)..."
codex exec -m gpt-5.6-sol -s workspace-write --add-dir "$HOME/.codex/generated_images" \
  -i "assets/characters_and_weapons/combat_benchmark_01/gate_a2/character_native/128px/knight_body_128px_4x.png" \
  -i "assets/environment/cathedral_v9/raw_masters/v9_wall_cand_a_warm_ash_ashlar_raw.png" \
  -i "assets/environment/cathedral_v9/concepts/v9_a_dir_b_decayed_liturgical_beauty_raw.png" \
  -i "game/assets/textures/cathedral_v6/v6_moss_01_clump_large_rgba.png" \
  --json \
  -o "assets/environment/cathedral_v9/moss_m1/generation_logs/floor_carpet_moss_03_pooled_corner_carpet_last_msg.txt" \
  - < "assets/environment/cathedral_v9/moss_m1/prompts/floor_carpet_moss_03_pooled_corner_carpet.md" \
  > "assets/environment/cathedral_v9/moss_m1/generation_logs/floor_carpet_moss_03_pooled_corner_carpet.jsonl" \
  2> "assets/environment/cathedral_v9/moss_m1/generation_logs/floor_carpet_moss_03_pooled_corner_carpet_stderr.log"
EC=$?
echo "[M1] <<< floor_carpet_moss_03_pooled_corner_carpet exit=$EC file=$(ls -lh "assets/environment/cathedral_v9/moss_m1/raw_masters/floor_carpet_moss_03_pooled_corner_carpet_raw.png" 2>&1 || echo MISSING)"
exit $EC
