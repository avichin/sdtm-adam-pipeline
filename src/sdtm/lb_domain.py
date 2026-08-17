"""
SDTM LB (Laboratory) domain.

Includes LBNRIND (normal range indicator: LOW/NORMAL/HIGH) computed
against reference ranges provided in the raw data -- a small but real
example of a derivation that happens AT the SDTM tabulation step (not just
in ADaM), since LBNRIND reflects the collected reference range, not an
analysis decision.
"""
from __future__ import annotations

import pandas as pd


def _normal_range_indicator(result: float, low: float, high: float) -> str:
    if pd.isna(result) or pd.isna(low) or pd.isna(high):
        return ""
    if result < low:
        return "LOW"
    if result > high:
        return "HIGH"
    return "NORMAL"


def build_lb(raw_lb: pd.DataFrame, dm: pd.DataFrame, study_id: str = "STUDY001") -> pd.DataFrame:
    usubjid_map = dict(zip(dm["SUBJID"], dm["USUBJID"]))

    lb = pd.DataFrame()
    lb["STUDYID"] = study_id
    lb["DOMAIN"] = "LB"
    lb["USUBJID"] = raw_lb["subj_id"].astype(str).map(usubjid_map)
    lb["LBTESTCD"] = raw_lb["test_raw"]
    lb["LBTEST"] = raw_lb["test_raw"]  # 1:1 here; extend with a full CT lookup for more tests
    lb["LBSTRESN"] = raw_lb["result_raw"]
    lb["LBSTRESU"] = raw_lb["unit_raw"]
    lb["LBNRIND"] = raw_lb.apply(
        lambda r: _normal_range_indicator(r["result_raw"], r["reference_low"], r["reference_high"]),
        axis=1,
    )
    lb["LBDTC"] = pd.to_datetime(raw_lb["visit_dt"]).dt.strftime("%Y-%m-%d")

    lb = lb.sort_values(["USUBJID", "LBDTC", "LBTESTCD"]).reset_index(drop=True)
    lb["LBSEQ"] = lb.groupby("USUBJID").cumcount() + 1

    ordered_cols = ["STUDYID", "DOMAIN", "USUBJID", "LBSEQ", "LBTESTCD",
                     "LBTEST", "LBSTRESN", "LBSTRESU", "LBNRIND", "LBDTC"]
    return lb[ordered_cols]
