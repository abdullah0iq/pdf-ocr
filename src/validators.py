# -*- coding: utf-8 -*-
from typing import List, Dict, Any
from .arabic_utils import to_int_safe

def sum_check(rows: List[Dict[str, Any]]) -> int:
    s = 0
    for r in rows:
        v = r.get("votes")
        if isinstance(v, int):
            s += v
    return s

def finalize_party(block: Dict[str, Any]) -> Dict[str, Any]:
    comp = sum_check(block.get("rows", []))
    block["computed_sum"] = comp
    vw = block.get("votes_with_candidates")
    block["sum_matches_reported"] = (vw is not None and comp == vw)
    # Convert rows to desired shape
    candidates = []
    for r in block.get("rows", []):
        candidates.append({
            "candidate_no": r.get("candidate_no"),
            "votes": r.get("votes"),
            "raw": r.get("raw", {})
        })
    block["candidates"] = candidates
    block.pop("rows", None)
    return block
