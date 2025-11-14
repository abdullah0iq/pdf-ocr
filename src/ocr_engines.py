# -*- coding: utf-8 -*-
from paddleocr import PaddleOCR, PPStructure
import pytesseract
from PIL import Image
from typing import List, Tuple, Any
import numpy as np

class PaddleArabicOCR:
    def __init__(self):
        # Arabic OCR with angle classifier (handles rotated lines)
        import os

        self.ocr = PaddleOCR(
            lang='ar',
            use_angle_cls=True,
            det_model_dir=os.environ.get("DET_MODEL_DIR"),
            rec_model_dir=os.environ.get("REC_MODEL_DIR"),
            cls_model_dir=os.environ.get("CLS_MODEL_DIR"),
            show_log=False
        )

        self.pp_table = PPStructure(
            ocr=True,
            lang='en',
            table_model_dir=os.environ.get("TABLE_MODEL_DIR"),
            layout=False,  # we only need tables
            show_log=False
        )


    def ocr_page(self, pil_img: Image.Image) -> List[Tuple[str, float, np.ndarray]]:
        """
        Returns a list of (text, conf, bbox[4x2]).
        """
        arr = np.array(pil_img)
        res = self.ocr.ocr(arr, cls=True)
        lines = []
        if res:
            for line in res[0]:
                ((x1,y1),(x2,y2),(x3,y3),(x4,y4)) = line[0]
                text, conf = line[1]
                lines.append((text, float(conf), np.array([[x1,y1],[x2,y2],[x3,y3],[x4,y4]], dtype=float)))
        return lines

    def tables_in_region(self, pil_img: Image.Image, y_top=None, y_bot=None) -> list:
            arr = np.array(pil_img)
            if y_top is not None or y_bot is not None:
                h = arr.shape[0]
                yt = 0 if y_top is None else max(0, int(y_top))
                yb = h if y_bot is None else min(h, int(y_bot))
                arr = arr[yt:yb, :, :]
            res = self.pp_table(arr)
            tables = []
            for r in res:
                if r.get('type') == 'table':
                    # r['res']['html'] holds structure, r['bbox'] bounding box
                    tables.append(r)
            return tables

class TesseractAraFallback:
    def ocr_region(self, pil_img: Image.Image) -> List[Tuple[str, float]]:
        txt = pytesseract.image_to_data(pil_img, lang="ara", config="--psm 6", output_type=pytesseract.Output.DICT)
        out = []
        for i in range(len(txt['text'])):
            s = txt['text'][i].strip()
            if s:
                conf = float(txt['conf'][i]) if txt['conf'][i] != '-1' else 0.0
                out.append((s, conf))
        return out
