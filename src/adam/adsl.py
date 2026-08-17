"""
ADaM ADSL (Subject-Level Analysis Dataset).

The "spine" dataset every other ADaM dataset merges onto. Derives, from
SDTM DM + EX:
  - TRTSDT / TRTEDT: treatment start/end dates (from EX, not DM -- a
    common early mistake is pulling these from enrollment date instead).
  - Population flags: SAFFL (safety population = received >= 1 dose),
    ITTFL (intent-to-treat = randomized, regardless of dose received).
    These are genuinely different populations and getting them right (or
    at least being explicit about the definition used) matters a lot to
    anyone reviewing this -- population misdefinition is a classic source
    of analysis errors.

Traceability: every derived column here documents which SDTM domain and
variable it was derived from, in the DERIVATION_NOTES dict, so
validation/traceability.py can check derived-to-source lineage
programmatically instead of only in comments.
"""
from __future__ import annotations

import pandas as pd

DERIVATION_NOTES = {
    "TRTSDT": "Derived from EX.EXSTDTC (first exposure record per subject)",
    "TRTEDT": "Derived from EX.EXENDTC (last exposure record per subject)",
    "SAFFL": "Y if subject has >=1 EX record (received any study treatment)",
    "ITTFL": "Y if subject has a DM.ARM assignment (randomized), regardless of exposure",
}


def build_adsl(dm: pd.DataFrame, ex: pd.DataFrame) -> pd.DataFrame:
    adsl = dm.copy()

    ex_dates = ex.groupby("USUBJID").agg(
        TRTSDT=("EXSTDTC", "min"),
        TRTEDT=("EXENDTC", "max"),
    ).reset_index()

    adsl = adsl.merge(ex_dates, on="USUBJID", how="left")

    adsl["SAFFL"] = adsl["USUBJID"].isin(ex["USUBJID"]).map({True: "Y", False: "N"})
    adsl["ITTFL"] = adsl["ARM"].notna().map({True: "Y", False: "N"})

    keep_cols = [
        "STUDYID", "USUBJID", "SUBJID", "SITEID", "AGE", "AGEU", "SEX",
        "RACE", "ARM", "ARMCD", "TRTSDT", "TRTEDT", "SAFFL", "ITTFL",
    ]
    return adsl[keep_cols]
