
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="CS 542 ML: company bankruptcy risk.",
        epilog="Both analyze and report generate matching CSV and PDF results without training."
    )

    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("status", help="Show available application functionality.")

    for command, filename in (("analyze", "company_predictions.csv"), ("report", "analysis.pdf")):
        child = commands.add_parser(command, help="Analyze companies and generate CSV and PDF results.")
        child.add_argument("--companies", type=Path, default=ROOT / "data/demo/companies.csv")
        child.add_argument("--model-dir", type=Path, default=ROOT / "bankruptcy_model/output_tree_one_year")
        child.add_argument("--output", type=Path, default=ROOT / "reports" / filename, help="Primary output filename inside reports; the companion output is also generated.")
        child.add_argument("--overwrite", action="store_true", help="Compatibility flag; successful runs always replace previous reports.")
        #child.add_argument("--add", action="store_true", help="Compatibility flag")
    return parser

def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)


    if args.command == "status":
        print("Ready: saved one-year XGBoost with 64 financial indicators.")
        print("Commands: analyze and report. Both generate CSV and PDF from one prediction run.")
        return 0
    try:
        from .output_bundle import run_bundle
        return run_bundle(args.companies, args.model_dir, args.output, args.command)
    except ImportError as exc:
        print(f"Error: missing runtime dependency ({exc}). Run with the project .venv Python.", file=sys.stderr)
        return 2
    except (ValueError, OSError, UnicodeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
