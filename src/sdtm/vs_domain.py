"""
SDTM VS (Vital Signs) domain.

Vitals are collected "long" in SDTM: one record per (subject, test, visit),
not one row per visit with a column per test. This melt from wide raw data
into long SDTM format is one of the more mechanically error-prone steps in
a real pipeline (easy to silently drop or mis-align a measurement) --
handled explicitly here with pd.melt rather than manual reshaping.
"""
from __future__ import annotations

import pandas as pd

VS_TEST_CT = {
    "sysbp_raw": ("SYSBP", "Systolic Blood Pressure", "mmHg"),
    "diabp_raw": ("DIABP", "Diastolic Blood Pressure", "mmHg"),
    "pulse_raw": ("PULSE", "Pulse Rate", "beats/min"),
}


def build_vs(raw_vs: pd.DataFrame, dm: pd.DataFrame, study_id: str = "STUDY001") -> pd.DataFrame:
    usubjid_map = dict(zip(dm["SUBJID"], dm["USUBJID"]))

    long_rows = []
    for raw_col, (testcd, test_name, unit) in VS_TEST_CT.items():
        melted = raw_vs[["subj_id", "visit_dt", raw_col]].rename(columns={raw_col: "VSSTRESN"})
        melted["VSTESTCD"] = testcd
        melted["VSTEST"] = test_name
        melted["VSORRESU"] = unit
        long_rows.append(melted)

    vs = pd.concat(long_rows, ignore_index=True)
    vs["STUDYID"] = study_id
    vs["DOMAIN"] = "VS"
    vs["USUBJID"] = vs["subj_id"].astype(str).map(usubjid_map)
    vs["VSDTC"] = pd.to_datetime(vs["visit_dt"]).dt.strftime("%Y-%m-%d")
    vs = vs.drop(columns=["subj_id", "visit_dt"])

    vs = vs.sort_values(["USUBJID", "VSDTC", "VSTESTCD"]).reset_index(drop=True)
    vs["VSSEQ"] = vs.groupby("USUBJID").cumcount() + 1

    ordered_cols = ["STUDYID", "DOMAIN", "USUBJID", "VSSEQ", "VSTESTCD",
                     "VSTEST", "VSSTRESN", "VSORRESU", "VSDTC"]
    return vs[ordered_cols]
