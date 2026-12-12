from pathlib import Path
import json,hashlib,importlib.util
import numpy as np
import pandas as pd
import xgboost as xgb

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"bankruptcy_model"

spec=importlib.util.spec_from_file_location("bankruptcy_tree",BASE/"bankruptcy_tree.py")

module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

pipeline=json.loads((BASE/"output_tree_one_year/pipeline.json").read_text())
expected=json.loads((BASE/"output_tree_one_year/report.json").read_text())["test_metrics"]
test_path=BASE/"data_one_year/test_raw.csv"

assert hashlib.sha256(test_path.read_bytes()).hexdigest()==pipeline["data_sha256"]["test"],"Test data hash mismatch"
assert pipeline["features"]==module.FEATURES,"Feature order mismatch"

model=xgb.Booster()


model.load_model(BASE/"output_tree_one_year/model.json")
model.set_param({"nthread":4})

df=pd.read_csv(test_path)
out=module.predict(model,pipeline,df)

assert len(out)==len(df) and np.isfinite(out["probability"]).all()
assert out["probability"].between(0,1).all()

direct=model.predict(xgb.DMatrix(module.to_matrix(df),feature_names=module.FEATURES))

assert np.allclose(out["probability"],direct,atol=1e-5),"Contribution/direct prediction mismatch"

actual=module.metrics(df["class"].to_numpy(),out["probability"].to_numpy(),pipeline["threshold"])

for key in ["tn","fp","fn","tp"]:
    assert actual[key]==expected[key],(key,actual[key],expected[key])
for key in ["precision","recall","f1","log_loss"]:
    assert np.isclose(actual[key],expected[key],atol=1e-6,rtol=1e-5),(key,actual[key],expected[key])
print(json.dumps({"status":"PASS","xgboost":xgb.__version__,"test_rows":len(df),"features":len(module.FEATURES),"threshold":pipeline["threshold"],"metrics":actual,"max_direct_probability_difference":float(np.max(np.abs(out["probability"]-direct)))},indent=2))
