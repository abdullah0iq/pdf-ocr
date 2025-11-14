# -*- coding: utf-8 -*-
import argparse, os, json, math
from typing import List, Dict, Any, Tuple
from PIL import Image
from tqdm import tqdm
from loguru import logger
from .debug_visualization import debug_draw_page

from .schema import Extraction, DocMeta, PartyBlock, PIPELINE_VERSION
from .pdf_io import pdf_to_images
from .preprocess import preprocess_page
from .ocr_engines import PaddleArabicOCR, TesseractAraFallback
from .header_parser import _kv as parse_header_kv
from .party_parser import find_party_headers, parse_party_numbers, attach_tables_to_parties
from .validators import finalize_party
from .arabic_utils import norm_ar, ndigits

try:
    from pyzbar.pyzbar import decode as zbar_decode
except Exception:
    zbar_decode = None

def decode_barcodes(pil_img: Image.Image) -> List[Dict[str,str]]:
    out = []
    if not zbar_decode:
        return out
    for obj in zbar_decode(pil_img):
        val = obj.data.decode("utf-8", errors="ignore")
        out.append({"type": obj.type, "value": val})
    return out

def process_pdf(pdf_path: str, out_dir: str) -> str:
    stem = os.path.splitext(os.path.basename(pdf_path))[0]
    logger.info(f"Processing {stem}")
    pages = pdf_to_images(pdf_path, dpi=300)
    n_pages = len(pages)

    ocr = PaddleArabicOCR()
    tess = TesseractAraFallback()

    # Preprocess all pages
    ppages = [preprocess_page(p) for p in pages]

    # Full OCR per page (for locating anchors and header text)
    page_lines = []
    for p in ppages:
        lines = ocr.ocr_page(p)
        # Fallback: if almost empty, try Tesseract
        if len(lines) < 5:
            for (t, conf) in tess.ocr_region(p):
                # Fake bbox for tesseract fallback
                lines.append((t, conf, None))
        page_lines.append(lines)

    # Header/meta: use page 1 lines
    header_meta = parse_header_kv(page_lines[0])

    # Find party headers per page
    all_parties = []
    for i, (pimg, lines) in enumerate(zip(ppages, page_lines), start=1):
        # locate party anchors (اسم الحزب/التحالف/القائمة)
        parties = find_party_headers(lines)
        # enrich numeric fields around each header (look within a vertical window under the header)
        # locate surrounding lines (±N lines)
        enriched = []
        for idx, p in enumerate(parties):
            # take 12 lines below current header for numeric extraction
            lstart = p["idx"]
            lend = min(len(lines)-1, lstart + 12)
            window = lines[lstart:lend]
            nums = parse_party_numbers(window)
            p.update(nums)
            enriched.append(p)

        # attach tables between this and next header on the same page
        h = pimg.size[1]
        attached = attach_tables_to_parties(page_tables=None, page_height=h,
                                            parties=enriched, current_page_img=pimg, ocr_engine=ocr)
        for a in attached:
            a["page"] = i
        all_parties.extend(attached)

    # Convert to PartyBlock dataclass and run validators
    party_blocks = []
    for p in all_parties:
        pb = finalize_party(p)
        party_blocks.append(pb)

    # Totals & QA
    totals_sum = sum([b.get("computed_sum") or 0 for b in party_blocks])
    mismatched = [b for b in party_blocks if not b.get("sum_matches_reported")]
    qa = {
        "warnings": [f"Party {b.get('party_id')} sum != reported" for b in mismatched],
        "confidence_hint": round(1.0 - min(0.2, len(mismatched) * 0.02), 3)
    }
    # DEBUG: draw detected elements
    debug_dir = os.path.join(out_dir, "debug")
    for pg_num, (pimg, lines) in enumerate(zip(ppages, page_lines), start=1):

    # Filter headers on this page
        headers_for_page = [p for p in all_pages_parties if p["page"] == pg_num]

    # Tables for this page
        tables_for_page = all_pages_tables.get(pg_num, [])

    # Barcodes just from this page
        barcodes_for_page = decode_barcodes(pimg)

        debug_draw_page(
            page_img=pimg,
            page_number=pg_num,
            party_headers=headers_for_page,
            tables=tables_for_page,
            barcodes=barcodes_for_page,
            out_dir=debug_dir,
            stem=stem
        )

    # Barcodes/QRs (last pages contain dense codes)
    barcodes = []
    for p in ppages:
        barcodes.extend(decode_barcodes(p))

    doc = {
        "source_pdf": os.path.basename(pdf_path),
        "pages": n_pages,
        "election_title_ar": header_meta.get("election_title_ar"),
        "report_title_ar": header_meta.get("report_title_ar"),
        "ballot_type": header_meta.get("ballot_type"),
        "governorate": header_meta.get("governorate"),
        "district": header_meta.get("district"),
        "center_name": header_meta.get("center_name"),
        "center_id": header_meta.get("center_id"),
        "station_name": header_meta.get("station_name"),
        "station_id": header_meta.get("station_id"),
        "device_id": header_meta.get("device_id"),
        "sd_serial": header_meta.get("sd_serial"),
        "poll_date": header_meta.get("poll_date"),
        "poll_time": header_meta.get("poll_time"),
        "barcodes": barcodes,
        "template": "IHEC-2025-v1",
        "pipeline_version": PIPELINE_VERSION
    }

    out = {
        "doc": doc,
        "parties": party_blocks,
        "totals": {
            "sum_all_parties": totals_sum,
            "mismatched_parties": [b.get("party_id") for b in mismatched if b.get("party_id") is not None]
        },
        "qa": qa
    }

    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"{stem}.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    logger.info(f"Wrote {out_path}")
    return out_path

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="in_dir", required=True, help="Folder with PDFs")
    ap.add_argument("--out", dest="out_dir", required=True, help="Folder for JSON")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()

    pdfs = [os.path.join(args.in_dir, f) for f in os.listdir(args.in_dir)
            if f.lower().endswith(".pdf")]
    if not pdfs:
        raise SystemExit("No PDFs found in --in directory")

    # Single-process is best initially (to cache models). You can parallelize after warm-up.
    for p in tqdm(sorted(pdfs)):
        try:
            process_pdf(p, args.out_dir)
        except Exception as e:
            print(f"ERROR processing {p}: {e}")

if __name__ == "__main__":
    main()
