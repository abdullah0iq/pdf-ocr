# -*- coding: utf-8 -*-
import re
import unicodedata

ARABIC_DIGITS = dict(zip("٠١٢٣٤٥٦٧٨٩", "0123456789"))


def ndigits(s: str) -> str:
    """Normalize Arabic-Indic digits to ASCII."""
    return "".join(ARABIC_DIGITS.get(ch, ch) for ch in s)


def norm_spaces(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def norm_ar(s: str) -> str:
    """Light Arabic normalization for robust matching."""
    s = unicodedata.normalize("NFKC", s or "")
    s = s.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
    s = s.replace("ى", "ي").replace("ئ", "ي").replace("ؤ", "و")
    return norm_spaces(s)


def to_int_safe(s: str):
    s = ndigits(s)
    m = re.search(r"-?\d+", s)
    return int(m.group(0)) if m else None


# Common Arabic keys (robust to variants)
KEYS = {
    "ballot_type": ["نوع التصويت", "نوع التصويت :", "نوع التصويت :"],
    "gov": ["المحافظة", "اسم المحافظة"],
    "center_name": ["اسم مركز التسجيل", "اسم المركز", "مركز التسجيل"],
    "center_id": ["رقم مركز التسجيل","رقم مركزالتسجيل", "رقم المركز", "رقم مركز التسجيل"],
    "station_name": ["اسم المحطة الانتخابية", "اسم المحطة"],
    "station_id": ["رقم المحطة الانتخابية", "رقم المحطة"],
    "device_id": ["رمز الجهاز", "رقم الجهاز"],
    "sd_serial": ["رقم السدي", "رقم SD", "SD", "BS"],
    "poll_date": ["تاريخ", "تاريخ التصويت"],
    "poll_time": ["وقت", "الوقت"],
    "report_title": ["تقرير التسوية والنتائج"],
    "election_title": ["انتخابات مجلس النواب العراقي 2025"],
    "party_name": ["اسم الحزب", "اسم التحالف", "اسم القائمة"],
    "votes_party_only": ["عدد اصوات الحزب بدون المرشحين"],
    "votes_with_candidates": [
        "مجموع اصوات الحزب مع المرشحين",
        "مجموع اصوات الحزب مع المرشحين:",
    ],
}
