# Team contribution workflow

1. Follow your stage and file ownership in docs/TEAM_PLAN.md.
2. Work on a short branch such as feature/data-preparation, feature/model, or feature/pdf-report.
3. Keep each task or pull request focused on your stage's deliverable.
4. Follow the input/output contract in docs/INTERFACES.md.
5. Implement meaningful checks for your own work and record the commands and actual results.
6. Deliver the files, usage instructions, provenance, and limitations needed by the next stage.
7. A teammate review is optional; it is not an assigned stage or a requirement to repeat another participant's checks.

## Ownership

- Abhilash owns dataset acquisition, validation, preparation, and splitting.
- Simon owns preprocessing, model implementation, training runs, threshold selection, prediction, and evaluation.
- Roman owns the console application, demonstration profiles, PDF reporting, documentation of the user workflow, and integration.

Roman maintains shared contracts, config/features.json, and configuration. Discuss interface or dependency changes before implementation; keep all 50 agreed inputs and the order in config/features.json. If an upstream artifact does not meet its contract, report the issue to its owner rather than taking over that implementation.

## Dependencies

Explain and agree on new dependencies before adding them. The approved initial runtime packages are in requirements.txt. Standard-library unittest is sufficient to start. Record a tested environment before recorded experiments.

## Experiment discipline

Simon fits imputation, scaling, and model coefficients only on training data, selects a warning threshold on validation data, and freezes settings before final test evaluation. If test results guide further changes, disclose that the test set has become part of development.

Do not invent performance figures, alter labels to improve a demonstration, or present placeholder probabilities as model output.

## Generated files

Raw data, prepared data, models, reports, and demonstration values are ignored by Git. Each stage owner supplies instructions to reproduce their outputs. Commit configuration, provenance instructions, and the tested dependency lock file. Share submission artifacts separately through the team's agreed process.
