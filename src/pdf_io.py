# -*- coding: utf-8 -*-
from pdf2image import convert_from_path
from PIL import Image
from typing import List
import os

def pdf_to_images(pdf_path: str, dpi: int = 300) -> List[Image.Image]:
    # Poppler is in the base image (poppler-utils)
    imgs = convert_from_path(pdf_path, dpi=dpi)
    return imgs

def save_debug_images(imgs, outdir, stem):
    os.makedirs(outdir, exist_ok=True)
    for i, im in enumerate(imgs, 1):
        im.save(os.path.join(outdir, f"{stem}_p{i}.png"))
