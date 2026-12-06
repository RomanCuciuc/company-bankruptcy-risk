import hashlib, json, os, platform, sys

import numpy as np
import pandas as pd
import xgboost as xgb

DATA = "data"
OUT = "output_tree"
FEATURES = ["Attr%d" % i for i in range(1, 65)]     # all 64 financial ratios
TARGET = "class"                                     # 1 = bankrupt
PARAMS = {"objective": "binary:logistic", "eval_metric": "logloss",
          "eta": 0.05, "max_depth": 6, "tree_method": "exact", "seed": 0}
MAX_TREES = 3000
PATIENCE = 100      # stop when validation log loss has not improved for this many trees
# Threshold rule (fixed in advance): the value that maximises F1 on validation data;


def load(name):
    # Read one split. Returns the table, the ratios as numbers, and the labels.
    df = pd.read_csv(os.path.join(DATA, name + "_raw.csv"))
    return df, to_matrix(df), df[TARGET].to_numpy()


def to_matrix(df):
    # The ratios as numbers; unreadable or infinite values count as missing.
    X = df[FEATURES].apply(pd.to_numeric, errors="coerce")
    return X.replace([np.inf, -np.inf], np.nan).to_numpy(float)


def choose_threshold(y, prob):
    # Try every validation probability as the threshold; keep the best F1.
    best_f1, best_t = -1.0, None
    for t in np.unique(prob):
        pred = prob >= t
        f1 = 2 * (pred & (y == 1)).sum() / (pred.sum() + (y == 1).sum())
        if f1 >= best_f1:
            best_f1, best_t = f1, float(t)
    return best_t


def metrics(y, prob, threshold):
    # Confusion matrix, precision, recall, F1, log loss. Undefined values are None.
    pred = prob >= threshold

    tp, fp = int((pred & (y == 1)).sum()), int((pred & (y == 0)).sum())
    fn, tn = int((~pred & (y == 1)).sum()), int((~pred & (y == 0)).sum())

    precision = tp / (tp + fp) if tp + fp else None      # undefined: nothing flagged
    recall = tp / (tp + fn) if tp + fn else None         # undefined: no real bankruptcies
    f1 = None if precision is None or recall is None else 2 * tp / (2 * tp + fp + fn)

    p = np.clip(prob, 1e-15, 1 - 1e-15)

    log_loss = float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))) if len(y) else None
    return {"tn": tn, "fp": fp, "fn": fn, "tp": tp,
            "precision": precision, "recall": recall, "f1": f1, "log_loss": log_loss}


def show(title, m):
    print("\n" + title)
    print("              pred 0   pred 1")
    print("  actual 0  %8d %8d" % (m["tn"], m["fp"]))
    print("  actual 1  %8d %8d" % (m["fn"], m["tp"]))

    for name in ["precision", "recall", "f1", "log_loss"]:
        print("  %-10s" % name, "undefined" if m[name] is None else "%.6f" % m[name])


def predict(model, pipeline, df):
    # Probability, class, score, each ratio's contribution to the score, and warnings.
    X = to_matrix(df)

    contrib = model.predict(xgb.DMatrix(X, feature_names=FEATURES), pred_contribs=True)
    out = pd.DataFrame(contrib, index=df.index, columns=["contrib_" + f for f in FEATURES] + ["contrib_baseline"])

    out.insert(0, "score", contrib.sum(axis=1).astype(float))        # score = sum of all contributions
    out.insert(0, "probability", 1 / (1 + np.exp(-out["score"])))
    out.insert(1, "predicted_class", (out["probability"] >= pipeline["threshold"]).astype(int))

    missing = np.isnan(X).sum(axis=1)

    outside = ((X < pipeline["train_min"]) | (X > pipeline["train_max"])).sum(axis=1)
    out["warnings"] = [(("%d ratios missing; " % a if a else "") + ("%d ratios outside training range" % b if b else "")).strip("; ")
                       for a, b in zip(missing, outside)]
    return out


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


# ------------------------------------------------------------ run everything
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)

    train_df, X_train, y_train = load("train")
    val_df, X_val, y_val = load("val")

    # 1. Training
    d_train = xgb.DMatrix(X_train, label=y_train, feature_names=FEATURES)
    d_val = xgb.DMatrix(X_val, label=y_val, feature_names=FEATURES)

    model = xgb.train(PARAMS, d_train, MAX_TREES, evals=[(d_val, "val")],
                      early_stopping_rounds=PATIENCE, verbose_eval=False)

    n_trees = model.best_iteration + 1
    if n_trees == MAX_TREES:
        sys.exit("STOPPED: still improving at MAX_TREES; raise MAX_TREES.")
    model = model[:n_trees]                              # keep the trees up to the best point
    print("Trees kept:", n_trees)

    # Choose the threshold on validation data, then freeze and save everything.
    pipeline = {"features": FEATURES, "threshold": 0.5,
                "train_min": np.nanmin(X_train, axis=0).tolist(),
                "train_max": np.nanmax(X_train, axis=0).tolist()}
    pipeline["threshold"] = choose_threshold(y_val, predict(model, pipeline, val_df)["probability"].to_numpy())
    print("Threshold (from validation): %.6f" % pipeline["threshold"])

    model.save_model(os.path.join(OUT, "model.json"))

    pipeline.update({
        "model": "gradient-boosted decision trees (XGBoost), unweighted log loss",
        "n_trees": n_trees, "params": PARAMS, "max_trees": MAX_TREES, "patience": PATIENCE,
        "threshold_rule": "max F1 on validation; ties -> higher threshold",
        "data_sha256": {s: sha256(os.path.join(DATA, s + "_raw.csv")) for s in ["train", "val", "test"]},
        "environment": {"python": sys.version, "platform": platform.platform(), "xgboost": xgb.__version__,
                        "numpy": np.__version__, "pandas": pd.__version__},
    })

    json.dump(pipeline, open(os.path.join(OUT, "pipeline.json"), "w"), indent=2)

    # Reload the saved files and use those from here on.
    saved_model = xgb.Booster()
    saved_model.load_model(os.path.join(OUT, "model.json"))

    saved = json.load(open(os.path.join(OUT, "pipeline.json")))

    val_out = predict(saved_model, saved, val_df)
    val_metrics = metrics(y_val, val_out["probability"].to_numpy(), saved["threshold"])
    show("VALIDATION RESULTS (used to pick the stopping point and the threshold)", val_metrics)

    # Score the test data once.
    test_df, _, y_test = load("test")
    test_metrics = metrics(y_test, predict(saved_model, saved, test_df)["probability"].to_numpy(), saved["threshold"])
    show("TEST RESULTS", test_metrics)

    # Which ratios matter most
    importance = val_out[["contrib_" + f for f in FEATURES]].abs().mean().sort_values(ascending=False)
    importance.index = importance.index.str.replace("contrib_", "")

    print("\nTen most influential attributes:")
    print(importance.head(10).round(3).to_string())

    # Saved files reproduce the predictions; contributions add up to the model's output.
    same = val_out.equals(predict(model, pipeline, val_df))
    adds_up = bool(np.allclose(val_out["probability"], saved_model.predict(d_val), atol=1e-4))

    print("\nSaved and loaded predictions identical:", same)
    print("Contributions add up to the model's own probability:", adds_up)

    json.dump({"n_trees": n_trees, "threshold": saved["threshold"],
               "validation_metrics": val_metrics, "test_metrics": test_metrics,
               "mean_abs_contribution": importance.to_dict(),
               "checks": {"saved_loaded_identical": same, "contributions_add_up": adds_up}},
              open(os.path.join(OUT, "report.json"), "w"), indent=2)

    if not (same and adds_up):
        sys.exit("A CHECK FAILED")

    print("\nSaved model.json, pipeline.json and report.json in", OUT)
