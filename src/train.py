import sqlite3, pandas as pd, mlflow
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.metrics import average_precision_score, roc_auc_score

# 1. Load the clean data and split it 60/20/20
df = pd.read_sql("select * from clean", sqlite3.connect("/data/credit.db"))
X, y = df.drop(columns="default"), df["default"]
X_tr, X_tmp, y_tr, y_tmp = train_test_split(X, y, test_size=0.4, stratify=y, random_state=42)
X_val, X_te, y_val, y_te = train_test_split(X_tmp, y_tmp, test_size=0.5, stratify=y_tmp, random_state=42)

# 2. Three candidate models
models = {
    "logreg": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
    "forest": RandomForestClassifier(n_estimators=200, max_depth=8, random_state=42),
    "boosting": HistGradientBoostingClassifier(learning_rate=0.05, max_depth=4, random_state=42),
}

# 3. Train each one and log the results
mlflow.set_experiment("credit_default")
best = None
for name, model in models.items():
    with mlflow.start_run(run_name=name) as run:
        model.fit(X_tr, y_tr)
        p = model.predict_proba(X_val)[:, 1]
        score = average_precision_score(y_val, p)
        mlflow.log_params({"model": name, **model.get_params(deep=False)} if name != "logreg" else {"model": name, "max_iter": 1000})
        mlflow.log_metrics({"val_pr_auc": score, "val_roc_auc": roc_auc_score(y_val, p)})
        mlflow.sklearn.log_model(model, "model")
        if best is None or score > best[0]:
            best = (score, run.info.run_id, model)

# 4. Test the winner once, then register it
_, run_id, model = best
p = model.predict_proba(X_te)[:, 1]
with mlflow.start_run(run_id=run_id):
    mlflow.log_metrics({"test_pr_auc": average_precision_score(y_te, p), "test_roc_auc": roc_auc_score(y_te, p)})
version = mlflow.register_model(f"runs:/{run_id}/model", "credit_default").version
mlflow.MlflowClient().set_registered_model_alias("credit_default", "champion", version)
