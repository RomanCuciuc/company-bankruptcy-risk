"""Shared schema and result structures; no model functionality is implemented."""

import json
from dataclasses import dataclass, field
from pathlib import Path

# One authoritative ordered registry; do not maintain another list in modules.
FEATURE_REGISTRY_PATH = Path(__file__).resolve().parents[1] / "config/features.json"
FEATURE_SCHEMA = json.loads(FEATURE_REGISTRY_PATH.read_text(encoding="utf-8"))
SCHEMA_VERSION = FEATURE_SCHEMA["schema_version"]
FEATURE_SPECS = tuple(FEATURE_SCHEMA["features"])
FEATURE_COLUMNS = tuple(item["name"] for item in FEATURE_SPECS)
SOURCE_COLUMNS = tuple(item["source_column"] for item in FEATURE_SPECS)
FEATURE_MAPPING = dict(zip(SOURCE_COLUMNS, FEATURE_COLUMNS))
TARGET_COLUMN = "bankrupt"
PREPARED_COLUMNS = ("source_row_id", *FEATURE_COLUMNS, TARGET_COLUMN)
DEMO_COLUMNS = (
    "company_id", "company_name", "source_row_id",
    *FEATURE_COLUMNS, "observed_bankruptcy",
)


@dataclass(frozen=True)
class CompanyProfile:
    """Raw financial values keyed by every name in FEATURE_COLUMNS.

    Preserve source units (ratios, days, log assets); do not pre-standardize.
    Every feature key is required; a missing measurement is None.
    Reject unknown keys and serialize in FEATURE_COLUMNS order, never dict order.
    source_row_id and observed_bankruptcy are metadata, not estimator inputs.
    Input validation is a future implementation task.
    """

    company_id: str
    company_name: str
    features: dict[str, float | None]
    source_row_id: str | None = None
    observed_bankruptcy: int | None = None


@dataclass(frozen=True)
class RiskPrediction:
    """Model output, before PDF formatting.

    feature_contributions contains beta_j * standardized_x_j in FEATURE_COLUMNS
    order. These sum with the intercept to linear_score (log-odds), not to the
    probability. warning is probability >= threshold.
    """

    company_id: str
    probability: float
    threshold: float
    warning: bool
    linear_score: float
    intercept: float
    feature_contributions: dict[str, float] = field(default_factory=dict)
    imputed_features: tuple[str, ...] = ()
