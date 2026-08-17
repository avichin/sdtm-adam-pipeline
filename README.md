# Raw Data → CDISC SDTM/ADaM Pipeline

Transforms raw/EDC-style trial data into CDISC-standard SDTM (tabulation)
and ADaM (analysis-ready) datasets, with validation checks and
auto-generated summary tables (Table 1, AE summary). Modeled on the
publicly available **CDISC Pilot Project** dataset, which ships with both
raw-like source data and the "answer key" SDTM/ADaM output, so pipeline
correctness can be validated against a known target rather than just
eyeballed.

## SDTM vs. ADaM (get this distinction right — it's the most common tell)

- **SDTM** (Study Data Tabulation Model): standardized *tabulation* of
  collected data, close to source, organized by domain (DM = demographics,
  AE = adverse events, VS = vital signs, LB = labs, EX = exposure). One
  record per observation. Not analysis-ready.
- **ADaM** (Analysis Data Model): *derived, analysis-ready* datasets built
  from SDTM, with derived flags (treatment-emergent AE, study day relative
  to first dose, population flags). This is what statisticians actually
  run analyses against.

Every ADaM variable here is traceable back to its SDTM source — that
traceability, not just numeric correctness, is the actual point of the
standard and the thing regulatory reviewers check.

## Structure

```
cdisc-sdtm-adam-pipeline/
├── src/
│   ├── sdtm/              # raw -> SDTM domain mappings
│   │   ├── dm_domain.py   # Demographics
│   │   ├── ae_domain.py   # Adverse Events
│   │   ├── vs_domain.py   # Vital Signs
│   │   ├── lb_domain.py   # Labs
│   │   └── ex_domain.py   # Exposure
│   ├── adam/               # SDTM -> ADaM derivations
│   │   ├── adsl.py         # Subject-level analysis dataset
│   │   └── adae.py         # AE analysis dataset (TEAE flags, etc.)
│   ├── validation/
│   │   ├── sdtm_checks.py  # structural + controlled terminology checks
│   │   └── traceability.py # ADaM -> SDTM traceability checks
│   ├── tlf/
│   │   ├── table1_baseline.py   # baseline characteristics by arm
│   │   └── ae_summary_table.py  # AE summary by SOC and arm
│   └── pipeline.py         # orchestrates raw -> SDTM -> ADaM -> TLFs
├── data/
│   ├── raw/                # mock/raw EDC-style input
│   └── cdisc_pilot/        # download the CDISC Pilot dataset here
└── tests/
```

## Data source

Download the CDISC Pilot Project dataset (search "CDISC SDTM ADaM Pilot
Project" — publicly hosted for training purposes) into `data/cdisc_pilot/`.
It includes both source-like data and reference SDTM/ADaM output, which is
what `tests/test_validation.py` should ultimately validate your pipeline's
output against.

## Quickstart

```bash
pip install -r requirements.txt
python -m src.pipeline --input data/raw --output data/output
```

## What to fill in / extend

- [ ] Wire in the real CDISC Pilot raw data and confirm column names in each `*_domain.py` mapping match.
- [ ] Extend controlled terminology validation beyond the placeholder lists in `validation/sdtm_checks.py` (real CT comes from the CDISC NCI CT packages).
- [ ] Add a define.xml-style metadata generator if you want to go further toward a real submission package.
- [ ] Add more ADaM datasets (ADVS for vital signs analysis, ADLB for labs).

## Known limitations (be upfront about these)

- Controlled terminology checks here are simplified placeholder lists, not
  the full NCI CT package — real submissions validate against the actual
  controlled terminology codelists.
- This pipeline does not implement full define.xml metadata generation,
  which a real submission requires.
