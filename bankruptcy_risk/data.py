"""Dataset acquisition, checks, and reproducible splits.

Owner: Abhilash Rao Taniparthi (stage 1). Do not fit imputation or scaling here.
"""

from pathlib import Path


def download_dataset(destination: Path, config_path: Path) -> Path:
    """TODO: download UCI, verify/archive provenance, extract only 5year.arff.

    Return the raw ARFF path. Record the source URL and SHA-256.
    Safely validate archive paths before extracting.
    """
    raise NotImplementedError("Abhilash: implement dataset download.")


def validate_dataset(raw_path: Path, config_path: Path) -> dict:
    """TODO: inspect columns, labels, missingness, finite values, and duplicates.

    Preserve legitimate negative ratios and values above one.
    Return a serializable quality summary, without modifying raw data.
    """
    raise NotImplementedError("Abhilash: implement dataset validation.")


def prepare_splits(raw_path: Path, output_dir: Path, config_path: Path) -> dict[str, Path]:
    """TODO: map all features in the shared registry, preserve source row IDs, and save fixed splits.

    Return keys: train, validation, test, manifest.
    Keep identical input profiles in one partition; document label conflicts.
    Prepared CSVs contain raw financial values in source units and missing values, never globally fitted
    imputation/scaling. Write the manifest defined in docs/INTERFACES.md.
    """
    raise NotImplementedError("Abhilash: implement reproducible splits.")
