"""
SDTM EX (Exposure) domain.

Records study treatment exposure (start/end, dose). This is the domain
ADSL's treatment-start-date (TRTSDT) and ADAE's treatment-emergent flag
both ultimately trace back to -- see adam/adsl.py and adam/adae.py.
"""
from __future__ import annotations

import pandas as pd


def build_ex(raw_ex: pd.DataFrame, dm: pd.DataFrame, study_id: str = "STUDY001") -> pd.DataFrame:
    usubjid_map = dict(zip(dm["SUBJID"], dm["USUBJID"]))

    ex = pd.DataFrame()
    ex["STUDYID"] = study_id
    ex["DOMAIN"] = "EX"
    ex["USUBJID"] = raw_ex["subj_id"].astype(str).map(usubjid_map)
    ex["EXTRT"] = raw_ex["dose_raw"]
    ex["EXSTDTC"] = pd.to_datetime(raw_ex["trt_start"]).dt.strftime("%Y-%m-%d")
    ex["EXENDTC"] = pd.to_datetime(raw_ex["trt_end"]).dt.strftime("%Y-%m-%d")
    ex["EXSEQ"] = ex.groupby("USUBJID").cumcount() + 1

    return ex[["STUDYID", "DOMAIN", "USUBJID", "EXSEQ", "EXTRT", "EXSTDTC", "EXENDTC"]]
