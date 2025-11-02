from flask import Flask, render_template, request, jsonify
import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

app = Flask(__name__)

def analyze_data(df):
    report = {}
    report["rows"], report["cols"] = df.shape
    report["missing"] = df.isnull().sum().to_dict()
    report["duplicates"] = int(df.duplicated().sum())

    numeric_cols = df.select_dtypes(include=[np.number]).columns
    outlier_count = 0
    if len(numeric_cols) > 0:
        X = df[numeric_cols].dropna()
        if X.shape[0] > 0:
            Xs = StandardScaler().fit_transform(X)
            preds = IsolationForest(contamination=0.01, random_state=42).fit_predict(Xs)
            outlier_count = int((preds == -1).sum())
    report["outliers"] = outlier_count

    score = 100 - min(50, df.isnull().sum().sum()) - min(30, report["duplicates"] * 2) - min(20, outlier_count)
    report["score"] = max(0, score)

    recs = []
    if df.isnull().sum().sum() > 0:
        recs.append("Missing values detected — consider filling or dropping them.")
    if report["duplicates"] > 0:
        recs.append("Duplicate records found — consider removing them.")
    if outlier_count > 0:
        recs.append("Outliers detected — review them for possible data errors.")
    if not recs:
        recs.append("Dataset appears clean and consistent.")
    report["recs"] = recs

    return report

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/analyze", methods=["POST"])
def analyze():
    file = request.files.get("file")
    if not file:
        return jsonify({"error": "No file uploaded"}), 400
    try:
        df = pd.read_csv(file)
        report = analyze_data(df)
        def to_native(obj):
            if isinstance(obj, (np.integer, np.int64)): return int(obj)
            if isinstance(obj, (np.floating, np.float64)): return float(obj)
            if isinstance(obj, dict): return {k: to_native(v) for k, v in obj.items()}
            if isinstance(obj, list): return [to_native(i) for i in obj]
            return obj
        report = to_native(report)
        return jsonify(report)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)
