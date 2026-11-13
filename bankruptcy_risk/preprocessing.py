"""Training-only preprocessing. Owner: Simon Liang (stage 2)."""

from typing import Any


def build_preprocessor() -> Any:
    """TODO: create median imputation followed by standardization.

    Return an unfitted transformer to be included in the saved model pipeline.
    Preserve all registry columns in order; do not silently drop inputs.
    Stop with a useful error if a training column is entirely missing.
    Define constant-column scaling explicitly and record it in metadata.
    Never fit preprocessing on validation, test, or demonstration profiles.
    """
    raise NotImplementedError("Simon: implement preprocessing.")
