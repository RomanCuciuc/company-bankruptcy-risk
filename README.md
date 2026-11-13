# Company Bankruptcy Risk
**CS 542 ML**  
Team: Simon Liang, Roman Cuciuc, Abhilash Rao Taniparthi

A five-day educational project to estimate a company's probability of bankruptcy within one year using 50 financial indicators and binary logistic regression.

## Current status: scaffold only
This repository contains module boundaries, function signatures, configuration, data templates, dependencies, and a team work plan. Downloading data, preprocessing, training, prediction, evaluation, and PDF generation are **not implemented**. The command-line help and status command work. Operational commands deliberately exit with an explicit "not implemented" message.

No dataset, trained model, predictions, or finished PDF report is included.

## Start here
1. Read [the team work plan](docs/TEAM_PLAN.md) and confirm the three sequential stages.
2. Read [the dataset specification](docs/DATASET.md) and [shared interfaces](docs/INTERFACES.md).
3. Review [the PDF report specification](docs/PDF_REPORT_SPEC.md).
4. Implement your assigned modules and use a pull request for integration.

Abhilash prepares the dataset. Simon implements, trains, and evaluates the model. Roman delivers the console application, demonstration inputs, and PDF report. Each participant checks their own stage and hands over a completed result.

## Run the scaffold
From this repository directory, using Python 3.11 or newer:

```text
python -B main.py --help
python -B main.py status
python -B main.py report --help
```

These commands use only the Python standard library. Python 3.12 is a reasonable starting environment for the future implementation; verify the approved scientific packages together before training.

## Future environment setup
The team approved the packages in `requirements.txt`. They have not been installed by the scaffold creation step.

Windows PowerShell:
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

macOS / Linux:
```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Use another agreed Python 3.11+ environment if necessary. Requirements are deliberately not version-pinned until the team tests an environment. Before the first recorded experiment, commit a tested `requirements.lock.txt` generated from a clean project environment and record the Python version. Subsequent participants should install from that lock file.

## Planned workflow
These are future commands, not working implementations:
```text
python main.py download
python main.py prepare
python main.py train
python main.py validate
python main.py evaluate
python main.py report --companies data/demo/companies.csv --output reports/analysis.pdf
```

The CLI uses repository-relative defaults, regardless of the caller's working directory. Inspect each command with `--help`. Optional overrides let team members connect their modules without changing shared paths.

## Fixed project scope
- Data: UCI Polish Companies Bankruptcy, `5year.arff`, one-year outcome.
- Inputs: 50 fixed UCI indicators ordered by config/features.json; see [the complete list and selection rationale](docs/FEATURES.md). The original Attr1, Attr2, Attr4, Attr6 remain first.
- Target: 1 = bankruptcy within the horizon, 0 = no bankruptcy within the horizon.
- Model: ordinary binary logistic regression, no interaction terms, no class weights, no regularization in the agreed baseline.
- Preprocessing: training-only median imputation and standardization.
- Output: estimated probability, validation-selected warning, and contributions to the linear score.
- Interface: a console application that creates a PDF analysis report.
- Demonstration: five fictional names attached to complete real financial profiles excluded from training.
- Evaluation: precision, recall, confusion matrix, and log loss. Report actual results rather than a promised accuracy.

All 50 feature columns are required; missing measurements remain blank until training-fitted imputation. Do not remove or rename inputs. Additions require team agreement and a new schema version. Schema v2 replaces the four-input v1 contract; any v1 datasets/models must be regenerated, not padded with zeros. More inputs do not guarantee better accuracy.

## Repository layout
```text
main.py                    Console entry point
bankruptcy_risk/
  cli.py                   Command routing and integration
  contracts.py             Shared column names and result structures
  data.py                  Download, validation, and splitting stubs
  preprocessing.py         Training-only preprocessing stub
  model.py                 Model construction, fitting, and persistence stubs
  prediction.py            New-company prediction and contribution stubs
  evaluation.py            Threshold selection and evaluation stubs
  reporting.py             Demo-input loading and PDF reporting stubs
config/project.toml        Shared initial experiment settings
config/features.json       Canonical ordered registry of all 50 inputs
data/raw/                  Downloaded original data (ignored by Git)
data/processed/            Prepared train/validation/test data (ignored)
data/demo/                 Real demo profiles and an empty CSV template
artifacts/                 Model, metadata, threshold, and provenance (ignored)
reports/                   Generated PDF/JSON/figures (ignored)
docs/                      Work plan, contracts, dataset and report specifications
tests/                     Acceptance-test plan for future implementations
.github/                   Task and pull-request templates
```

## GitHub handoff
This directory is ready to become the repository root. No Git repository, remote, commit, upload, or dependency installation has been created automatically. Keep the original data, generated models, environments, and reports out of Git. Do not commit private credentials.

The software license has not been selected by the team. The dataset has its own CC BY 4.0 license; see [DATASET.md](docs/DATASET.md).
