"""Console structure only. Business commands are intentionally not implemented.

Owner: Roman (application and integration).
Wire each command to its module after the relevant handoff is complete.
"""

import argparse
from pathlib import Path
from .contracts import FEATURE_COLUMNS, SCHEMA_VERSION

ROOT = Path(__file__).resolve().parents[1]
OWNERS = {
    "download": "Abhilash: bankruptcy_risk/data.py",
    "prepare": "Abhilash: bankruptcy_risk/data.py",
    "train": "Simon: bankruptcy_risk/model.py",
    "validate": "Simon: bankruptcy_risk/evaluation.py",
    "evaluate": "Simon: bankruptcy_risk/evaluation.py",
    "report": "Roman: bankruptcy_risk/reporting.py and cli.py",
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="CS 542 ML: company bankruptcy risk (scaffold only).",
        epilog="Help and status work. Data/model/report commands are not implemented.",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("status", help="Show the implementation status.")
    descriptions = {
        "download": "Download the UCI dataset (planned).",
        "prepare": "Validate, select features, and create fixed splits (planned).",
        "train": "Fit and save the preprocessing/model pipeline (planned).",
        "validate": "Select a warning threshold on validation data (planned).",
        "evaluate": "Evaluate the frozen model on the test set (planned).",
        "report": "Analyze company profiles and generate a PDF (planned).",
    }
    for command, description in descriptions.items():
        child = commands.add_parser(command, help=description, description=description)
        child.add_argument(
            "--config", type=Path, default=ROOT / "config/project.toml",
            help="Shared TOML configuration file.",
        )
        if command == "download":
            child.add_argument("--destination", type=Path, default=ROOT / "data/raw")
        elif command == "prepare":
            child.add_argument("--input", type=Path, default=ROOT / "data/raw/5year.arff")
            child.add_argument("--output", type=Path, default=ROOT / "data/processed")
        elif command == "train":
            child.add_argument("--train", type=Path, default=ROOT / "data/processed/train.csv")
            child.add_argument("--model-dir", type=Path, default=ROOT / "artifacts/model")
        elif command in ("validate", "evaluate"):
            split = "validation" if command == "validate" else "test"
            child.add_argument("--data", type=Path, default=ROOT / f"data/processed/{split}.csv")
            child.add_argument("--model-dir", type=Path, default=ROOT / "artifacts/model")
            child.add_argument("--threshold", type=Path, default=ROOT / "artifacts/threshold.json")
            if command == "evaluate":
                child.add_argument("--output-dir", type=Path, default=ROOT / "reports/evaluation")
        elif command == "report":
            child.add_argument("--companies", type=Path, default=ROOT / "data/demo/companies.csv")
            child.add_argument("--model-dir", type=Path, default=ROOT / "artifacts/model")
            child.add_argument("--threshold", type=Path, default=ROOT / "artifacts/threshold.json")
            child.add_argument("--output", type=Path, default=ROOT / "reports/analysis.pdf")
            child.add_argument("--metrics", type=Path, help="Optional real evaluation metrics JSON.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "status":
        print("Scaffold only: no data processing, trained model, or PDF generator.")
        print(f"Fixed inputs: {len(FEATURE_COLUMNS)} financial indicators. Horizon: one year.")
        print(f"Schema: v{SCHEMA_VERSION}. Registry: config/features.json")
        print("Next steps and ownership: docs/TEAM_PLAN.md")
        return 0
    # TODO (Roman): call the assigned module once its owner completes the stage handoff.
    parser.exit(
        status=2,
        message=(
            f"Not implemented: {args.command}. Owner: {OWNERS[args.command]}.\n"
            "See docs/TEAM_PLAN.md and docs/INTERFACES.md. No output was generated.\n"
        ),
    )
