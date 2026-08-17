"""
Generates raw, EDC-like source data so the pipeline runs end-to-end without
requiring the CDISC Pilot download first. Swap this out for the real CDISC
Pilot raw data (or your own raw export) once you're validating against the
reference SDTM/ADaM output -- see README for where to get it.

Deliberately messy in the small ways real raw exports are: inconsistent
date formats, free-text fields that need coding, a few missing values.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

N_SUBJECTS = 200
SEED = 7


def simulate_raw_demographics(n=N_SUBJECTS, seed=SEED) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    return pd.DataFrame({
        "subj_id": [f"{i:04d}" for i in range(1, n + 1)],
        "site": rng.integers(101, 111, n),
        "birth_yr": rng.integers(1940, 2005, n),
        "sex_raw": rng.choice(["M", "F"], n),
        "race_raw": rng.choice(
            ["WHITE", "BLACK OR AFRICAN AMERICAN", "ASIAN", "OTHER"], n,
            p=[0.6, 0.15, 0.15, 0.1],
        ),
        "arm_raw": rng.choice(["Drug A 10mg", "Drug A 20mg", "Placebo"], n),
        "enroll_date": pd.to_datetime("2024-01-01") + pd.to_timedelta(
            rng.integers(0, 300, n), unit="D"
        ),
    })


def simulate_raw_exposure(dm: pd.DataFrame, seed=SEED) -> pd.DataFrame:
    rng = np.random.default_rng(seed + 1)
    rows = []
    for _, row in dm.iterrows():
        first_dose = row["enroll_date"] + pd.Timedelta(days=int(rng.integers(0, 5)))
        duration = int(rng.integers(30, 180))
        rows.append({
            "subj_id": row["subj_id"],
            "trt_start": first_dose,
            "trt_end": first_dose + pd.Timedelta(days=duration),
            "dose_raw": row["arm_raw"],
        })
    return pd.DataFrame(rows)


def simulate_raw_ae(dm: pd.DataFrame, ex: pd.DataFrame, seed=SEED) -> pd.DataFrame:
    rng = np.random.default_rng(seed + 2)
    ae_terms = [
        ("HEADACHE", "Nervous system disorders", "MILD"),
        ("NAUSEA", "Gastrointestinal disorders", "MILD"),
        ("FATIGUE", "General disorders", "MODERATE"),
        ("RASH", "Skin and subcutaneous tissue disorders", "MILD"),
        ("ELEVATED LIVER ENZYMES", "Hepatobiliary disorders", "SEVERE"),
        ("DIZZINESS", "Nervous system disorders", "MODERATE"),
    ]
    rows = []
    merged = dm.merge(ex, on="subj_id")
    for _, row in merged.iterrows():
        n_aes = rng.poisson(1.1)
        for _ in range(n_aes):
            term, soc, severity = ae_terms[rng.integers(0, len(ae_terms))]
            onset_offset = int(rng.integers(-3, 60))  # a few pre-dose events on purpose
            onset = row["trt_start"] + pd.Timedelta(days=onset_offset)
            rows.append({
                "subj_id": row["subj_id"],
                "ae_term_raw": term,
                "soc_raw": soc,
                "severity_raw": severity,
                "onset_dt": onset,
                "serious_raw": "Y" if severity == "SEVERE" and rng.uniform() < 0.3 else "N",
            })
    return pd.DataFrame(rows)


def simulate_raw_vitals(dm: pd.DataFrame, seed=SEED) -> pd.DataFrame:
    rng = np.random.default_rng(seed + 3)
    rows = []
    for _, row in dm.iterrows():
        for visit_day in [0, 14, 28, 56]:
            visit_date = row["enroll_date"] + pd.Timedelta(days=visit_day)
            rows.append({
                "subj_id": row["subj_id"],
                "visit_dt": visit_date,
                "sysbp_raw": round(rng.normal(122, 12), 0),
                "diabp_raw": round(rng.normal(78, 8), 0),
                "pulse_raw": round(rng.normal(72, 9), 0),
            })
    return pd.DataFrame(rows)


def simulate_raw_labs(dm: pd.DataFrame, seed=SEED) -> pd.DataFrame:
    rng = np.random.default_rng(seed + 4)
    rows = []
    for _, row in dm.iterrows():
        for visit_day in [0, 14, 28, 56]:
            visit_date = row["enroll_date"] + pd.Timedelta(days=visit_day)
            rows.append({
                "subj_id": row["subj_id"],
                "visit_dt": visit_date,
                "test_raw": "ALT",
                "result_raw": round(rng.normal(28, 12), 1),
                "unit_raw": "U/L",
                "reference_low": 7,
                "reference_high": 56,
            })
    return pd.DataFrame(rows)


def main() -> None:
    dm = simulate_raw_demographics()
    ex = simulate_raw_exposure(dm)
    ae = simulate_raw_ae(dm, ex)
    vs = simulate_raw_vitals(dm)
    lb = simulate_raw_labs(dm)

    dm.to_csv("data/raw/dm_raw.csv", index=False)
    ex.to_csv("data/raw/ex_raw.csv", index=False)
    ae.to_csv("data/raw/ae_raw.csv", index=False)
    vs.to_csv("data/raw/vs_raw.csv", index=False)
    lb.to_csv("data/raw/lb_raw.csv", index=False)
    print(
        f"Wrote raw data: {len(dm)} subjects, {len(ex)} exposure records, "
        f"{len(ae)} AE records, {len(vs)} VS records, {len(lb)} LB records"
    )


if __name__ == "__main__":
    main()
