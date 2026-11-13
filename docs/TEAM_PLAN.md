# Three stages, three owners

**Status: proposed work allocation for the team to confirm.**

The delivery sequence is **Abhilash: data -> Simon: trained and evaluated model -> Roman: console application and PDF report**. Each participant implements, checks, documents, and completes their own stage. No participant is assigned to audit another participant's code or repeat their experiments.

Roman's initial repository/scaffold setup is already complete. Publishing the repository is a setup task before the three delivery stages.

## Ownership at a glance

| Stage | Sole owner | Main files | Finished output |
| --- | --- | --- | --- |
| 1. Dataset preparation | Abhilash Rao Taniparthi | bankruptcy_risk/data.py; data/raw/; data/processed/; docs/DATASET.md | Documented raw data, reproducible train/validation/test files, and their provenance manifest |
| 2. Model development and experiment | Simon Liang | bankruptcy_risk/preprocessing.py; model.py; prediction.py; evaluation.py; artifacts/; reports/evaluation/ | Trained pipeline, matching threshold, prediction function, and final metrics |
| 3. Application and demonstration | Roman Cuciuc | main.py; bankruptcy_risk/cli.py; reporting.py; data/demo/; reports/analysis.pdf; README.md | Working console command, five demonstration profiles, and an English PDF report |

## Stage 1: Abhilash prepares the data

**Input:** the chosen UCI dataset and the fixed feature contract.

Abhilash will:
1. Download the original archive and identify 5year.arff, which has a one-year outcome horizon.
2. Map all 50 source columns using config/features.json and map the target to 0/1. Keep the original Attr1, Attr2, Attr4, Attr6 first. Feature selection is already fixed; do not independently choose another subset.
3. Check types, labels, missing values, duplicates, conflicting labels, and suspicious numeric values. Document decisions and preserve the original file.
4. Create reproducible training, validation, and test partitions using the documented split settings. Keep identical feature profiles together across partitions.
5. Preserve raw financial values in source units, missing values, and source row IDs. Learned imputation and scaling belong to Simon's stage.
6. Write a concise dataset description, quality summary, provenance manifest, and instructions for reproducing the preparation.

**Handoff to Simon:**
- data/processed/train.csv
- data/processed/validation.csv
- data/processed/test.csv
- data/processed/split_manifest.json and the quality summary
- Dataset source, hashes, column mapping, preparation command, and known limitations

**Stage is complete when:** Abhilash has checked that the files follow the shared schema, the partitions do not overlap under the chosen grouping policy, and preparation is reproducible. Simon can begin the model experiment using these files directly.

Abhilash's stage ends with prepared data. Training, model tuning, and model evaluation are all Simon's responsibility.

## Stage 2: Simon delivers a complete model

**Input:** Abhilash's prepared data and manifest.

Simon will:
1. Implement training-only median imputation and standardization.
2. Implement ordinary binary logistic regression and the training function, matching the agreed unweighted, unregularized loss and all 50 inputs.
3. Run training himself, check convergence and training-only collinearity/rank diagnostics, and fix problems in his implementation. Do not silently remove columns or add regularization; document a necessary method change for agreement before proceeding.
4. Document a threshold-selection criterion before tuning. Choose the threshold using validation data, and make any model-development decisions using training/validation data.
5. Freeze the model/settings/threshold, then evaluate on the test partition. Produce precision, recall, log loss, and the confusion matrix, with explicit handling of undefined metrics.
6. Save the complete fitted pipeline, metadata, and compatible threshold. Record the environment and data provenance.
7. Provide the prediction function, including probabilities, warnings, and contributions to the linear score. Check saved/loaded prediction consistency and the contribution calculation himself.

**Handoff to Roman:**
- artifacts/model/pipeline.pkl and metadata.json
- artifacts/threshold.json for the same model
- Implemented predict_companies function and a minimal usage example
- reports/evaluation/metrics.json and confusion_matrix.png
- The unchanged held-out profiles and provenance references from stage 1, forwarded for the demonstration
- Training/inference instructions and known limitations

**Stage is complete when:** Simon can train, save, reload, predict, and report final metrics reproducibly. Roman can call the supplied prediction function without implementing training or selecting a threshold.

Evaluation is part of Simon's model stage, not a separate review by Abhilash or Roman. If test results influence subsequent development, Simon discloses that the earlier test is no longer independent. No target accuracy or predetermined demo probabilities are required.

## Stage 3: Roman delivers the application and PDF

**Input:** Simon's completed model package, metrics, prediction interface, and held-out profiles.

Roman will:
1. Wire the modules into the console commands and provide clear input/error messages.
2. Select five real 50-feature profiles from the supplied held-out data after Simon freezes the experiment, attach fictional names, and preserve source IDs and known outcomes.
   Prefer observations with all 50 measurements available; otherwise preserve blanks and disclose imputation. Do not fill missing values by hand or require predetermined probabilities.
3. Implement demonstration CSV loading and invoke Simon's prediction function.
4. Generate the English PDF: financial indicators (full 50-value appendix), estimated probabilities, warnings, indicator contributions, and genuine evaluation results when supplied.
5. Check his input handling, integration, output formatting, and PDF rendering. Verify that the PDF faithfully displays the supplied prediction objects.
6. Document installation and execution, and prepare the final console/PDF demonstration.

**Final deliverable:** a documented command that creates reports/analysis.pdf from the saved model and demonstration CSV, plus the finished demonstration inputs.

**Stage is complete when:** Roman can run the application using the handed-over artifacts and produce a readable PDF containing every selected company and the actual calculated results.

Roman consumes Simon's final model and metrics. He does not retrain it, retune its threshold, or conduct a second model evaluation. Checking the application's own wiring and PDF output is part of Roman's implementation work.

## Working rules

- **One owner per stage:** each owner fixes and verifies their own implementation.
- **Two handoffs:** stage 1 passes to stage 2; stage 2 passes to stage 3. Each package contains the artifacts, usage instructions, provenance, and known limitations needed next.
- **No cross-review duty:** a teammate review or repeat evaluation is not a completion requirement. Each owner records their own checks with their delivery.
- **Upstream defects:** if an input is missing or violates the agreed interface, report the specific issue to its owner. The owner fixes their stage; ownership does not move downstream.
- **Stable shared interfaces:** retain all 50 features and documented schemas. Roman maintains contracts.py, config/features.json, config/project.toml, and docs/INTERFACES.md as integration files. Abhilash supplies data/split settings; Simon supplies model/decision/evaluation settings; Roman records agreed interface changes in one place.
- **No silent scope changes:** new features, algorithms, libraries, or schema changes are separate team decisions. Keep one model and a fixed 50-input schema.
- **Generated artifacts:** reproduce them locally using the supplied instructions; keep raw data, models, and reports out of Git under the existing ignore rules.

## Suggested five-day sequence

| Time | Work |
| --- | --- |
| Before day 1 | Roman publishes the scaffold and records the agreed interfaces |
| Day 1 | Abhilash completes the dataset stage and hands it to Simon |
| Days 2-3 | Simon implements, trains, validates, evaluates, and hands the model package to Roman |
| Days 4-5 | Roman completes the console/PDF application and prepares the demonstration |

This is a sequence of delivery responsibilities, not a claim that the three stages require identical effort. Simon has the largest technical stage, so keep it to one model, the fixed 50 inputs, and a limited validation procedure. Each owner may prepare their own code from the existing contracts while awaiting an upstream artifact; completed stages are handed over in the order above.

## Final presentation

- **Roman:** problem, relevance, expected output, and the working application/PDF demonstration.
- **Simon:** selected features, mathematics, model implementation, training, and measured performance.
- **Abhilash:** dataset source, observations and labels, data quality, and preparation/splitting procedure.

Each participant presents their own work. This updates the earlier presentation allocation so that development and presentation ownership agree.

## Decisions to record before their stage needs them

1. Team: confirm this proposed allocation and the delivery dates.
2. Abhilash: document the initial 60/20/20 split, seed 42, and duplicate grouping policy, or raise a necessary change before preparing the partitions.
3. Simon: document the validation threshold criterion and any constraints before threshold selection.
4. Each owner: record the environment used for their stage; keep one tested dependency lock file for the project.
5. Team: choose a software license if desired.
