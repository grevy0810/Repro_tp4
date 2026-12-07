#!/usr/bin/env bash
# Prepares the local data that the original code does not download itself.
# DengueFilipino: the original loader reads <data_dir>/train.csv and <data_dir>/test.csv.
#   data/filipino_2023 : test.csv := train.csv. This is what the Hugging Face loader
#                        returned before its fix of 2024-02-01 (commit 59af6924a4,
#                        "Fix the file pointer in Dataset Loading for Test Split"),
#                        so it is what the paper (2023) evaluated on.
#   data/filipino_2024 : the real test.csv (500 rows), as served today.
set -euo pipefail
cd "$(dirname "$0")/.."

URL=https://huggingface.co/datasets/jcblaise/dengue_filipino/resolve/main/dengue_raw.zip
SHA256=928f7072dec6830c2f18aabc490aec886253e76cf764e06395e7ca66c4a17c4c

mkdir -p data/raw
if [ ! -f data/raw/dengue_raw.zip ]; then
  curl -sSL -o data/raw/dengue_raw.zip "$URL"
fi
echo "${SHA256}  data/raw/dengue_raw.zip" | sha256sum -c -
unzip -o -q data/raw/dengue_raw.zip -d data/raw

mkdir -p data/filipino_2023 data/filipino_2024
cp data/raw/dengue/train.csv data/filipino_2023/train.csv
cp data/raw/dengue/train.csv data/filipino_2023/test.csv
cp data/raw/dengue/train.csv data/filipino_2024/train.csv
cp data/raw/dengue/test.csv  data/filipino_2024/test.csv
echo "Filipino data ready in data/filipino_2023 and data/filipino_2024"
