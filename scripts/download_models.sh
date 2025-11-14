#!/usr/bin/env bash
set -euo pipefail
# Pre-pull PaddleOCR/PP-Structure models for offline runs
python3 - <<'PY'
from paddleocr import PaddleOCR, PPStructure
print("Warm-up: downloading Arabic OCR model...")
PaddleOCR(lang='ar', use_angle_cls=True, det=True, rec=True)
print("Warm-up: downloading PP-Structure table model...")
PPStructure(show_log=False, ocr=True, lang='ar')  # pulls table & layout models
print("Done.")
PY
