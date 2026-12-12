# Company Bankruptcy Risk

This project was developed by Roman Cuciuc, Simon Liang, and Abhilash Rao Taniparthi for CS 542 ML, Group 9. It uses an XGBoost model to estimate a company's risk of bankruptcy within the following year from 64 financial indicators. The goal is to turn company financial data into a report that compares risks, identifies companies that trigger a warning, and explains the main factors behind each prediction.

The project includes a trained model and five example company profiles, so User can generate the first report after installing the dependencies. All paths below are relative to the main `company-bankruptcy-risk` folder.

## Preparing the project for the first run

Make sure Python is installed on computer. On Windows, double-click `install_dependencies.bat`. On macOS or Linux, open Terminal in the project folder and run `bash install_dependencies.sh`.

The installer creates a local `.venv` environment, downloads the packages listed in `requirements.txt`, and checks that they can be loaded. Internet access is required for this step. 

The project has been tested on Windows with Python 3.14.4. The macOS and Linux launchers are included but have not been tested on those systems.

## Choosing the companies to analyze

The application reads `data/demo/companies.csv`. This file contains five companies with fictional names and real financial profiles taken from historical test data. This can be used for the first run without changing anything.

To analyze other companies, add or replace rows in this CSV. Keep the existing column headers and supply the same financial metrics, definitions, and units for all 64 indicators, from `Attr1` through `Attr64`. Give each company a unique `company_id` and a `company_name`. If the actual bankruptcy outcome is unknown, leave `observed_bankruptcy` blank. This field is used to compare predictions with known outcomes and is not an input to the model.

## Running predictions

To analyze the company CSV with the saved model, double-click `run_report.bat` on Windows or `run_report.command` on macOS. On Linux, run `bash run_report.sh` from the project folder. The macOS launcher becomes executable during setup.

The application checks the input, calculates the predictions, and generates both a PDF report and a CSV results file. Wait for the terminal to display their locations. This launch does not train the model. If it reports an error, read the message in the terminal and correct the indicated input or setup problem before trying again.

## Finding and reading the results

After a successful run, open `reports/analysis.pdf`. This is the application's analysis report. It shows each company's estimated one-year bankruptcy probability and warning decision, compares the companies in a chart, and explains which financial indicators contributed most to each prediction. When a historical outcome is supplied, the report also shows it so compare the prediction with what actually happened.

The same run creates `reports/company_predictions.csv`, which contains the predictions and numerical contributions for further analysis. Use the PDF to review the results, and the CSV when the underlying numbers are needed.

Every successful run replaces the previous contents of `reports/`. Copy any reports to keep to another folder before running the application again. If input validation or report generation fails, the previous results remain available. The probabilities are model estimates and can be wrong.

## Training a new model and keeping previous versions

Double-click `run_training_and_report.bat` to retrain before generating the report on Windows or `run_training_and_report.command` on macOS. On Linux, run `bash run_training_and_report.sh`. This launch trains a fresh model, activates it after validation, and then analyzes the companies in the same `data/demo/companies.csv` file.

Training reads `train_raw.csv`, `val_raw.csv`, and `test_raw.csv` from `bankruptcy_model/data/`. These files come from the [UCI Polish Companies Bankruptcy dataset](https://doi.org/10.24432/C5F600). The script selects the `year = 5` case, whose outcome is measured one year after the financial observation, and saves the prepared data in `bankruptcy_model/data_one_year/`. The three partitions are used for learning, selecting the model and warning threshold, and evaluating performance.

Settings for the next training run are stored in `config/one_year_training.json`. The active trained version is always in `bankruptcy_model/output_tree_one_year/`. Its `model.json` contains the trained trees and weights, while `pipeline.json` contains the feature order, warning threshold, and model metadata. The folder also includes the saved training configuration in `training_settings.json` and evaluation results in `report.json`.

New training takes place in a temporary folder. Once validation succeeds, the previous active model and its prepared data move into `bankruptcy_model/model_history/`, inside a folder named with the UTC date and time. The new model takes its place in the active folder, which is where subsequent prediction runs always look. Failed training preserves the existing active model. Historical versions stay on computer and are excluded from Git.
