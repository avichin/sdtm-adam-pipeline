"""
SDTM DM (Demographics) domain.

Maps raw subject-level data to SDTM DM structure: one record per subject,
standard variable names (--STDTC style ISO 8601 dates, controlled
terminology for SEX/RACE/ARM), per the SDTM Implementation Guide.

Variable naming follows the `--` domain-prefix convention (DM here) even
though DM itself doesn't use the prefix on most variables -- included as a
comment so the pattern is visible before other domains (AE, VS, LB) use it
directly (AESTDTC, VSSTDTC, etc.).
"""
from __future__ import annotations

import pandas as pd

SEX_CT = {"M": "M", "F": "F"}  # SDTM controlled terminology is already M/F here
RACE_CT = {
    "WHITE": "WHITE",
    "BLACK OR AFRICAN AMERICAN": "BLACK OR AFRICAN AMERICAN",
    "ASIAN": "ASIAN",
    "OTHER": "OTHER",
}
ARM_CT = {
    "Drug A 10mg": "DRUG A 10MG",
    "Drug A 20mg": "DRUG A 20MG",
    "Placebo": "PLACEBO",
}


def build_dm(raw_dm: pd.DataFrame, study_id: str = "STUDY001") -> pd.DataFrame:
    dm = pd.DataFrame()
    dm["STUDYID"] = study_id
    dm["DOMAIN"] = "DM"
    dm["USUBJID"] = study_id + "-" + raw_dm["subj_id"].astype(str)
    dm["SUBJID"] = raw_dm["subj_id"].astype(str)
    dm["SITEID"] = raw_dm["site"].astype(str)
    dm["AGE"] = 2024 - raw_dm["birth_yr"]  # simplified; real mapping uses RFSTDTC - BRTHDTC
    dm["AGEU"] = "YEARS"
    dm["SEX"] = raw_dm["sex_raw"].map(SEX_CT)
    dm["RACE"] = raw_dm["race_raw"].map(RACE_CT)
    dm["ARM"] = raw_dm["arm_raw"].map(ARM_CT)
    dm["ARMCD"] = dm["ARM"].str.replace(" ", "").str.slice(0, 8)  # short-code convention
    dm["RFSTDTC"] = raw_dm["enroll_date"].dt.strftime("%Y-%m-%d")  # ISO 8601 per SDTM

    _validate_no_unmapped_ct(dm)
    return dm


def _validate_no_unmapped_ct(dm: pd.DataFrame) -> None:
    """Fail loudly rather than silently emitting NaN controlled-terminology values."""
    for col in ["SEX", "RACE", "ARM"]:
        n_missing = dm[col].isna().sum()
        if n_missing > 0:
            raise ValueError(
                f"{n_missing} unmapped values in DM.{col} -- raw value not in "
                f"controlled terminology map. Extend the CT mapping, don't drop rows."
            )
