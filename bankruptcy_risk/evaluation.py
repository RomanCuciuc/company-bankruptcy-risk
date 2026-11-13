"""Validation-only threshold tuning and final evaluation.

Owner: Simon Liang (stage 2). Evaluate the pipeline fitted in the same stage.
"""

from pathlib import Path


def select_threshold(
    validation_csv: Path,
    model_dir: Path,
    threshold_path: Path,
    config_path: Path,
) -> Path:
    """TODO: choose and save a threshold using validation data only.

    Require an agreed selection criterion; TO_BE_AGREED is not executable.
    Save model identity, criterion, validation provenance, and selected value.
    Never overwrite the model's coefficients as a side effect.
    """
    raise NotImplementedError("Simon: implement threshold selection.")


def evaluate_model(
    test_csv: Path,
    model_dir: Path,
    threshold_path: Path,
    output_dir: Path,
    config_path: Path,
) -> dict:
    """TODO: report precision, recall, confusion matrix, and binary log loss.

    Freeze settings before accessing test labels. Persist metrics.json and
    confusion_matrix.png. Record support counts and undefined-metric cases.
    Do not tune the model or threshold using these results.
    """
    raise NotImplementedError("Simon: implement final evaluation.")
