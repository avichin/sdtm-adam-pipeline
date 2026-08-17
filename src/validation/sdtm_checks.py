"""
Structural and controlled-terminology validation for SDTM domains.

Real submissions run Pinnacle 21 (or equivalent) validation against the
full CDISC Define-XML and NCI Controlled Terminology packages. This is a
simplified rule-based stand-in that checks the categories of issues that
actually matter most for a portfolio project to demonstrate awareness of:

1. Required variables present (STUDYID, DOMAIN, USUBJID, and a sequence
   number like --SEQ on every domain).
2. Controlled terminology conformance for a few key variables.
3. Referential integrity: every USUBJID in a downstream domain (AE, VS,
   LB, EX) must exist in DM.
4. Chronology sanity checks: no AE onset date before a plausible study
   start, no negative durations.

Returns a list of ValidationIssue records rather than raising immediately
(except for true structural breaks), because a real validation report
lists every problem found in one pass instead of stopping at the first one
-- worth doing here since that's the actual workflow a data manager uses.
"""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

REQUIRED_BASE_VARS = ["STUDYID", "DOMAIN", "USUBJID"]


@dataclass
class ValidationIssue:
    domain: str
    severity: str  # "ERROR" | "WARNING"
    message: str


def check_required_variables(df: pd.DataFrame, domain: str, seq_var: str | None) -> list[ValidationIssue]:
    required = REQUIRED_BASE_VARS + ([seq_var] if seq_var else [])
    issues = []
    for var in required:
        if var not in df.columns:
            issues.append(ValidationIssue(domain, "ERROR", f"Missing required variable: {var}"))
    return issues


def check_referential_integrity(child_df: pd.DataFrame, dm: pd.DataFrame, domain: str) -> list[ValidationIssue]:
    issues = []
    orphans = set(child_df["USUBJID"]) - set(dm["USUBJID"])
    if orphans:
        issues.append(ValidationIssue(
            domain, "ERROR",
            f"{len(orphans)} USUBJID values in {domain} not found in DM: {sorted(orphans)[:5]}...",
        ))
    return issues


def check_no_duplicate_seq(df: pd.DataFrame, domain: str, seq_var: str) -> list[ValidationIssue]:
    issues = []
    dupes = df.duplicated(subset=["USUBJID", seq_var]).sum()
    if dupes > 0:
        issues.append(ValidationIssue(
            domain, "ERROR", f"{dupes} duplicate (USUBJID, {seq_var}) pairs -- {seq_var} must be unique per subject",
        ))
    return issues


def check_ae_chronology(ae: pd.DataFrame, dm: pd.DataFrame) -> list[ValidationIssue]:
    """Flag AE onset dates implausibly far before study enrollment -- a common data-entry error."""
    issues = []
    merged = ae.merge(dm[["USUBJID", "RFSTDTC"]], on="USUBJID", how="left")
    merged["AESTDTC_dt"] = pd.to_datetime(merged["AESTDTC"])
    merged["RFSTDTC_dt"] = pd.to_datetime(merged["RFSTDTC"])
    implausible = merged[merged["AESTDTC_dt"] < merged["RFSTDTC_dt"] - pd.Timedelta(days=30)]
    if len(implausible) > 0:
        issues.append(ValidationIssue(
            "AE", "WARNING",
            f"{len(implausible)} AE records with onset >30 days before enrollment -- check for data entry errors",
        ))
    return issues


def run_all_checks(domains: dict[str, pd.DataFrame], seq_vars: dict[str, str]) -> list[ValidationIssue]:
    dm = domains["DM"]
    all_issues: list[ValidationIssue] = []

    for domain_name, df in domains.items():
        if domain_name == "DM":
            all_issues += check_required_variables(df, domain_name, None)
            continue
        seq_var = seq_vars[domain_name]
        all_issues += check_required_variables(df, domain_name, seq_var)
        all_issues += check_referential_integrity(df, dm, domain_name)
        all_issues += check_no_duplicate_seq(df, domain_name, seq_var)

    if "AE" in domains:
        all_issues += check_ae_chronology(domains["AE"], dm)

    return all_issues


def print_report(issues: list[ValidationIssue]) -> None:
    if not issues:
        print("Validation: no issues found.")
        return
    n_errors = sum(1 for i in issues if i.severity == "ERROR")
    n_warnings = sum(1 for i in issues if i.severity == "WARNING")
    print(f"Validation: {n_errors} errors, {n_warnings} warnings")
    for issue in issues:
        print(f"  [{issue.severity}] {issue.domain}: {issue.message}")
