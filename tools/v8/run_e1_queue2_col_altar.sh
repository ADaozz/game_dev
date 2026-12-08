#!/usr/bin/env bash
set -u
export PATH="/home/neo/.nvm/versions/node/v26.13.1/bin:$PATH"
mkdir -p "$HOME/.codex/generated_images"
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$REPO_ROOT"
echo "[V8-E1] CODEX=$(which codex) VER=$(codex --version) PROXY=${https_proxy:-none}"

if [ -f "assets/environment/cathedral_v8/art_masters/e1_column_cand_a_chiseled_monolith_raw.png" ]; then
  echo "[V8-E1] SKIP existing assets/environment/cathedral_v8/art_masters/e1_column_cand_a_chiseled_monolith_raw.png"
else
  echo "[V8-E1] >>> Generating e1_column_cand_a_chiseled_monolith via local WSL Codex CLI (gpt-5.6-sol + built-in image_gen)..."
  codex exec -m gpt-5.6-sol -s workspace-write --add-dir "$HOME/.codex/generated_images" \
    -i "assets/environment/cathedral_v8/references/ot2_ref_06_columns_bronze_cobble_foliage.jpg" --json \
    -o "assets/environment/cathedral_v8/generation_logs/e1_column_cand_a_chiseled_monolith_last_msg.txt" \
    - < "assets/environment/cathedral_v8/prompts/e1_column_cand_a_chiseled_monolith.md" \
    > "assets/environment/cathedral_v8/generation_logs/e1_column_cand_a_chiseled_monolith.jsonl" \
    2> "assets/environment/cathedral_v8/generation_logs/e1_column_cand_a_chiseled_monolith_stderr.log"
  EC=$?
  echo "[V8-E1] <<< e1_column_cand_a_chiseled_monolith exit=$EC file=$(ls -lh "assets/environment/cathedral_v8/art_masters/e1_column_cand_a_chiseled_monolith_raw.png" 2>&1 || echo MISSING)"
fi

if [ -f "assets/environment/cathedral_v8/art_masters/e1_column_cand_b_bold_sedimentary_pier_raw.png" ]; then
  echo "[V8-E1] SKIP existing assets/environment/cathedral_v8/art_masters/e1_column_cand_b_bold_sedimentary_pier_raw.png"
else
  echo "[V8-E1] >>> Generating e1_column_cand_b_bold_sedimentary_pier via local WSL Codex CLI (gpt-5.6-sol + built-in image_gen)..."
  codex exec -m gpt-5.6-sol -s workspace-write --add-dir "$HOME/.codex/generated_images" \
    -i "assets/environment/cathedral_v8/references/ot2_ref_02_flamechurch_sanctuary_altar.jpg" --json \
    -o "assets/environment/cathedral_v8/generation_logs/e1_column_cand_b_bold_sedimentary_pier_last_msg.txt" \
    - < "assets/environment/cathedral_v8/prompts/e1_column_cand_b_bold_sedimentary_pier.md" \
    > "assets/environment/cathedral_v8/generation_logs/e1_column_cand_b_bold_sedimentary_pier.jsonl" \
    2> "assets/environment/cathedral_v8/generation_logs/e1_column_cand_b_bold_sedimentary_pier_stderr.log"
  EC=$?
  echo "[V8-E1] <<< e1_column_cand_b_bold_sedimentary_pier exit=$EC file=$(ls -lh "assets/environment/cathedral_v8/art_masters/e1_column_cand_b_bold_sedimentary_pier_raw.png" 2>&1 || echo MISSING)"
fi

if [ -f "assets/environment/cathedral_v8/art_masters/e1_altar_cand_a_honed_calcite_raw.png" ]; then
  echo "[V8-E1] SKIP existing assets/environment/cathedral_v8/art_masters/e1_altar_cand_a_honed_calcite_raw.png"
else
  echo "[V8-E1] >>> Generating e1_altar_cand_a_honed_calcite via local WSL Codex CLI (gpt-5.6-sol + built-in image_gen)..."
  codex exec -m gpt-5.6-sol -s workspace-write --add-dir "$HOME/.codex/generated_images" \
    -i "assets/environment/cathedral_v8/references/ot2_ref_02_flamechurch_sanctuary_altar.jpg" --json \
    -o "assets/environment/cathedral_v8/generation_logs/e1_altar_cand_a_honed_calcite_last_msg.txt" \
    - < "assets/environment/cathedral_v8/prompts/e1_altar_cand_a_honed_calcite.md" \
    > "assets/environment/cathedral_v8/generation_logs/e1_altar_cand_a_honed_calcite.jsonl" \
    2> "assets/environment/cathedral_v8/generation_logs/e1_altar_cand_a_honed_calcite_stderr.log"
  EC=$?
  echo "[V8-E1] <<< e1_altar_cand_a_honed_calcite exit=$EC file=$(ls -lh "assets/environment/cathedral_v8/art_masters/e1_altar_cand_a_honed_calcite_raw.png" 2>&1 || echo MISSING)"
fi

if [ -f "assets/environment/cathedral_v8/art_masters/e1_altar_cand_b_aged_carved_patina_raw.png" ]; then
  echo "[V8-E1] SKIP existing assets/environment/cathedral_v8/art_masters/e1_altar_cand_b_aged_carved_patina_raw.png"
else
  echo "[V8-E1] >>> Generating e1_altar_cand_b_aged_carved_patina via local WSL Codex CLI (gpt-5.6-sol + built-in image_gen)..."
  codex exec -m gpt-5.6-sol -s workspace-write --add-dir "$HOME/.codex/generated_images" \
    -i "assets/environment/cathedral_v8/references/ot2_ref_01_flamechurch_chapel_interior.jpg" --json \
    -o "assets/environment/cathedral_v8/generation_logs/e1_altar_cand_b_aged_carved_patina_last_msg.txt" \
    - < "assets/environment/cathedral_v8/prompts/e1_altar_cand_b_aged_carved_patina.md" \
    > "assets/environment/cathedral_v8/generation_logs/e1_altar_cand_b_aged_carved_patina.jsonl" \
    2> "assets/environment/cathedral_v8/generation_logs/e1_altar_cand_b_aged_carved_patina_stderr.log"
  EC=$?
  echo "[V8-E1] <<< e1_altar_cand_b_aged_carved_patina exit=$EC file=$(ls -lh "assets/environment/cathedral_v8/art_masters/e1_altar_cand_b_aged_carved_patina_raw.png" 2>&1 || echo MISSING)"
fi

