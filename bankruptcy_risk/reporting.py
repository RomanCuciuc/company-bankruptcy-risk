"""Demonstration input and PDF output. Owner: Roman.

Use ReportLab for document layout and matplotlib for result figures.
Do not produce fake predictions while the model is not implemented.
"""

from pathlib import Path
from .contracts import CompanyProfile, RiskPrediction


def load_company_profiles(csv_path: Path) -> list[CompanyProfile]:
    """TODO: validate and load raw financial values from the documented demo CSV schema.

    The checked-in template intentionally contains no invented financial data.
    Require all DEMO_COLUMNS; reject missing/unknown/duplicate columns.
    Blank measurements become None; missing feature columns are errors.
    Reject an empty input file with a clear message.
    """
    raise NotImplementedError("Roman: implement demonstration input loading.")


def generate_pdf_report(
    companies: list[CompanyProfile],
    predictions: list[RiskPrediction],
    output_path: Path,
    model_metadata: dict,
    evaluation_metrics: dict | None = None,
) -> Path:
    """TODO: create the English PDF described in docs/PDF_REPORT_SPEC.md.

    Check IDs/counts align. Include source-unit financial values, estimated probability,
    threshold and warning, and log-odds contributions. Add evaluation only
    when genuine metrics are supplied. Show top contributions in the summary
    and all 50 values/contributions in an appendix. Return the created PDF path.
    """
    raise NotImplementedError("Roman: implement PDF report generation.")
