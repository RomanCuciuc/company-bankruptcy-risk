# Future verification plan

No model tests have been implemented and no predictive performance is claimed. Each owner adds meaningful tests for their own implementation. No participant is assigned to repeat another participant's checks. Standard-library unittest is sufficient initially.

## Stage 1: Abhilash checks data preparation
- Exactly 50 unique source/name mappings, retaining Attr1/Attr2/Attr4/Attr6 first; definitions/order match config/features.json.
- Prepared/demo columns expand from shared constants, and targets are 0/1.
- Missing markers, finite numeric checks, and legitimate negative/above-one ratios.
- Stable row IDs, reproducible splits, disjoint partitions, and duplicate-group separation.
- Preserved raw and processed counts/provenance.

## Stage 2: Simon checks his model and experiment

### Model behavior
- Imputation/scaling statistics come only from training rows.
- All-missing training columns fail clearly; constant-column handling preserves all 50 positions.
- Check training-only rank/collinearity and convergence; never silently remove a feature.
- Saved and reloaded pipelines give matching probabilities.
- Reordering CompanyProfile.features keys does not change predictions; missing/unknown keys fail clearly.
- Input feature order stays fixed; metadata never enters the estimator.
- Registry hashes/schema versions match artifacts; v1 four-input artifacts are rejected.
- Intercept plus contributions equals linear score; sigmoid(score) equals probability.
- Prediction never refits the pipeline.
- Check convergence and reject incompatible artifacts.

### Threshold selection and evaluation
- Hand-calculated confusion-matrix examples establish class ordering.
- Precision, recall, and log loss handle edge cases correctly.
- Threshold selection uses validation data and the agreed criterion.
- Undefined metrics are explicit; JSON contains no NaN.
- Final evaluation does not modify the model or threshold.

## Stage 3: Roman checks application and PDF output
- CLI passes paths and options to the correct functions.
- Empty/malformed input and missing artifacts produce clear errors.
- Company order/IDs remain aligned with predictions.
- PDF probabilities, warnings, units, all 50 values and contributions match supplied objects.
- Top 10 plus the remaining-contribution sum and intercept reconstruct the linear score.
- Open and visually inspect a real generated PDF for clipping and legibility.
- Smoke-test the documented workflow from a clean environment.

Do not create tests that require 100% accuracy or a predetermined probability for a particular company. Synthetic fixtures are acceptable for code tests when clearly distinguished from real demonstration data.
