#!/usr/bin/env bash
set -euo pipefail
IN="${1:-/data/pdfs}"
OUT="${2:-/data/json}"
W="${3:-8}"
mkdir -p "$OUT"
docker run --rm --gpus all \
  -v "$IN":/in -v "$OUT":/out \
  election-extractor:latest \
  --in /in --out /out --workers "$W"
