"""
Orchestrates the full pipeline: raw -> SDTM -> validation -> ADaM ->
traceability check -> TLFs.

Run with: python -m src.pipeline
(Run `python -m src.simulate_raw_data` first if data/raw/ is empty.)
"""
from __future__ import annotations

import os

import pandas as pd

from src.sdtm.dm_domain import build_dm
from src.sdtm.ae_domain import build_ae
from src.sdtm.vs_domain import build_vs
from src.sdtm.lb_domain import build_lb
from src.sdtm.ex_domain import build_ex
from src.adam.adsl import build_adsl
from src.adam.adae import build_adae
from src.validation.sdtm_checks import run_all_checks, print_report as print_sdtm_report
from src.validation.traceability import run_all_traceability_checks, print_report as print_trace_report
from src.tlf.table1_baseline import build_table1
from src.tlf.ae_summary_table import build_ae_summary

RAW_DIR = "data/raw"
OUTPUT_DIR = "data/output"


def load_raw() -> dict[str, pd.DataFrame]:
    return {
        "dm": pd.read_csv(f"{RAW_DIR}/dm_raw.csv", parse_dates=["enroll_date"]),
        "ex": pd.read_csv(f"{RAW_DIR}/ex_raw.csv", parse_dates=["trt_start", "trt_end"]),
        "ae": pd.read_csv(f"{RAW_DIR}/ae_raw.csv", parse_dates=["onset_dt"]),
        "vs": pd.read_csv(f"{RAW_DIR}/vs_raw.csv", parse_dates=["visit_dt"]),
        "lb": pd.read_csv(f"{RAW_DIR}/lb_raw.csv", parse_dates=["visit_dt"]),
    }


def run_pipeline() -> None:
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    raw = load_raw()

    print("=== Step 1: raw -> SDTM ===")
    dm = build_dm(raw["dm"])
    ex = build_ex(raw["ex"], dm)
    ae = build_ae(raw["ae"], dm)
    vs = build_vs(raw["vs"], dm)
    lb = build_lb(raw["lb"], dm)
    print(f"DM: {len(dm)} subjects | EX: {len(ex)} | AE: {len(ae)} | VS: {len(vs)} | LB: {len(lb)}")

    print("\n=== Step 2: SDTM validation ===")
    sdtm_issues = run_all_checks(
        {"DM": dm, "EX": ex, "AE": ae, "VS": vs, "LB": lb},
        seq_vars={"EX": "EXSEQ", "AE": "AESEQ", "VS": "VSSEQ", "LB": "LBSEQ"},
    )
    print_sdtm_report(sdtm_issues)

    print("\n=== Step 3: SDTM -> ADaM ===")
    adsl = build_adsl(dm, ex)
    adae = build_adae(ae, adsl)
    print(f"ADSL: {len(adsl)} subjects | ADAE: {len(adae)} records")

    print("\n=== Step 4: ADaM traceability checks ===")
    trace_issues = run_all_traceability_checks(adsl, adae, dm, ae)
    print_trace_report(trace_issues)

    print("\n=== Step 5: TLFs ===")
    table1 = build_table1(adsl)
    ae_summary = build_ae_summary(adae, adsl)
    print("\nTable 1 (baseline characteristics):")
    print(table1)
    print("\nAE summary by SOC:")
    print(ae_summary)

    print(f"\n=== Writing outputs to {OUTPUT_DIR}/ ===")
    for name, df in [("dm", dm), ("ex", ex), ("ae", ae), ("vs", vs), ("lb", lb),
                      ("adsl", adsl), ("adae", adae)]:
        df.to_csv(f"{OUTPUT_DIR}/{name}.csv", index=False)
    table1.to_csv(f"{OUTPUT_DIR}/table1_baseline.csv")
    ae_summary.to_csv(f"{OUTPUT_DIR}/ae_summary_by_soc.csv")
    print("Done.")


if __name__ == "__main__":
    run_pipeline()
