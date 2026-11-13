# Shared interfaces and artifacts

The skeleton signatures are coordination contracts. They are not implemented.

## Prepared CSV
Exact column order is PREPARED_COLUMNS from contracts.py: source_row_id, then all 50 FEATURE_COLUMNS, then bankrupt (52 columns total). Expand names from config/features.json; do not write a placeholder into the CSV.

- source_row_id is unique within the original file and never used as a feature.
- All 50 feature columns contain raw numeric values in registry units. Missing values remain blank.
- bankrupt is an integer 0 or 1.
- Model input order is FEATURE_COLUMNS from contracts.py.
- Output files: data/processed/train.csv, validation.csv, test.csv.

## Split manifest
`data/processed/split_manifest.json` should record:
- schema version, ordered feature names, feature-registry SHA-256, source URL, raw SHA-256, and creation time;
- seed, requested proportions, stratification/grouping policy;
- row IDs and class counts for each partition;
- prepared-file hashes and the quality-summary path;
- duplicate/conflicting-label decisions and any exclusions.

## Demo CSV
Use data/demo/companies.template.csv as the exact 54-column header. Its order is DEMO_COLUMNS: company_id, company_name, source_row_id, all 50 FEATURE_COLUMNS, observed_bankruptcy.

company_id must be unique. company_name is a fictional display name. source_row_id and observed_bankruptcy are provenance/display metadata. Only the 50 financial values reach the estimator, in FEATURE_COLUMNS order. The report command rejects empty input; it must not generate random profiles.

## CompanyProfile contract
CompanyProfile stores company_id, company_name, features, and optional source_row_id / observed_bankruptcy metadata. features is a dict[str, float | None] with exactly the FEATURE_COLUMNS keys. Do not rely on insertion order. The future loader rejects unknown, duplicate or missing CSV columns, malformed values, NaN/infinity, duplicate company IDs, and invalid outcome labels. Blank measurements map to None; an absent column is not a blank measurement.

## Model handoff
- build_preprocessor() returns an unfitted transformer.
- build_pipeline(config_path) returns an unfitted preprocessing/classifier pipeline.
- train_model(train_csv, model_dir, config_path) fits training data only and returns the saved pipeline path.
- load_model(model_dir) loads the trusted complete pipeline.
- predict_companies(companies, model_dir, threshold_path) returns RiskPrediction values in input order.

Model directory:
```text
artifacts/model/pipeline.pkl
artifacts/model/metadata.json
```

The pipeline must include fitted imputation, scaling, and the classifier. Metadata must include schema/model version, feature-registry SHA-256, input order, horizon, class mapping, training-file hash, split-manifest hash, settings, package/Python versions, training timestamp, convergence status, and the pipeline hash. Use version-specific library parameters explicitly so that the baseline is unweighted and unregularized.

Prediction must reuse fitted transformations. Return probability in [0,1], not a percentage. warning is probability >= threshold. Each contribution is beta_j times standardized_x_j; the intercept plus contributions equals the linear score. Applying the sigmoid to that score gives the probability. Report contributions in log-odds units.

## Threshold handoff
`artifacts/threshold.json` records:
- schema version, feature-registry SHA-256, model/pipeline identity, validation-file hash;
- numeric threshold in [0,1], comparison rule >=;
- agreed criterion, constraints, tie-breaking rule, validation metrics;
- seed/settings and creation time.

No threshold is supplied in the scaffold. `TO_BE_AGREED` must cause validation to stop with a useful message. Refuse an artifact that belongs to a different model.

## Evaluation handoff
`reports/evaluation/metrics.json` includes model/split/threshold identities, test sample/class counts, precision, recall, binary log loss, and confusion counts TN/FP/FN/TP.

Fix matrix order: rows = actual [0,1], columns = predicted [0,1], giving [[TN,FP],[FN,TP]]. If no positive predictions exist, represent undefined precision as JSON null with an explanation. Never write NaN as JSON. Report recall's denominator/support. Handle probabilities near 0 or 1 numerically when computing log loss.

Also produce `reports/evaluation/confusion_matrix.png`. If adding further metrics, identify them explicitly.

## PDF handoff
load_company_profiles(csv_path) returns CompanyProfile objects.
generate_pdf_report(companies, predictions, output_path, model_metadata, evaluation_metrics=None) returns the generated PDF path.

Roman wires these functions into the CLI after their implementation. Validate matching IDs and counts, reject missing/corrupt model and threshold artifacts clearly, and create output folders deliberately. Never silently overwrite an input file. Do not fabricate probabilities when prerequisites are missing.

## Shared configuration
All owners read the same config/project.toml and canonical config/features.json. The config registry_file must resolve to FEATURE_REGISTRY_PATH; alternative registries require a coordinated schema change. Do not duplicate feature arrays in config or modules. Resolve paths relative to the repository root. The initial split is proposed as 60/20/20 with seed 42. Simon documents the threshold criterion before validation-based selection. Roman maintains the shared interface/configuration files using the stage owners' documented settings.


## Schema v2 migration
The first four input names remain unchanged, but the contract now requires 50 features. Rebuild any v1 prepared data and retrain the complete pipeline before creating matching thresholds. Inference rejects mismatched schema versions, registry hashes, feature names, and feature order. No legacy four-input adapter or default-zero padding is provided.
