"""
Standard AE summary table: incidence by System Organ Class (SOC) and
treatment arm, restricted to treatment-emergent AEs (TRTEMFL == "Y") and
the safety population (SAFFL == "Y") -- both restrictions stated
explicitly, since a summary table that silently includes non-emergent AEs
or non-safety-population subjects is a real and easy-to-miss error.

Reports both event counts and subject-level incidence (n patients with
>=1 AE in that SOC / N patients in arm), since a patient with 5 headaches
should not inflate "percent of patients affected" the way naive event
counting would.
"""
from __future__ import annotations

import pandas as pd


def build_ae_summary(adae: pd.DataFrame, adsl: pd.DataFrame) -> pd.DataFrame:
    teae = adae[(adae["TRTEMFL"] == "Y") & (adae["SAFFL"] == "Y")]
    arm_n = adsl[adsl["SAFFL"] == "Y"].groupby("ARM").size().to_dict()

    subject_level = teae.drop_duplicates(subset=["USUBJID", "AEBODSYS"])
    incidence = subject_level.groupby(["AEBODSYS", "ARM"]).size().unstack(fill_value=0)

    for arm in incidence.columns:
        n = arm_n.get(arm, 0)
        incidence[f"{arm} (%)"] = (incidence[arm] / n * 100).round(1) if n else 0.0

    incidence = incidence.sort_values(by=incidence.columns[0], ascending=False)
    return incidence


if __name__ == "__main__":
    adae = pd.read_csv("data/output/adae.csv")
    adsl = pd.read_csv("data/output/adsl.csv")
    summary = build_ae_summary(adae, adsl)
    print(summary)
    summary.to_csv("data/output/ae_summary_by_soc.csv")
