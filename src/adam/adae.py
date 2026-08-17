"""
ADaM ADAE (Adverse Event Analysis Dataset).

Derives, from SDTM AE + ADSL:
  - ASTDT: numeric analysis start date (parsed from AE.AESTDTC).
  - ADY: study day of AE onset relative to TRTSDT (day 1 = TRTSDT, per
    ADaM convention there is no day 0 -- the day before TRTSDT is day -1).
  - TRTEMFL: treatment-emergent flag = AE onset on/after TRTSDT. This is
    THE key derived variable in most AE analyses (most safety tables
    report only treatment-emergent AEs) and is exactly the kind of
    variable to get precisely right and document clearly.

Traceability: merges onto ADSL (not DM directly) to inherit TRTSDT,
demonstrating the ADaM principle that analysis datasets build on other
analysis datasets, with the lineage documented rather than re-deriving
TRTSDT independently in two places.
"""
from __future__ import annotations

import pandas as pd


def build_adae(ae: pd.DataFrame, adsl: pd.DataFrame) -> pd.DataFrame:
    adae = ae.merge(
        adsl[["USUBJID", "TRTSDT", "ARM", "ARMCD", "SAFFL"]],
        on="USUBJID", how="left",
    )

    adae["ASTDT"] = pd.to_datetime(adae["AESTDTC"])
    adae["TRTSDT_dt"] = pd.to_datetime(adae["TRTSDT"])

    adae["ADY"] = (adae["ASTDT"] - adae["TRTSDT_dt"]).dt.days
    adae["ADY"] = adae["ADY"].apply(lambda d: d + 1 if d >= 0 else d)  # no day 0 convention

    adae["TRTEMFL"] = (adae["ASTDT"] >= adae["TRTSDT_dt"]).map({True: "Y", False: "N"})

    adae = adae.drop(columns=["TRTSDT_dt"])

    keep_cols = [
        "STUDYID", "USUBJID", "ARM", "ARMCD", "AESEQ", "AETERM", "AEDECOD",
        "AEBODSYS", "AESEV", "AESER", "AESTDTC", "ASTDT", "ADY", "TRTEMFL", "SAFFL",
    ]
    return adae[keep_cols]
