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
echo "[V8-E1.1] CODEX=$(which codex) VER=$(codex --version) PROXY=${https_proxy:-none}"

if [ -f "assets/environment/cathedral_v8/art_masters/e1_1/e1_1_column_cand_a_bold_clusters_raw.png" ] && [ "${FORCE_REGEN:-0}" != "1" ]; then
  echo "[V8-E1.1] SKIP existing assets/environment/cathedral_v8/art_masters/e1_1/e1_1_column_cand_a_bold_clusters_raw.png"
else
  echo "[V8-E1.1] >>> Generating e1_1_column_cand_a_bold_clusters via local WSL Codex CLI (gpt-5.6-sol + built-in image_gen)..."
  codex exec -m gpt-5.6-sol -s workspace-write --add-dir "$HOME/.codex/generated_images" \
    -i "assets/characters_and_weapons/combat_benchmark_01/gate_a2/character_native/128px/knight_body_128px_4x.png" \
    -i "assets/characters_and_weapons/combat_benchmark_01/gate_a3/character_combat_128px/knight_combat_body_128px_4x.png" \
    -i "assets/environment/cathedral_v8/references/ot2_ref_06_columns_bronze_cobble_foliage.jpg" \
    -i "assets/environment/cathedral_v8/art_masters/e1_column_cand_b_bold_sedimentary_pier_raw.png" \
    --json \
    -o "assets/environment/cathedral_v8/generation_logs/e1_1/e1_1_column_cand_a_bold_clusters_last_msg.txt" \
    - < "assets/environment/cathedral_v8/prompts/e1_1/e1_1_column_cand_a_bold_clusters.md" \
    > "assets/environment/cathedral_v8/generation_logs/e1_1/e1_1_column_cand_a_bold_clusters.jsonl" \
    2> "assets/environment/cathedral_v8/generation_logs/e1_1/e1_1_column_cand_a_bold_clusters_stderr.log"
  EC=$?
  echo "[V8-E1.1] <<< e1_1_column_cand_a_bold_clusters exit=$EC file=$(ls -lh "assets/environment/cathedral_v8/art_masters/e1_1/e1_1_column_cand_a_bold_clusters_raw.png" 2>&1 || echo MISSING)"
fi

if [ -f "assets/environment/cathedral_v8/art_masters/e1_1/e1_1_column_cand_b_refined_craft_raw.png" ] && [ "${FORCE_REGEN:-0}" != "1" ]; then
  echo "[V8-E1.1] SKIP existing assets/environment/cathedral_v8/art_masters/e1_1/e1_1_column_cand_b_refined_craft_raw.png"
else
  echo "[V8-E1.1] >>> Generating e1_1_column_cand_b_refined_craft via local WSL Codex CLI (gpt-5.6-sol + built-in image_gen)..."
  codex exec -m gpt-5.6-sol -s workspace-write --add-dir "$HOME/.codex/generated_images" \
    -i "assets/characters_and_weapons/combat_benchmark_01/gate_a2/character_native/128px/knight_body_128px_4x.png" \
    -i "assets/characters_and_weapons/combat_benchmark_01/gate_a3/character_combat_128px/knight_combat_body_128px_4x.png" \
    -i "assets/environment/cathedral_v8/references/ot2_ref_02_flamechurch_sanctuary_altar.jpg" \
    -i "assets/environment/cathedral_v8/art_masters/e1_column_cand_a_chiseled_monolith_raw.png" \
    --json \
    -o "assets/environment/cathedral_v8/generation_logs/e1_1/e1_1_column_cand_b_refined_craft_last_msg.txt" \
    - < "assets/environment/cathedral_v8/prompts/e1_1/e1_1_column_cand_b_refined_craft.md" \
    > "assets/environment/cathedral_v8/generation_logs/e1_1/e1_1_column_cand_b_refined_craft.jsonl" \
    2> "assets/environment/cathedral_v8/generation_logs/e1_1/e1_1_column_cand_b_refined_craft_stderr.log"
  EC=$?
  echo "[V8-E1.1] <<< e1_1_column_cand_b_refined_craft exit=$EC file=$(ls -lh "assets/environment/cathedral_v8/art_masters/e1_1/e1_1_column_cand_b_refined_craft_raw.png" 2>&1 || echo MISSING)"
fi

if [ -f "assets/environment/cathedral_v8/art_masters/e1_1/e1_1_altar_honed_cand_a_bold_clusters_raw.png" ] && [ "${FORCE_REGEN:-0}" != "1" ]; then
  echo "[V8-E1.1] SKIP existing assets/environment/cathedral_v8/art_masters/e1_1/e1_1_altar_honed_cand_a_bold_clusters_raw.png"
else
  echo "[V8-E1.1] >>> Generating e1_1_altar_honed_cand_a_bold_clusters via local WSL Codex CLI (gpt-5.6-sol + built-in image_gen)..."
  codex exec -m gpt-5.6-sol -s workspace-write --add-dir "$HOME/.codex/generated_images" \
    -i "assets/characters_and_weapons/combat_benchmark_01/gate_a2/character_native/128px/knight_body_128px_4x.png" \
    -i "assets/characters_and_weapons/combat_benchmark_01/gate_a3/character_combat_128px/knight_combat_body_128px_4x.png" \
    -i "assets/environment/cathedral_v8/references/ot2_ref_02_flamechurch_sanctuary_altar.jpg" \
    -i "assets/environment/cathedral_v8/art_masters/e1_altar_cand_a_honed_calcite_raw.png" \
    --json \
    -o "assets/environment/cathedral_v8/generation_logs/e1_1/e1_1_altar_honed_cand_a_bold_clusters_last_msg.txt" \
    - < "assets/environment/cathedral_v8/prompts/e1_1/e1_1_altar_honed_cand_a_bold_clusters.md" \
    > "assets/environment/cathedral_v8/generation_logs/e1_1/e1_1_altar_honed_cand_a_bold_clusters.jsonl" \
    2> "assets/environment/cathedral_v8/generation_logs/e1_1/e1_1_altar_honed_cand_a_bold_clusters_stderr.log"
  EC=$?
  echo "[V8-E1.1] <<< e1_1_altar_honed_cand_a_bold_clusters exit=$EC file=$(ls -lh "assets/environment/cathedral_v8/art_masters/e1_1/e1_1_altar_honed_cand_a_bold_clusters_raw.png" 2>&1 || echo MISSING)"
fi

if [ -f "assets/environment/cathedral_v8/art_masters/e1_1/e1_1_altar_honed_cand_b_refined_craft_raw.png" ] && [ "${FORCE_REGEN:-0}" != "1" ]; then
  echo "[V8-E1.1] SKIP existing assets/environment/cathedral_v8/art_masters/e1_1/e1_1_altar_honed_cand_b_refined_craft_raw.png"
else
  echo "[V8-E1.1] >>> Generating e1_1_altar_honed_cand_b_refined_craft via local WSL Codex CLI (gpt-5.6-sol + built-in image_gen)..."
  codex exec -m gpt-5.6-sol -s workspace-write --add-dir "$HOME/.codex/generated_images" \
    -i "assets/characters_and_weapons/combat_benchmark_01/gate_a2/character_native/128px/knight_body_128px_4x.png" \
    -i "assets/characters_and_weapons/combat_benchmark_01/gate_a3/character_combat_128px/knight_combat_body_128px_4x.png" \
    -i "assets/environment/cathedral_v8/references/ot2_ref_01_flamechurch_chapel_interior.jpg" \
    -i "assets/environment/cathedral_v8/art_masters/e1_altar_cand_a_honed_calcite_raw.png" \
    --json \
    -o "assets/environment/cathedral_v8/generation_logs/e1_1/e1_1_altar_honed_cand_b_refined_craft_last_msg.txt" \
    - < "assets/environment/cathedral_v8/prompts/e1_1/e1_1_altar_honed_cand_b_refined_craft.md" \
    > "assets/environment/cathedral_v8/generation_logs/e1_1/e1_1_altar_honed_cand_b_refined_craft.jsonl" \
    2> "assets/environment/cathedral_v8/generation_logs/e1_1/e1_1_altar_honed_cand_b_refined_craft_stderr.log"
  EC=$?
  echo "[V8-E1.1] <<< e1_1_altar_honed_cand_b_refined_craft exit=$EC file=$(ls -lh "assets/environment/cathedral_v8/art_masters/e1_1/e1_1_altar_honed_cand_b_refined_craft_raw.png" 2>&1 || echo MISSING)"
fi

if [ -f "assets/environment/cathedral_v8/art_masters/e1_1/e1_1_altar_carved_cand_a_bold_clusters_raw.png" ] && [ "${FORCE_REGEN:-0}" != "1" ]; then
  echo "[V8-E1.1] SKIP existing assets/environment/cathedral_v8/art_masters/e1_1/e1_1_altar_carved_cand_a_bold_clusters_raw.png"
else
  echo "[V8-E1.1] >>> Generating e1_1_altar_carved_cand_a_bold_clusters via local WSL Codex CLI (gpt-5.6-sol + built-in image_gen)..."
  codex exec -m gpt-5.6-sol -s workspace-write --add-dir "$HOME/.codex/generated_images" \
    -i "assets/characters_and_weapons/combat_benchmark_01/gate_a2/character_native/128px/knight_body_128px_4x.png" \
    -i "assets/characters_and_weapons/combat_benchmark_01/gate_a3/character_combat_128px/knight_combat_body_128px_4x.png" \
    -i "assets/environment/cathedral_v8/references/ot2_ref_02_flamechurch_sanctuary_altar.jpg" \
    -i "assets/environment/cathedral_v8/art_masters/e1_altar_cand_b_aged_carved_patina_raw.png" \
    --json \
    -o "assets/environment/cathedral_v8/generation_logs/e1_1/e1_1_altar_carved_cand_a_bold_clusters_last_msg.txt" \
    - < "assets/environment/cathedral_v8/prompts/e1_1/e1_1_altar_carved_cand_a_bold_clusters.md" \
    > "assets/environment/cathedral_v8/generation_logs/e1_1/e1_1_altar_carved_cand_a_bold_clusters.jsonl" \
    2> "assets/environment/cathedral_v8/generation_logs/e1_1/e1_1_altar_carved_cand_a_bold_clusters_stderr.log"
  EC=$?
  echo "[V8-E1.1] <<< e1_1_altar_carved_cand_a_bold_clusters exit=$EC file=$(ls -lh "assets/environment/cathedral_v8/art_masters/e1_1/e1_1_altar_carved_cand_a_bold_clusters_raw.png" 2>&1 || echo MISSING)"
fi

if [ -f "assets/environment/cathedral_v8/art_masters/e1_1/e1_1_altar_carved_cand_b_refined_craft_raw.png" ] && [ "${FORCE_REGEN:-0}" != "1" ]; then
  echo "[V8-E1.1] SKIP existing assets/environment/cathedral_v8/art_masters/e1_1/e1_1_altar_carved_cand_b_refined_craft_raw.png"
else
  echo "[V8-E1.1] >>> Generating e1_1_altar_carved_cand_b_refined_craft via local WSL Codex CLI (gpt-5.6-sol + built-in image_gen)..."
  codex exec -m gpt-5.6-sol -s workspace-write --add-dir "$HOME/.codex/generated_images" \
    -i "assets/characters_and_weapons/combat_benchmark_01/gate_a2/character_native/128px/knight_body_128px_4x.png" \
    -i "assets/characters_and_weapons/combat_benchmark_01/gate_a3/character_combat_128px/knight_combat_body_128px_4x.png" \
    -i "assets/environment/cathedral_v8/references/ot2_ref_01_flamechurch_chapel_interior.jpg" \
    -i "assets/environment/cathedral_v8/art_masters/e1_altar_cand_b_aged_carved_patina_raw.png" \
    --json \
    -o "assets/environment/cathedral_v8/generation_logs/e1_1/e1_1_altar_carved_cand_b_refined_craft_last_msg.txt" \
    - < "assets/environment/cathedral_v8/prompts/e1_1/e1_1_altar_carved_cand_b_refined_craft.md" \
    > "assets/environment/cathedral_v8/generation_logs/e1_1/e1_1_altar_carved_cand_b_refined_craft.jsonl" \
    2> "assets/environment/cathedral_v8/generation_logs/e1_1/e1_1_altar_carved_cand_b_refined_craft_stderr.log"
  EC=$?
  echo "[V8-E1.1] <<< e1_1_altar_carved_cand_b_refined_craft exit=$EC file=$(ls -lh "assets/environment/cathedral_v8/art_masters/e1_1/e1_1_altar_carved_cand_b_refined_craft_raw.png" 2>&1 || echo MISSING)"
fi

