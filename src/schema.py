# -*- coding: utf-8 -*-
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional

DOC_TEMPLATE = "IHEC-2025-v1"
PIPELINE_VERSION = "1.0.0"

@dataclass
class CandidateRow:
    candidate_no: Optional[int]
    votes: Optional[int]
    raw: Dict[str, Any] = field(default_factory=dict)

@dataclass
class PartyBlock:
    party_id: Optional[int]
    party_name_ar: str
    votes_party_only: Optional[int]
    votes_with_candidates: Optional[int]
    candidates: List[CandidateRow] = field(default_factory=list)
    computed_sum: Optional[int] = None
    sum_matches_reported: Optional[bool] = None
    notes: List[str] = field(default_factory=list)

@dataclass
class DocMeta:
    source_pdf: str
    pages: int
    election_title_ar: Optional[str] = None
    report_title_ar: Optional[str] = None
    ballot_type: Optional[str] = None
    governorate: Optional[str] = None
    district: Optional[str] = None
    center_name: Optional[str] = None
    center_id: Optional[str] = None
    station_name: Optional[str] = None
    station_id: Optional[str] = None
    device_id: Optional[str] = None
    sd_serial: Optional[str] = None
    poll_date: Optional[str] = None
    poll_time: Optional[str] = None
    barcodes: List[Dict[str, str]] = field(default_factory=list)
    template: str = DOC_TEMPLATE
    pipeline_version: str = PIPELINE_VERSION

@dataclass
class Extraction:
    doc: DocMeta
    parties: List[PartyBlock]
    totals: Dict[str, Any]
    qa: Dict[str, Any]
