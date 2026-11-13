# Dataset and fixed feature mapping

Source: [UCI Polish Companies Bankruptcy](https://archive.ics.uci.edu/dataset/365/polish+companies+bankruptcy+data).  
Citation: Tomczak, S. (2016). Polish Companies Bankruptcy [Dataset]. UCI Machine Learning Repository. DOI: [10.24432/C5F600](https://doi.org/10.24432/C5F600).  
Data license: Creative Commons Attribution 4.0 International (CC BY 4.0).

Use only `5year.arff`: financial observations from the fifth year with an outcome one year later. Do not confuse its filename with a five-year prediction horizon or merge other horizons into this experiment.

The published raw file has 5,910 observations, including 410 bankruptcies and 5,500 other outcomes, 64 financial features, and a class label. Recheck the downloaded file and record its checksum. Counts may change after documented cleaning; keep both raw and processed counts.

## Required model inputs
The fixed schema contains **50 financial indicators**, selected from the 64 raw attributes. The authoritative ordered mapping and source-unit definitions are in [config/features.json](../config/features.json). See [FEATURES.md](FEATURES.md) for the complete readable list and all 14 exclusion reasons.

The original Attr1, Attr2, Attr4, Attr6 remain first with their existing names. The remaining 46 follow numeric source-column order. All modules import registry-derived constants from contracts.py; do not maintain private feature lists.

This is a source-definition and project-scope selection, not an empirically optimal subset. No labels, validation scores, or test results were used to choose it. Abhilash checks missingness and data quality during his stage and reports problems without silently replacing features.

Target: raw `class`, mapped to integer `bankrupt`. 1 means bankruptcy in the one-year horizon. 0 means no bankruptcy in that horizon.

## Data checks
- Read ARFF missing markers as missing values, not strings or zeros.
- Preserve source units. For ratios, 0.05 means 5%, not 5; days and log assets must not be formatted as percentages. Do not log Attr29 again.
- Negative profit/retained-earnings ratios and leverage above one can be legitimate.
- Check non-finite values, extreme values, exact duplicate records, and identical input profiles with conflicting labels.
- Keep identical input profiles together across partitions to prevent overlap. Record the policy and any class-balance compromise.
- Assign `source_row_id` before cleaning (for example, the 1-based ARFF data-row index).
- Original rows are financial observations. Do not assume every row is a different company without evidence.
- Record raw counts, missingness, label distribution, dropped/grouped rows, file hashes, and split counts.
- No global imputation, standardization, clipping, data-driven feature selection, or synthetic resampling before splitting.
- Any learned transformation is fitted inside the training pipeline.

## Demonstration data
Use real 50-feature profiles from the finalized held-out data and attach fictional names. Preserve all 50 measurements from the same observation. Prefer complete observations; otherwise preserve missing values and disclose pipeline imputation, never invent values. Keep the source row ID. If known, retain the observed outcome as metadata.

Select demo cases only after the final model/evaluation is frozen. Five examples illustrate behavior and do not establish accuracy. Manually changed values must be labelled synthetic scenarios, not real company data.

## Quality and model handoff
Record per-feature missingness/non-finite counts and units for every selected column. The raw archive has not been re-downloaded or profiled as part of this schema update; the stage-1 download, checksum, counts, and quality checks remain required.

The 50 indicators are not independent measurements. Simon checks training-only collinearity, rank and convergence, preserves all columns, and records limitations. An all-missing training column stops fitting with a clear error because no training median exists. Constant columns retain their positions with an explicit scaling policy. Any required change to the agreed unregularized baseline is a team decision, not a hidden fallback.
