#!/usr/bin/env bash
# Runs the ORIGINAL code (unmodified) on one dataset, full train and full test sets:
#   1. computes and records the gzip NCD distance matrix (main_text.py --record);
#   2. scores it with the original accuracy code (main_text.py --record --score), k=2;
#   3. re-scores the same distances with scripts/score.py (corrected kNN metrics).
# Usage: scripts/run_dataset.sh <name> [data_dir]
#   <name> is one of: kirnews kinnews swahili filipino_2023 filipino_2024
set -euo pipefail
cd "$(dirname "$0")/.."

NAME=$1
case "$NAME" in
  filipino_*) DATASET=filipino; DATA_DIR=$(pwd)/data/$NAME ;;
  *)          DATASET=$NAME;    DATA_DIR=$(pwd)/data ;;
esac

OUT=$(pwd)/work/$NAME            # distance matrices (large, not versioned)
RES=$(pwd)/results/$NAME         # logs and scores (versioned)
mkdir -p "$OUT" "$RES"
DIST_DIR=$OUT/distance/$DATASET/gzip

cd "$NPC_CODE"
COMMON=(--dataset "$DATASET" --data_dir "$DATA_DIR" --all_test --all_train
        --compressor gzip --k 2 --output_dir "$OUT")

if [ -z "$(ls -A "$DIST_DIR" 2>/dev/null)" ]; then
  echo "[$NAME] computing distances..."
  # time -v report -> results/ (versioned); tqdm progress bars (stderr) -> work/.
  /usr/bin/time -v -o "$RES/record.time.log" \
    python main_text.py "${COMMON[@]}" --record --para \
    > "$RES/record.log" 2> "$OUT/record.stderr.log"
else
  echo "[$NAME] distances already in $DIST_DIR, skipping computation"
fi

echo "[$NAME] scoring with the original code..."
python main_text.py "${COMMON[@]}" --record --score --distance_fn "$DIST_DIR" \
  2>/dev/null | tee "$RES/original_score.log" | grep -i accuracy

echo "[$NAME] scoring with corrected metrics..."
cd - > /dev/null
python scripts/score.py --dataset "$DATASET" --data_dir "$DATA_DIR" \
  --distance_dir "$DIST_DIR" --out "$RES/scores.json"
