# Company Bankruptcy Risk

This project estimates whether a company may go bankrupt within the following year. It reads 64 financial indicators for each company from a CSV file and produces a probability, a bankruptcy warning, and charts explaining the prediction.

The application uses a trained **XGBoost** binary classification model, which combines decision trees to recognize patterns in financial data. A warning is issued when the estimated probability reaches the saved threshold (currently **32.95%**). This threshold was selected using validation data to balance finding bankrupt companies and avoiding false alarms.

Training data comes from the [UCI Polish Companies Bankruptcy dataset](https://doi.org/10.24432/C5F600). The dataset contains 64 financial indicators and recorded bankruptcy outcomes, with forecasting horizons from one to five years. This project uses only the `year = 5` case, where the outcome is measured **one year after the financial observation**. Training, validation, and testing use separate data partitions. Predictions are estimates and can be wrong.

## First-time setup

Install Python and open a terminal in the project folder. Create a local environment and install the dependencies once on each computer.

**Windows:**

```powershell
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**macOS / Linux:**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
chmod +x run_predictions.command run_predictions.sh run_report.command run_report.sh
```

The project was tested on Windows with Python 3.14.4. The macOS launchers have not been tested on macOS.

## Train the model

A trained model is included, so you can skip this step to run predictions.

To train a new model, use a separate copy of the project and move `bankruptcy_model/data_one_year` and `bankruptcy_model/output_tree_one_year` outside that copy first. The training script deliberately refuses to overwrite existing training outputs.

**Windows:**

```powershell
.venv\Scripts\python.exe -B scripts\train_one_year.py
```

**macOS / Linux:**

```bash
.venv/bin/python -B scripts/train_one_year.py
```

The script reads the data in `bankruptcy_model/data`, selects the one-year case, and trains XGBoost using `config/one_year_training.json`. It selects the warning threshold on validation data and evaluates the model on test data. The new model and evaluation results are saved in `bankruptcy_model/output_tree_one_year`.

## Run the application

After setup, double-click either launcher for your system:

| System | Launcher files |
| --- | --- |
| Windows | `run_predictions.bat` or `run_report.bat` |
| macOS | `run_predictions.command` or `run_report.command` |

On Linux, run `bash run_predictions.sh` or `bash run_report.sh` from the project folder. Both launchers generate the same CSV and PDF results.

The application loads the saved model and analyzes the five company profiles in `data/demo/companies.csv`. To analyze different companies, replace the rows in this file while keeping its column headers. Each company needs an ID, a name, and the 64 financial indicator columns (`Attr1` through `Attr64`). A header template is available in `data/demo/companies.template.csv`.

## Prediction results

Open the `reports` folder after a successful run:

- **`analysis.pdf`** — company probabilities and warnings, a comparison chart, and the financial indicators that contributed most to each prediction.
- **`company_predictions.csv`** — prediction results in a table for further analysis.

Each successful run replaces the previous contents of `reports` with the new results. Save any reports you want to keep elsewhere before running the application again. If input validation or report generation fails, the previous results remain available.
