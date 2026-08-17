"""
SDTM AE (Adverse Events) domain.

One record per reported adverse event. Maps free-text/raw severity and
seriousness fields to controlled terminology, and assigns AESEQ (sequence
number within subject) as SDTM requires for uniquely identifying records.

MedDRA coding (AEDECOD, AEBODSYS from AELLT/AEPTCD) is normally done via a
licensed MedDRA dictionary lookup -- stubbed here with a simplified direct
mapping since MedDRA itself is licensed and not something to bundle in an
open portfolio repo. Document this substitution explicitly; it's a
legitimate simplification as long as you're upfront about it, and it lets
a reviewer see you know MedDRA coding is normally a distinct step.
"""
from __future__ import annotations

import pandas as pd

SEVERITY_CT = {"MILD": "MILD", "MODERATE": "MODERATE", "SEVERE": "SEVERE"}

# Simplified stand-in for real MedDRA PT -> SOC coding.
AE_TERM_TO_DECOD = {
    "HEADACHE": "Headache",
    "NAUSEA": "Nausea",
    "FATIGUE": "Fatigue",
    "RASH": "Rash",
    "ELEVATED LIVER ENZYMES": "Hepatic enzyme increased",
    "DIZZINESS": "Dizziness",
}


def build_ae(raw_ae: pd.DataFrame, dm: pd.DataFrame, study_id: str = "STUDY001") -> pd.DataFrame:
    ae = pd.DataFrame()
    usubjid_map = dict(zip(dm["SUBJID"], dm["USUBJID"]))

    ae["STUDYID"] = study_id
    ae["DOMAIN"] = "AE"
    ae["USUBJID"] = raw_ae["subj_id"].astype(str).map(usubjid_map)
    ae["AETERM"] = raw_ae["ae_term_raw"].str.title()
    ae["AEDECOD"] = raw_ae["ae_term_raw"].map(AE_TERM_TO_DECOD)
    ae["AEBODSYS"] = raw_ae["soc_raw"]
    ae["AESEV"] = raw_ae["severity_raw"].map(SEVERITY_CT)
    ae["AESER"] = raw_ae["serious_raw"]
    ae["AESTDTC"] = pd.to_datetime(raw_ae["onset_dt"]).dt.strftime("%Y-%m-%d")

    ae["AESEQ"] = ae.groupby("USUBJID").cumcount() + 1  # required unique-record key

    _check_unmapped_terms(ae)
    return ae


def _check_unmapped_terms(ae: pd.DataFrame) -> None:
    n_missing = ae["AEDECOD"].isna().sum()
    if n_missing > 0:
        raise ValueError(
            f"{n_missing} AE terms have no AEDECOD mapping -- extend "
            f"AE_TERM_TO_DECOD (or, in a real pipeline, run through MedDRA coding)."
        )
