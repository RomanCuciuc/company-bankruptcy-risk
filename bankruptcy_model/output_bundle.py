#Publish a matching CSV/PDF pair, replacing only the reports directory.
from pathlib import Path
import tempfile
from .inference import ROOT, analyze
from .pdf_report import generate_analysis_pdf

def run_bundle(companies_path, model_dir, output, command):
    reports = ROOT / "reports"
    dev = ROOT / ".dev_artifacts"

    if reports.is_symlink() or dev.is_symlink():
        raise ValueError("Reports and development directories must not be symbolic links.")

    if not reports.resolve().is_relative_to(ROOT.resolve()) or not dev.resolve().is_relative_to(ROOT.resolve()):
        raise ValueError("Output directories must stay inside the project.")

    expected_suffix = ".pdf" if command == "report" else ".csv"

    if output.suffix.lower() != expected_suffix or output.parent.resolve() != reports.resolve():
        raise ValueError(f"--output must be a {expected_suffix} file directly inside {reports}.")

    if companies_path.resolve().is_relative_to(reports.resolve()) or model_dir.resolve().is_relative_to(reports.resolve()):
        raise ValueError("Keep input companies and models outside reports; reports is replaced on each run.")

    csv_name = output.name if command == "analyze" else "company_predictions.csv"
    pdf_name = output.name if command == "report" else "analysis.pdf"

    companies, results, pipeline = analyze(companies_path, model_dir)
    dev.mkdir(exist_ok=True)

    # TemporaryDirectory cleanup is restricted to this verified project directory.
    with tempfile.TemporaryDirectory(prefix="publish-", dir=dev) as directory:
        staging = Path(directory) / "next"
        previous = Path(directory) / "previous"
        staging.mkdir()
        results.to_csv(staging / csv_name, index=False, encoding="utf-8")
        generate_analysis_pdf(companies, results, pipeline, staging / pdf_name)

        if reports.exists():
            reports.rename(previous)
        try:
            staging.rename(reports)
        except OSError:
            if previous.exists():
                previous.rename(reports)
            raise
    print(f"One-year analysis | {len(results)} companies | warning threshold {pipeline['threshold']:.2%}")
    for _, row in results.iterrows():
        name=str(row.company_name).replace("\n"," ").replace("\r"," ")
        print(f"{name}: {row.probability:.2%} | warning {'YES' if row.predicted_class else 'NO'}")
    print(f"CSV: {reports / csv_name}")
    print(f"PDF: {reports / pdf_name}")
    return 0
