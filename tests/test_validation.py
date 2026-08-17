"""
Tests for the validation and traceability layer, using the small
simulated dataset so this runs without needing the real CDISC Pilot
download. Extend with tests against the CDISC Pilot reference output once
downloaded (see README) -- that's the real correctness bar, this is a
starting sanity check.
"""
import pandas as pd
import pytest

from src.simulate_raw_data import (
    simulate_raw_demographics, simulate_raw_exposure, simulate_raw_ae,
)
from src.sdtm.dm_domain import build_dm
from src.sdtm.ae_domain import build_ae
from src.sdtm.ex_domain import build_ex
from src.adam.adsl import build_adsl
from src.adam.adae import build_adae
from src.validation.sdtm_checks import (
    check_referential_integrity, check_no_duplicate_seq,
)
from src.validation.traceability import (
    check_adae_ae_traceability, check_trtemfl_recomputation,
)


@pytest.fixture(scope="module")
def built_domains():
    raw_dm = simulate_raw_demographics(n=30, seed=99)
    raw_ex = simulate_raw_exposure(raw_dm, seed=99)
    raw_ae = simulate_raw_ae(raw_dm, raw_ex, seed=99)

    dm = build_dm(raw_dm)
    ex = build_ex(raw_ex, dm)
    ae = build_ae(raw_ae, dm)
    adsl = build_adsl(dm, ex)
    adae = build_adae(ae, adsl)
    return {"dm": dm, "ex": ex, "ae": ae, "adsl": adsl, "adae": adae}


def test_no_orphan_usubjid_in_ae(built_domains):
    issues = check_referential_integrity(built_domains["ae"], built_domains["dm"], "AE")
    assert issues == []


def test_aeseq_unique_per_subject(built_domains):
    issues = check_no_duplicate_seq(built_domains["ae"], "AE", "AESEQ")
    assert issues == []


def test_adae_traces_to_ae(built_domains):
    issues = check_adae_ae_traceability(built_domains["adae"], built_domains["ae"])
    assert issues == []


def test_trtemfl_matches_recomputation(built_domains):
    issues = check_trtemfl_recomputation(built_domains["adae"])
    assert issues == []


def test_adsl_saffl_matches_ex_presence(built_domains):
    adsl = built_domains["adsl"]
    ex = built_domains["ex"]
    treated_subjects = set(ex["USUBJID"])
    for _, row in adsl.iterrows():
        expected_flag = "Y" if row["USUBJID"] in treated_subjects else "N"
        assert row["SAFFL"] == expected_flag
