from pathlib import Path
import hashlib, json, sys, platform, importlib.util
from datetime import datetime, timezone
import numpy as np
import pandas as pd
import xgboost as xgb

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "bankruptcy_model"
OUT = BASE / "output_tree_one_year"
DATA = BASE / "data_one_year"
SETTINGS = ROOT / "config/one_year_training.json"

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def save(p, value):
    p.write_text(json.dumps(value, indent=2, allow_nan=False), encoding="utf-8")

def train(output_dir, data_dir):

    OUT, DATA = output_dir, data_dir
    for p in (OUT, DATA):
        if p.exists():
            raise RuntimeError(f"Refusing to overwrite existing directory: {p}")

    settings = json.loads(SETTINGS.read_text(encoding="utf-8"))

    spec = importlib.util.spec_from_file_location("tree", BASE / "bankruptcy_tree.py")
    tree = importlib.util.module_from_spec(spec)

    spec.loader.exec_module(tree)

    features = tree.FEATURES
    frames, manifest, profiles = {}, {}, {}

    for split in ("train", "val", "test"):
        source = BASE / "data" / f"{split}_raw.csv"

        full = pd.read_csv(source)

        selected = full.loc[full["year"].eq(5)].copy()

        selected.insert(0, "source_row_id", [f"{split}:{i+1}" for i in selected.index])

        if selected.empty or set(selected["class"].unique()) != {0, 1}:
            raise ValueError(f"Invalid labels or empty split: {split}")

        X = tree.to_matrix(selected)

        if np.isnan(X).all(axis=0).any():
            raise ValueError(f"Entirely missing feature in {split}")

        profiles[split] = set(map(tuple, selected[features].astype(object).fillna("__MISSING__").to_numpy()))

        frames[split] = selected

        manifest[split] = {"source": str(source.relative_to(ROOT)),
                           "source_sha256": sha(source),
                           "rows": len(selected),
                           "positives": int(selected["class"].sum())}

    for a,b in (("train","val"),("train","test"),("val","test")):
        if profiles[a] & profiles[b]:
            raise ValueError(f"Identical 64-feature profiles cross {a}/{b}; resolve before training")

    DATA.mkdir()
    OUT.mkdir()

    for s,df in frames.items():
        f = DATA / f"{s}_raw.csv"

        df.to_csv(f, index=False)
        manifest[s]["prepared_sha256"] = sha(f)

    save(DATA / "manifest.json", {
        "filter": "year == 5 (one-year outcome)", "features": features,
        "split_policy": "Preserve original split membership; no reshuffle.",
        "source_row_id": "Original split name and one-based CSV data-row number",
        "cross_split_identical_profiles": 0, "splits": manifest,
        "limitation": "Filtered existing prepared CSVs, not freshly downloaded ARFF. Test rows previously scored in earlier experiments; this is not a new external holdout."
    })

    save(OUT / "training_settings.json", settings)
    print("DATA", json.dumps(manifest), flush=True)

    Xtrain = tree.to_matrix(frames["train"])
    dtrain = xgb.DMatrix(Xtrain, label=frames["train"]["class"], feature_names=features)
    dval = xgb.DMatrix(tree.to_matrix(frames["val"]), label=frames["val"]["class"], feature_names=features)
    params = dict(settings["params"], nthread=4)

    # Fresh model: no xgb_model argument, no reuse of previously fitted trees.
    model = xgb.train(params, dtrain,
                      num_boost_round=settings["max_trees"],
                      evals=[(dval, "validation")], early_stopping_rounds=settings["patience"],
                      verbose_eval=100)

    model = model[:model.best_iteration+1]

    pipeline = {"features": features, "horizon_years": 1, "source_year": 5,
                "threshold": .5, "train_min": np.nanmin(Xtrain,axis=0).tolist(),
                "train_max": np.nanmax(Xtrain,axis=0).tolist(),
                "model": "XGBoost trained from scratch on year=5",
                "n_trees": model.num_boosted_rounds(), "params": params,
                "max_trees": settings["max_trees"], "patience": settings["patience"],
                "threshold_rule": settings["threshold_rule"],
                "data_sha256": {s:manifest[s]["prepared_sha256"] for s in frames},
                "environment": {"python":sys.version,"platform":platform.platform(),
                                "xgboost":xgb.__version__,"numpy":np.__version__,"pandas":pd.__version__},
                "created_utc":datetime.now(timezone.utc).isoformat()}

    val_initial = tree.predict(model, pipeline, frames["val"])
    pipeline["threshold"] = tree.choose_threshold(frames["val"]["class"].to_numpy(), val_initial.probability.to_numpy())

    model.save_model(OUT / "model.json")

    pipeline["model_sha256"] = sha(OUT / "model.json")
    save(OUT / "pipeline.json", pipeline)

    loaded = xgb.Booster()
    loaded.load_model(OUT / "model.json")
    loaded.set_param({"nthread":4})

    results = {}

    for s in ("val","test"):
        out = tree.predict(loaded, pipeline, frames[s])
        prob = out.probability.to_numpy()
        direct = loaded.predict(xgb.DMatrix(tree.to_matrix(frames[s]),feature_names=features))

        assert np.isfinite(prob).all() and ((prob>=0)&(prob<=1)).all()
        assert np.allclose(prob, direct, atol=1e-5)

        y = frames[s]["class"].to_numpy()

        met = tree.metrics(y,prob,pipeline["threshold"])
        met["brier_score"] = float(np.mean((prob-y)**2))

        results["validation_metrics" if s=="val" else "test_metrics"] = met

        export = out.copy()
        export.insert(0,"source_row_id",frames[s]["source_row_id"].to_numpy())
        export.insert(1,"observed_bankruptcy", y)

        export.to_csv(OUT / f"{s}_predictions.csv",index=False)

    before = tree.predict(model,pipeline,frames["val"])
    after = tree.predict(loaded,pipeline,frames["val"])

    assert np.allclose(before.probability,after.probability, atol=1e-12)

    ytest = frames["test"]["class"].to_numpy()
    base = float(frames["train"]["class"].mean())
    results.update({"horizon_years":1,"n_trees":pipeline["n_trees"],"threshold":pipeline["threshold"],
                    "rows":{s:len(d) for s,d in frames.items()},
                    "constant_baseline_test":{"probability":base,
                      "brier_score":float(np.mean((ytest-base)**2)),
                      "log_loss":float(-np.mean(ytest*np.log(base)+(1-ytest)*np.log(1-base)))},
                    "checks":{"saved_loaded_match":True,"contributions_match_probability":True},
                    "evaluation_note":"No test-based tuning in this run; these test rows were already scored in earlier mixed-horizon experiments."})


    save(OUT / "report.json",results)
    print(json.dumps(results,indent=2),flush=True)


def publish(staged_model, staged_data, history):
    archived_model = archived_data = installed_model = installed_data = False
    try:
        if OUT.exists():
            OUT.rename(history)
            archived_model = True
        else:
            history.mkdir()
        if DATA.exists():
            DATA.rename(history / "data_one_year")
            archived_data = True

        staged_model.rename(OUT)
        installed_model = True
        staged_data.rename(DATA)
        installed_data = True
    except BaseException:
        if installed_data:
            DATA.rename(staged_data)
        if installed_model:
            OUT.rename(staged_model)
        if archived_data:
            (history / "data_one_year").rename(DATA)
        if archived_model:
            history.rename(OUT)
        elif history.exists():
            history.rmdir()
        raise


def main(argv=None):
    import argparse
    import os
    import tempfile

    parser = argparse.ArgumentParser(description="Train, validate and activate a new one-year model.")
    parser.add_argument("--report", action="store_true", help="Generate company CSV/PDF after successful training.")

    args = parser.parse_args(argv)

    history_root = BASE / "model_history"
    dev = ROOT / ".dev_artifacts"

    for path in (BASE, OUT, DATA, history_root, dev):
        if path.is_symlink() or not path.resolve().is_relative_to(ROOT.resolve()):
            raise ValueError(f"Unsafe training path: {path}")

    dev.mkdir(exist_ok=True)
    lock = dev / "training.lock"

    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        raise RuntimeError("Training is already running. If a previous run was interrupted, remove .dev_artifacts/training.lock only after confirming it has stopped.") from None
    try:
        with os.fdopen(fd, "w") as handle:
            handle.write(str(os.getpid()))

        # Existing active artifacts remain available throughout fitting and validation.
        with tempfile.TemporaryDirectory(prefix="training-", dir=dev) as folder:
            staging = Path(folder)
            staged_model, staged_data = staging / "model", staging / "data"
            print("Training a new model. The current model is preserved until validation passes.", flush=True)

            train(staged_model, staged_data)

            if str(ROOT) not in sys.path:
                sys.path.insert(0, str(ROOT))

            from bankruptcy_model.inference import load_pipeline

            load_pipeline(staged_model)

            history_root.mkdir(exist_ok=True)
            #name
            version = datetime.now(timezone.utc).strftime("%Y-%m-%d_%H-%M-%S_%f_UTC")

            history = history_root / version
            publish(staged_model, staged_data, history)

            print(f"Active model: {OUT}", flush=True)
            print(f"Previous model and prepared data: {history}", flush=True)

        if args.report:
            from bankruptcy_model.cli import main as run_app

            result = run_app(["report"])
            if result:
                print("The new model is active, but report generation failed. Fix the input and run run_report.bat again.", file=sys.stderr)
            return result
        return 0
    finally:
        lock.unlink()


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Training failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
