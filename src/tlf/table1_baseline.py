"""
Auto-generates a standard "Table 1" baseline characteristics table by
treatment arm from ADSL -- the table that appears in essentially every
clinical trial publication and CSR.

Uses the ITT population (ITTFL == "Y") by default, since baseline
characteristics tables conventionally describe the population as
randomized, not as treated -- worth stating explicitly rather than
leaving the population choice implicit, since getting this wrong (e.g.
silently using safety population) is a common and consequential error.
"""
from __future__ import annotations

import pandas as pd


def build_table1(adsl: pd.DataFrame, population_flag: str = "ITTFL") -> pd.DataFrame:
    pop = adsl[adsl[population_flag] == "Y"]

    rows = []
    for arm, group in pop.groupby("ARM"):
        rows.append({
            "ARM": arm,
            "N": len(group),
            "Age, mean (SD)": f"{group['AGE'].mean():.1f} ({group['AGE'].std():.1f})",
            "Female, n (%)": f"{(group['SEX'] == 'F').sum()} ({(group['SEX'] == 'F').mean()*100:.1f}%)",
            "White, n (%)": f"{(group['RACE'] == 'WHITE').sum()} ({(group['RACE'] == 'WHITE').mean()*100:.1f}%)",
        })

    table = pd.DataFrame(rows).set_index("ARM").T
    table.index.name = f"Baseline Characteristic (Population: {population_flag}=Y)"
    return table


if __name__ == "__main__":
    adsl = pd.read_csv("data/output/adsl.csv")
    table1 = build_table1(adsl)
    print(table1)
    table1.to_csv("data/output/table1_baseline.csv")
