import csv
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MODEL = ROOT / "bankruptcy_model/output_tree_one_year"
DEFAULT_COMPANIES = ROOT / "data/demo/companies.csv"
DEFAULT_OUTPUT = ROOT / "reports/company_predictions.csv"

def load_pipeline(model_dir):
    import xgboost as xgb
    try:
        pipeline = json.loads((model_dir / "pipeline.json").read_text(encoding="utf-8"))
        model_path = model_dir / "model.json"
        expected = [f"Attr{i}" for i in range(1,65)]

        if pipeline.get("features") != expected:
            raise ValueError("Model must use Attr1 through Attr64 in order.")
        if pipeline.get("horizon_years") != 1:
            raise ValueError("Select the one-year model directory.")

        threshold = pipeline.get("threshold")

        if isinstance(threshold,bool) or not isinstance(threshold,(float,int)) or not 0 <= threshold <= 1:
            raise ValueError("Model threshold must be a number between 0 and 1.")

        for field in ("train_min","train_max"):
            values = pipeline.get(field,[])
            if len(values)!=64 or not all(isinstance(v,(int,float)) and math.isfinite(v) for v in values):
                raise ValueError(f"Invalid model metadata: {field}.")

        if hashlib.sha256(model_path.read_bytes()).hexdigest()!=pipeline.get("model_sha256"):
            raise ValueError("Model checksum does not match pipeline.json; use matching files.")

        model=xgb.Booster()
        model.load_model(model_path)
        model.set_param({"nthread":4})

        if model.feature_names != expected:
            raise ValueError("Saved tree feature names do not match pipeline.json.")

        return model,pipeline
    except FileNotFoundError as e:
        raise ValueError(f"Model file not found: {e.filename}") from e
    except (json.JSONDecodeError, xgb.core.XGBoostError) as e:
        raise ValueError(f"Cannot load saved model: {e}") from e

def load_companies(path, features):
    import pandas as pd
    required=["company_id","company_name",*features]
    optional=["source_row_id","observed_bankruptcy"]

    try:
        with path.open(newline="",encoding="utf-8-sig") as h:

            reader=csv.DictReader(h)
            header=reader.fieldnames or []

            if len(header)!=len(set(header)):
                raise ValueError("CSV contains duplicate column names.")

            missing=[f for f in required if f not in header]
            extra=[f for f in header if f not in required+optional]

            if missing: raise ValueError("Missing CSV columns: "+", ".join(missing))
            if extra: raise ValueError("Unknown CSV columns: "+", ".join(extra))

            rows=[]; ids=set()

            for number,row in enumerate(reader,2):
                if None in row or any(v is None for v in row.values()):
                    raise ValueError(f"CSV row {number}: wrong number of fields.")

                for f in ("company_id","company_name"):
                    row[f]=row[f].strip()
                    if not row[f]: raise ValueError(f"CSV row {number}: {f} is empty.")

                if row["company_id"] in ids: raise ValueError(f"Duplicate company_id: {row['company_id']}")
                ids.add(row["company_id"])

                for f in features:
                    raw=row[f].strip()
                    try:
                        #value = float(raw) #todo test
                        value=float(raw) if raw else float("nan")


                    except ValueError: raise ValueError(f"CSV row {number}, {f}: expected a number or blank.")

                    if raw and not math.isfinite(value):
                        raise ValueError(f"CSV row {number}, {f}: NaN/infinity is not allowed; use blank for missing.")

                    row[f]=value

                if all(math.isnan(row[f]) for f in features):
                    raise ValueError(f"CSV row {number}: all 64 indicators are missing.")

                label=row.get("observed_bankruptcy","").strip()
                if label not in ("","0","1"): raise ValueError(f"CSV row {number}: observed_bankruptcy must be 0, 1 or blank.")
                row["observed_bankruptcy"]=label
                row.setdefault("source_row_id","")
                rows.append(row)
            if not rows: raise ValueError("Company CSV contains no company records.")
            return pd.DataFrame(rows)
    except FileNotFoundError as e:
        raise ValueError(f"Company CSV not found: {path}") from e

def analyze(companies_path, model_dir):
    import numpy as np

    model,pipeline=load_pipeline(model_dir)
    companies=load_companies(companies_path,pipeline["features"])

    from . import bankruptcy_tree as tree
    results=tree.predict(model,pipeline,companies)
    if not np.isfinite(results["probability"]).all() or not results["probability"].between(0,1).all():
        raise ValueError("Model returned invalid probabilities.")
    results.insert(0,"company_id",companies["company_id"].to_numpy())
    results.insert(1,"company_name",companies["company_name"].to_numpy())
    results.insert(2,"source_row_id",companies["source_row_id"].to_numpy())
    results.insert(3,"observed_bankruptcy",companies["observed_bankruptcy"].to_numpy())
    results["threshold"]=pipeline["threshold"]
    results["horizon_years"]=1
    return companies,results,pipeline

def run_analysis(companies_path,model_dir,output,overwrite=False):
    protected=[companies_path,model_dir/"model.json",model_dir/"pipeline.json",model_dir/"report.json"]

    if output.resolve() in [p.resolve() for p in protected]:
        raise ValueError("Output must not overwrite input data or model artifacts.")

    if output.exists() and not overwrite:
        raise ValueError(f"Output already exists: {output}. Choose another --output or use --overwrite.")

    _,results,pipeline=analyze(companies_path,model_dir)
    output.parent.mkdir(parents=True,exist_ok=True)
    results.to_csv(output,index=False,encoding="utf-8")

    print(f"One-year bankruptcy risk | 64 indicators | warning threshold {pipeline['threshold']:.2%}")
    print(f"{'Company':32} {'Risk':>9}  {'Warning':8}  Observed outcome")

    for _,r in results.iterrows():
        label={"0":"No bankruptcy","1":"Bankruptcy","":"Unknown"}[r["observed_bankruptcy"]]
        name=str(r["company_name"]).replace("\n"," ").replace("\r"," ")

        print(f"{name[:32]:32} {r['probability']:>8.2%}  {('YES' if r['predicted_class'] else 'NO'):8}  {label}")
        if r["warnings"]: print("  Note: "+r["warnings"])
    print(f"Saved {len(results)} predictions to: {output}")
    print("Probabilities are model estimates, not guarantees. Observed outcomes are metadata only.")
    return 0
