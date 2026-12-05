"""
Bankruptcy logistic regression -- the whole project in one file.

Run:   python bankruptcy_simple.py
Needs: a folder "data" next to this file with train_raw.csv, val_raw.csv, test_raw.csv
Makes: output/pipeline.json   the saved model (preprocessing + coefficients + threshold)
       output/report.json     diagnostics, metrics, data hashes, environment
"""
import hashlib, json, os, platform, sys
from importlib import metadata

import numpy as np
import pandas as pd

# ---------------------------------------------------------------- settings
DATA = "data"
OUT = "output"
FEATURES = ["Attr35", "Attr38", "Attr48", "Attr13", "Attr55", "Attr41", "Attr58", "Attr15",
            "Attr33", "Attr26", "Attr39", "Attr31", "Attr1", "Attr57", "Attr32", "Attr44",
            "Attr54", "Attr46", "Attr50", "Attr5", "Attr64", "Attr45", "Attr9", "Attr36",
            "Attr34", "Attr25", "Attr6", "Attr20", "Attr47", "Attr3", "Attr59", "Attr21",
            "Attr29", "Attr27", "Attr2", "Attr60", "Attr37", "Attr12", "Attr24", "Attr42"]   # profitability, debt burden, liquidity, retained earnings
TARGET = "class"                                   # 1 = bankrupt
CAP = (1, 99)                                      # cap inputs at these training percentiles

# Threshold rule, fixed before looking at validation data:
# choose the threshold that maximises F1 on the validation set
# (ties: higher recall, then higher threshold); predict 1 when probability >= threshold.
THRESHOLD_RULE = "max F1 on validation; ties -> higher recall, then higher threshold"


# ---------------------------------------------------------------- 1. preprocessing
def fit_preprocessing(train):
    """Learn medians, caps, means and stds from the training data only."""
    X = train[FEATURES]
    medians = X.median()
    lower, upper = X.quantile(CAP[0] / 100), X.quantile(CAP[1] / 100)
    clean = X.fillna(medians).clip(lower, upper, axis=1)
    return {"medians": medians.tolist(), "lower": lower.tolist(), "upper": upper.tolist(),
            "means": clean.mean().tolist(), "stds": clean.std(ddof=0).tolist()}


def preprocess(df, prep):
    """Fill blanks with the median, cap extremes, then standardise."""
    X = df[FEATURES].apply(pd.to_numeric, errors="coerce").replace([np.inf, -np.inf], np.nan)
    X = X.to_numpy(float)
    filled = np.where(np.isnan(X), prep["medians"], X)
    capped = np.clip(filled, prep["lower"], prep["upper"])
    Z = (capped - prep["means"]) / prep["stds"]
    return Z, np.isnan(X), filled != capped


# ---------------------------------------------------------------- 2. logistic regression
def sigmoid(s):
    return np.where(s >= 0, 1 / (1 + np.exp(-np.abs(s))), np.exp(-np.abs(s)) / (1 + np.exp(-np.abs(s))))


def log_loss(score, y):
    """Mean of -[y ln p + (1-y) ln(1-p)], written in terms of the score so it never overflows."""
    return np.mean(np.logaddexp(0, score) - y * score)


def train(Z, y, max_iter=200, tol=1e-12):
    """Unweighted, unregularised logistic regression by Newton's method. beta[0] is the intercept."""
    A = np.column_stack([np.ones(len(y)), Z])
    beta = np.zeros(A.shape[1])
    beta[0] = np.log(y.mean() / (1 - y.mean()))
    for iteration in range(1, max_iter + 1):
        p = sigmoid(A @ beta)
        gradient = A.T @ (p - y) / len(y)
        if np.abs(gradient).max() <= tol:
            return beta, True, iteration
        hessian = (A * (p * (1 - p))[:, None]).T @ A / len(y)
        step = np.linalg.solve(hessian, gradient)          # fails loudly if singular
        size = 1.0
        while log_loss(A @ (beta - size * step), y) > log_loss(A @ beta, y) and size > 1e-12:
            size /= 2                                      # step halving
        beta = beta - size * step
    return beta, False, max_iter


# ---------------------------------------------------------------- 3. metrics and threshold
def metrics(y, prob, score, threshold):
    """Confusion matrix, precision, recall, F1, log loss. Undefined values are None."""
    pred = prob >= threshold
    tp, fp = int((pred & (y == 1)).sum()), int((pred & (y == 0)).sum())
    fn, tn = int((~pred & (y == 1)).sum()), int((~pred & (y == 0)).sum())
    precision = tp / (tp + fp) if tp + fp > 0 else None    # undefined: nothing predicted positive
    recall = tp / (tp + fn) if tp + fn > 0 else None       # undefined: no actual positives
    if precision is None or recall is None:
        f1 = None
    else:
        f1 = 2 * precision * recall / (precision + recall) if precision + recall > 0 else 0.0
    return {"confusion_matrix": {"tn": tn, "fp": fp, "fn": fn, "tp": tp},
            "precision": precision, "recall": recall, "f1": f1,
            "log_loss": float(log_loss(score, y)) if len(y) else None}


def choose_threshold(y, prob):
    """Try every distinct validation probability; keep the best F1."""
    best_key, best_t = (-1.0, -1.0), None
    for t in np.unique(prob):                              # ascending, so ties keep the higher one
        pred = prob >= t
        tp = (pred & (y == 1)).sum()
        recall = tp / (y == 1).sum()
        f1 = 2 * tp / (pred.sum() + (y == 1).sum())
        if (f1, recall) >= best_key:
            best_key, best_t = (f1, recall), float(t)
    return best_t


# ---------------------------------------------------------------- 4. prediction
def predict(pipeline, df):
    """Probability, class, linear score, each input's contribution, and warnings for every row."""
    prep, beta = pipeline["preprocessing"], pipeline["coefficients"]
    Z, was_missing, was_capped = preprocess(df, prep)
    contributions = Z * beta[1:]                           # coefficient x standardised value
    score = beta[0] + contributions.sum(axis=1)
    out = pd.DataFrame({"probability": sigmoid(score)}, index=df.index)
    out["predicted_class"] = (out["probability"] >= pipeline["threshold"]).astype(int)
    out["linear_score"] = score
    out["contrib_intercept"] = beta[0]
    for j, name in enumerate(FEATURES):
        out["contrib_" + name] = contributions[:, j]
    out["warnings"] = [
        "; ".join([f"{FEATURES[j]} missing, median used" for j in np.flatnonzero(was_missing[i])] +
                  [f"{FEATURES[j]} outside training caps, capped" for j in np.flatnonzero(was_capped[i])])
        for i in range(len(df))]
    return out


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


# ================================================================ run everything
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    files = {name: os.path.join(DATA, name + "_raw.csv") for name in ["train", "val", "test"]}
    train_df, val_df = pd.read_csv(files["train"]), pd.read_csv(files["val"])
    y_train, y_val = train_df[TARGET].to_numpy(), val_df[TARGET].to_numpy()

    # --- fit on training data
    prep = fit_preprocessing(train_df)
    Z, _, _ = preprocess(train_df, prep)
    beta, converged, iterations = train(Z, y_train)

    # --- training-only diagnostics
    design = np.column_stack([np.ones(len(Z)), Z])
    singular = np.linalg.svd(design, compute_uv=False)
    diagnostics = {
        "converged": converged, "iterations": iterations,
        "training_log_loss": float(log_loss(design @ beta, y_train)),
        "rank": int(np.linalg.matrix_rank(design)), "columns": design.shape[1],
        "condition_number": float(singular[0] / singular[-1]),
        "vif": dict(zip(FEATURES, np.diag(np.linalg.inv(np.corrcoef(Z, rowvar=False))).tolist())),
    }
    print("Converged:", converged, "in", iterations, "iterations")
    print("Rank", diagnostics["rank"], "of", diagnostics["columns"],
          "| condition number %.2f" % diagnostics["condition_number"],
          "| max VIF %.2f" % max(diagnostics["vif"].values()))
    if not converged or diagnostics["rank"] < design.shape[1]:
        sys.exit("STOPPED: not converged or rank deficient. Nothing was dropped or regularised.")
    print("Coefficients:", dict(zip(["intercept"] + FEATURES, np.round(beta, 6))))

    # --- choose the threshold on validation data, then freeze
    pipeline = {"features": FEATURES, "preprocessing": prep, "coefficients": beta.tolist(), "threshold": 0.5}
    pipeline["threshold"] = choose_threshold(y_val, predict(pipeline, val_df)["probability"].to_numpy())
    pipeline["threshold_rule"] = THRESHOLD_RULE
    val_out = predict(pipeline, val_df)
    val_metrics = metrics(y_val, val_out["probability"].to_numpy(), val_out["linear_score"].to_numpy(),
                          pipeline["threshold"])
    print("\nThreshold (from validation): %.6f" % pipeline["threshold"])

    # --- save the frozen pipeline with metadata
    pipeline["metadata"] = {
        "model": "binary logistic regression, unweighted log loss, no regularisation",
        "preprocessing_order": "median imputation -> cap at training percentiles %s -> standardise" % (CAP,),
        "data_sha256": {name: sha256(path) for name, path in files.items()},
        "rows": {"train": len(train_df), "val": len(val_df)},
        "environment": {"python": sys.version, "platform": platform.platform(),
                        "packages": {d.metadata["Name"]: d.version for d in metadata.distributions()}},
    }
    json.dump(pipeline, open(os.path.join(OUT, "pipeline.json"), "w"), indent=2)

    # --- evaluate once on the test data, using the saved file
    loaded = json.load(open(os.path.join(OUT, "pipeline.json")))
    test_df = pd.read_csv(files["test"])
    y_test = test_df[TARGET].to_numpy()
    test_out = predict(loaded, test_df)
    test_metrics = metrics(y_test, test_out["probability"].to_numpy(), test_out["linear_score"].to_numpy(),
                           loaded["threshold"])
    cm = test_metrics["confusion_matrix"]
    print("\nTEST RESULTS")
    print("              pred 0   pred 1")
    print("  actual 0  %8d %8d" % (cm["tn"], cm["fp"]))
    print("  actual 1  %8d %8d" % (cm["fn"], cm["tp"]))
    for name in ["precision", "recall", "f1", "log_loss"]:
        value = test_metrics[name]
        print("  %-10s" % name, "undefined" if value is None else "%.6f" % value)

    # --- checks: saved file gives the same predictions; contributions add up to the score
    same = predict(pipeline, val_df).equals(predict(loaded, val_df))
    parts = val_out.filter(like="contrib_").sum(axis=1)
    adds_up = bool(np.allclose(parts, val_out["linear_score"], rtol=0, atol=1e-12))
    is_prob = bool(np.allclose(1 / (1 + np.exp(-val_out["linear_score"])), val_out["probability"], atol=1e-12))
    print("\nSaved and loaded predictions identical:", same)
    print("Contributions add up to the linear score:", adds_up)
    print("Probability equals logistic(score):", is_prob)

    json.dump({"diagnostics": diagnostics, "threshold": loaded["threshold"],
               "validation_metrics": val_metrics, "test_metrics": test_metrics,
               "checks": {"saved_loaded_identical": same, "contributions_add_up": adds_up,
                          "probability_is_logistic_of_score": is_prob}},
              open(os.path.join(OUT, "report.json"), "w"), indent=2)
    if not (same and adds_up and is_prob):
        sys.exit("A CHECK FAILED")
    print("\nSaved", os.path.join(OUT, "pipeline.json"), "and", os.path.join(OUT, "report.json"))
