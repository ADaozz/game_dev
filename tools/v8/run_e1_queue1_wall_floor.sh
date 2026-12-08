#!/usr/bin/env bash
set -u
export PATH="/home/neo/.nvm/versions/node/v26.13.1/bin:$PATH"
mkdir -p "$HOME/.codex/generated_images"
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$REPO_ROOT"
echo "[V8-E1] CODEX=$(which codex) VER=$(codex --version) PROXY=${https_proxy:-none}"

if [ -f "assets/environment/cathedral_v8/art_masters/e1_wall_cand_b_quiet_dressed_raw.png" ]; then
  echo "[V8-E1] SKIP existing assets/environment/cathedral_v8/art_masters/e1_wall_cand_b_quiet_dressed_raw.png"
else
  echo "[V8-E1] >>> Generating e1_wall_cand_b_quiet_dressed via local WSL Codex CLI (gpt-5.6-sol + built-in image_gen)..."
  codex exec -m gpt-5.6-sol -s workspace-write --add-dir "$HOME/.codex/generated_images" \
    -i "assets/environment/cathedral_v8/references/ot2_ref_05_undercroft_masonry_flagstones.jpg" --json \
    -o "assets/environment/cathedral_v8/generation_logs/e1_wall_cand_b_quiet_dressed_last_msg.txt" \
    - < "assets/environment/cathedral_v8/prompts/e1_wall_cand_b_quiet_dressed.md" \
    > "assets/environment/cathedral_v8/generation_logs/e1_wall_cand_b_quiet_dressed.jsonl" \
    2> "assets/environment/cathedral_v8/generation_logs/e1_wall_cand_b_quiet_dressed_stderr.log"
  EC=$?
  echo "[V8-E1] <<< e1_wall_cand_b_quiet_dressed exit=$EC file=$(ls -lh "assets/environment/cathedral_v8/art_masters/e1_wall_cand_b_quiet_dressed_raw.png" 2>&1 || echo MISSING)"
fi

if [ -f "assets/environment/cathedral_v8/art_masters/e1_wall_cand_c_monumental_2x_strata_raw.png" ]; then
  echo "[V8-E1] SKIP existing assets/environment/cathedral_v8/art_masters/e1_wall_cand_c_monumental_2x_strata_raw.png"
else
  echo "[V8-E1] >>> Generating e1_wall_cand_c_monumental_2x_strata via local WSL Codex CLI (gpt-5.6-sol + built-in image_gen)..."
  codex exec -m gpt-5.6-sol -s workspace-write --add-dir "$HOME/.codex/generated_images" \
    -i "assets/environment/cathedral_v8/references/ot2_ref_02_flamechurch_sanctuary_altar.jpg" --json \
    -o "assets/environment/cathedral_v8/generation_logs/e1_wall_cand_c_monumental_2x_strata_last_msg.txt" \
    - < "assets/environment/cathedral_v8/prompts/e1_wall_cand_c_monumental_2x_strata.md" \
    > "assets/environment/cathedral_v8/generation_logs/e1_wall_cand_c_monumental_2x_strata.jsonl" \
    2> "assets/environment/cathedral_v8/generation_logs/e1_wall_cand_c_monumental_2x_strata_stderr.log"
  EC=$?
  echo "[V8-E1] <<< e1_wall_cand_c_monumental_2x_strata exit=$EC file=$(ls -lh "assets/environment/cathedral_v8/art_masters/e1_wall_cand_c_monumental_2x_strata_raw.png" 2>&1 || echo MISSING)"
fi

if [ -f "assets/environment/cathedral_v8/art_masters/e1_floor_cand_a_combat_flagstones_raw.png" ]; then
  echo "[V8-E1] SKIP existing assets/environment/cathedral_v8/art_masters/e1_floor_cand_a_combat_flagstones_raw.png"
else
  echo "[V8-E1] >>> Generating e1_floor_cand_a_combat_flagstones via local WSL Codex CLI (gpt-5.6-sol + built-in image_gen)..."
  codex exec -m gpt-5.6-sol -s workspace-write --add-dir "$HOME/.codex/generated_images" \
    -i "assets/environment/cathedral_v8/references/ot2_ref_02_flamechurch_sanctuary_altar.jpg" --json \
    -o "assets/environment/cathedral_v8/generation_logs/e1_floor_cand_a_combat_flagstones_last_msg.txt" \
    - < "assets/environment/cathedral_v8/prompts/e1_floor_cand_a_combat_flagstones.md" \
    > "assets/environment/cathedral_v8/generation_logs/e1_floor_cand_a_combat_flagstones.jsonl" \
    2> "assets/environment/cathedral_v8/generation_logs/e1_floor_cand_a_combat_flagstones_stderr.log"
  EC=$?
  echo "[V8-E1] <<< e1_floor_cand_a_combat_flagstones exit=$EC file=$(ls -lh "assets/environment/cathedral_v8/art_masters/e1_floor_cand_a_combat_flagstones_raw.png" 2>&1 || echo MISSING)"
fi

if [ -f "assets/environment/cathedral_v8/art_masters/e1_floor_cand_b_ceremonial_border_raw.png" ]; then
  echo "[V8-E1] SKIP existing assets/environment/cathedral_v8/art_masters/e1_floor_cand_b_ceremonial_border_raw.png"
else
  echo "[V8-E1] >>> Generating e1_floor_cand_b_ceremonial_border via local WSL Codex CLI (gpt-5.6-sol + built-in image_gen)..."
  codex exec -m gpt-5.6-sol -s workspace-write --add-dir "$HOME/.codex/generated_images" \
    -i "assets/environment/cathedral_v8/references/ot2_ref_01_flamechurch_chapel_interior.jpg" --json \
    -o "assets/environment/cathedral_v8/generation_logs/e1_floor_cand_b_ceremonial_border_last_msg.txt" \
    - < "assets/environment/cathedral_v8/prompts/e1_floor_cand_b_ceremonial_border.md" \
    > "assets/environment/cathedral_v8/generation_logs/e1_floor_cand_b_ceremonial_border.jsonl" \
    2> "assets/environment/cathedral_v8/generation_logs/e1_floor_cand_b_ceremonial_border_stderr.log"
  EC=$?
  echo "[V8-E1] <<< e1_floor_cand_b_ceremonial_border exit=$EC file=$(ls -lh "assets/environment/cathedral_v8/art_masters/e1_floor_cand_b_ceremonial_border_raw.png" 2>&1 || echo MISSING)"
fi

