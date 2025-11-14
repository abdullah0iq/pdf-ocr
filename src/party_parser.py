# -*- coding: utf-8 -*-
import re
from typing import List, Dict, Any, Tuple
from .arabic_utils import norm_ar, ndigits, to_int_safe, KEYS
from .table_parser import html_table_to_rows, merge_split_tables

PARTY_ANCHORS = tuple(map(norm_ar, KEYS["party_name"]))
VOTES_ONLY_KEYS = tuple(map(norm_ar, KEYS["votes_party_only"]))
VOTES_WITH_KEYS = tuple(map(norm_ar, KEYS["votes_with_candidates"]))

def find_party_headers(lines: List[Tuple[str, float, any]]) -> List[Dict[str, Any]]:
    """
    Identify indices/y-locations of 'اسم الحزب/التحالف …' lines.
    """
    parties = []
    for idx, (txt, conf, box) in enumerate(lines):
        t = norm_ar(txt)
        if any(t.startswith(pa) or pa in t for pa in PARTY_ANCHORS):
            # Try to parse: 'اسم الحزب: 207 ...' or 'اسم التحالف: 231 ...'
            m = re.search(r":\s*([0-9٠-٩]+)\s*[:：]?\s*(.+)$", t)
            party_id = to_int_safe(ndigits(m.group(1))) if m else None
            name = m.group(2).strip() if m else t
            y_top = float(box[:,1].min())
            y_bot = float(box[:,1].max())
            parties.append({"idx": idx, "y": (y_top+y_bot)/2.0, "party_id": party_id, "party_name": name})
    return parties

def parse_party_numbers(lines_slice: List[Tuple[str,float,any]]) -> Dict[str, Any]:
    text = "  ".join([norm_ar(t) for (t,_,__) in lines_slice])
    votes_only = None
    votes_with = None

    for k in VOTES_ONLY_KEYS:
        m = re.search(re.escape(k) + r"\s*[:：]\s*([0-9٠-٩]+)", text)
        if m:
            votes_only = to_int_safe(m.group(1))
            break

    for k in VOTES_WITH_KEYS:
        m = re.search(re.escape(k) + r"\s*[:：]\s*([0-9٠-٩]+)", text)
        if m:
            votes_with = to_int_safe(m.group(1))
            break

    return {"votes_party_only": votes_only, "votes_with_candidates": votes_with}

def attach_tables_to_parties(page_tables, page_height, parties, current_page_img, ocr_engine):
    """
    For each party header on a page, collect tables that fall between this header Y and next header Y.
    """
    results = []
    for i, p in enumerate(parties):
        y_top = p["y"]
        y_bot = parties[i+1]["y"] if i+1 < len(parties) else page_height
        # Re-run PP-Structure within this band for higher precision selection
        tables = ocr_engine.tables_in_region(current_page_img, y_top, y_bot)
        # Convert each HTML to rows
        rows_per_table = []
        for tb in tables:
            html = tb.get("res", {}).get("html", "")
            rows_per_table.append(html_table_to_rows(html))
        rows = merge_split_tables(rows_per_table)
        p["rows"] = rows
        results.append(p)
    return results
