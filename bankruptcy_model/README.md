# Bankruptcy prediction: logistic regression baseline and tree model

Two models predict whether a company goes bankrupt (`class` = 1) from its
financial ratios (`Attr1` to `Attr64`, where `AttrN` is variable XN):

- **Baseline**: logistic regression on four ratios.
- **Final model**: gradient-boosted decision trees on all 64 ratios.

## Files

| File | What it does | Run order |
|---|---|---|
| `bankruptcy_simple.py` | Baseline: logistic regression on `Attr1`, `Attr2`, `Attr4`, `Attr6` | 1st |
| `data/` | The supplied `train_raw.csv`, `val_raw.csv`, `test_raw.csv` | Not run |

The two model scripts are independent; either can be run without the other.
The supplied `*_processed.csv` files are not used.

## How to run

Activate the conda environment, `cd` into this folder (bankruptcy_model), then:

```
python bankruptcy_simple.py
```
<!-- 
`make_splits.py` creates `data_602020/` and leaves `data/` untouched. Both
model scripts must point at the new folder; the line near the top of each
should read:


```python
DATA = "data_602020"
```
-->

## What each script writes

| Script | Folder | Files |
|---|---|---|
| `bankruptcy_simple.py` | `output/` | `pipeline.json` (saved model), `report.json` (diagnostics, metrics, checks) |

Each `pipeline.json` also records the data file hashes and the Python
environment. Re-running a script overwrites its own output folder.

## Data split

The supplied files were split 45% / 18% / 37%. 

## Methods

Both models use training data to fit, validation data to choose the threshold,
and test data once at the end.

**Threshold rule** (same for both, fixed in advance): choose the threshold that
maximises F1 on the validation set; ties go to higher recall, then higher
threshold; predict bankrupt when probability >= threshold.

**Undefined metrics**: precision with no predicted positives, and recall with
no actual positives, are reported as undefined, not as 0.

### Baseline: logistic regression

1. Fill blanks with the training median.
2. Cap each ratio at the training 1st and 99th percentiles.
3. Standardise with the training mean and standard deviation.
4. Fit logistic regression with an intercept by Newton's method, minimising
   unweighted log loss with no regularisation.


To change the inputs, edit the `FEATURES` line near the top of the script.
