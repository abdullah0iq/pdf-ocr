# -*- coding: utf-8 -*-
import os
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import cv2

# Colors for different types of elements
COLOR_HEADER = (0, 0, 255)      # Blue
COLOR_TABLE = (0, 255, 0)       # Green
COLOR_BARCODE = (255, 0, 0)     # Red
COLOR_INFO = (255, 255, 0)      # Yellow

def draw_box(draw, bbox, color, text=None):
    """
    Draw rectangle + optional text label.
    bbox = (x1, y1, x2, y2)
    """
    x1, y1, x2, y2 = bbox
    draw.rectangle([x1, y1, x2, y2], outline=color, width=3)
    if text:
        draw.text((x1 + 5, y1 + 5), text, fill=color)

def debug_draw_page(
    page_img,
    page_number,
    party_headers,
    tables,
    barcodes,
    out_dir,
    stem
):
    """
    Draws all detected elements on the page and saves the debug image.
    party_headers: list of dicts with {page, y, party_id, party_name, idx}
    tables: list of tables for this page, each with {y, y2, rows}
    barcodes: list of barcode dicts with {type, value}
    """
    os.makedirs(out_dir, exist_ok=True)

    # Convert PIL to drawable canvas
    img = page_img.copy()
    draw = ImageDraw.Draw(img)

    # --- Draw party headers ---
    for p in party_headers:
        if p["page"] != page_number:
            continue

        txt = f"HEADER: Party {p.get('party_id')} - {p.get('party_name')}"
        y = p["y"]
        draw_box(draw, (50, y-20, page_img.width-50, y+20), COLOR_HEADER, txt)

    # --- Draw table regions ---
    ypos = 0
    for tb in tables:
        y1 = tb["y"]
        y2 = tb["y2"]
        text = f"TABLE ({len(tb['rows'])} rows)"
        draw_box(draw, (50, y1, page_img.width-50, y2), COLOR_TABLE, text)

    # --- Draw barcodes ---
    y_offset = 30
    for bc in barcodes:
        text = f"{bc['type']}: {bc['value']}"
        draw.text((50, y_offset), text, fill=COLOR_BARCODE)
        y_offset += 20

    # Save image
    out_path = os.path.join(out_dir, f"{stem}_p{page_number}_debug.png")
    img.save(out_path)
    return out_path

