"""Predict new company profiles. Owner: Simon Liang (stage 2)."""

from pathlib import Path
from .contracts import CompanyProfile, RiskPrediction


def predict_companies(
    companies: list[CompanyProfile],
    model_dir: Path,
    threshold_path: Path,
) -> list[RiskPrediction]:
    """TODO: reuse fitted preprocessing and return one prediction per company.

    Preserve input order and IDs. Validate CompanyProfile.features keys.
    Build rows in FEATURE_COLUMNS order, independent of dictionary order.
    Check schema and registry hash against saved artifacts.
    Read the validation-selected threshold artifact and check model compatibility.
    Include intercept, linear score, imputed-feature flags, and log-odds
    contributions. Do not fit or update anything during prediction.
    """
    raise NotImplementedError("Simon: implement predictions and contributions.")
