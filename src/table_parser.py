# -*- coding: utf-8 -*-
import io
import pandas as pd
from bs4 import BeautifulSoup
from typing import List, Dict, Any
from .arabic_utils import to_int_safe, ndigits, norm_ar

def html_table_to_rows(html: str) -> List[Dict[str, Any]]:
    """
    PP-Structure returns HTML-like table with <td> contents.
    We read it with pandas.read_html but keep a fallback HTML parser.
    Expected columns: candidate number vs votes; template shows short headers like 'ع' / 'ص'.
    """
    # Attempt fast path via pandas
    try:
        dfs = pd.read_html(io.StringIO(html))
        rows = []
        for df in dfs:
            df = df.fillna("")
            # heuristics to find the two columns: candidate no, votes
            # many pages show headers like 'ع' (candidate) & 'ص' (votes)
            if df.shape[1] >= 2:
                for _, r in df.iterrows():
                    vals = [str(x) for x in r.tolist() if str(x).strip() != ""]
                    if len(vals) >= 2:
                        cno = to_int_safe(ndigits(vals[0]))
                        vt = to_int_safe(ndigits(vals[1]))
                        rows.append({"candidate_no": cno, "votes": vt, "raw": {"cols": vals}})
        return rows
    except Exception:
        pass

    # Fallback: simple HTML scraping
    soup = BeautifulSoup(html, "html.parser")
    rows = []
    for tr in soup.find_all("tr"):
        tds = [norm_ar(td.get_text(" ").strip()) for td in tr.find_all(["td","th"])]
        tds = [t for t in tds if t]
        if len(tds) >= 2:
            cno = to_int_safe(ndigits(tds[0]))
            vt = to_int_safe(ndigits(tds[1]))
            rows.append({"candidate_no": cno, "votes": vt, "raw": {"cols": tds}})
    return rows

def merge_split_tables(tables: List[List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
    out = []
    for t in tables:
        out.extend(t)
    return out
