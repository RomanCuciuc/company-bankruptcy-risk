"""Model construction, fitting, and persistence. Owner: Simon Liang (stage 2)."""

from pathlib import Path
from typing import Any


def build_pipeline(config_path: Path) -> Any:
    """TODO: combine preprocessing and ordinary binary logistic regression.

    Match the unweighted, unregularized loss agreed in the presentation.
    Do not silently rely on library defaults for penalties or class weights.
    """
    raise NotImplementedError("Simon: implement pipeline construction.")


def train_model(train_csv: Path, model_dir: Path, config_path: Path) -> Path:
    """TODO: fit only training rows and save the complete fitted pipeline.

    Return model_dir/pipeline.pkl. Also write metadata.json with input order,
    feature-registry hash, data provenance, settings, environment versions,
    and convergence status. Check training-only rank/collinearity diagnostics;
    report instability rather than silently dropping inputs or adding a penalty.
    Do not select the warning threshold here.
    """
    raise NotImplementedError("Simon: implement model training and saving.")


def load_model(model_dir: Path) -> Any:
    """TODO: load the project's trusted pipeline and validate its metadata.

    Never deserialize model files from an untrusted source.
    """
    raise NotImplementedError("Simon: implement model loading.")
