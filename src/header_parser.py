# -*- coding: utf-8 -*-
import re
from typing import Dict, Any, List, Tuple
from .arabic_utils import norm_ar, ndigits, to_int_safe, KEYS

def _kv(lines: List[Tuple[str, float, any]]) -> Dict[str, Any]:
    """
    Extract KV pairs for the header region using tolerant Arabic keys.
    """
    txts = [norm_ar(t) for (t,_,__) in lines]
    joined = "  ".join(txts)

    def find_val_for(keys, fallback=None, pat=r"[:：]\s*([^\n]+)"):
        for k in keys:
            k2 = norm_ar(k)
            m = re.search(re.escape(k2) + pat, joined)
            if m:
                return m.group(1).strip()
        return fallback

    meta = {}
    meta["ballot_type"] = find_val_for(KEYS["ballot_type"])
    meta["governorate"] = find_val_for(KEYS["gov"])
    meta["center_name"] = find_val_for(KEYS["center_name"])
    meta["center_id"] = ndigits(find_val_for(KEYS["center_id"]) or "") or None
    meta["station_name"] = find_val_for(KEYS["station_name"])
    meta["station_id"] = ndigits(find_val_for(KEYS["station_id"]) or "") or None
    meta["device_id"] = ndigits(find_val_for(KEYS["device_id"]) or "") or None
    meta["sd_serial"] = ndigits(find_val_for(KEYS["sd_serial"]) or "") or None

    # date & time are often printed near each other
    dt = re.findall(r"(20\d{2}[-/\.]\d{1,2}[-/\.]\d{1,2})", ndigits(joined))
    tm = re.findall(r"\b([01]?\d|2[0-3]):[0-5]\d(?::[0-5]\d)?\b", joined)
    meta["poll_date"] = dt[0] if dt else None
    meta["poll_time"] = tm[0] if tm else None

    # election/report titles (appear verbatim on your page 1)
    if "انتخابات مجلس النواب العراقي 2025" in joined:
        meta["election_title_ar"] = "انتخابات مجلس النواب العراقي 2025"
    if "تقرير التسوية والنتائج" in joined:
        meta["report_title_ar"] = "تقرير التسوية والنتائج لجهاز العد والفرز الالكتروني"
    return meta
