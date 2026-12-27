"""Compare two digit classifiers under a controlled image alignment change."""
import argparse
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.datasets import load_digits
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent


def split(y):
    train, hold = train_test_split(np.arange(len(y)), test_size=.4, random_state=42, stratify=y)
    val, test = train_test_split(hold, test_size=.5, random_state=43, stratify=y[hold])
    return train, val, test


def shift_right(images):
    shifted = np.zeros_like(images)
    shifted[:, :, 1:] = images[:, :, :-1]
    return shifted


def threshold_for_budget(confidence, review_fraction):
    """Accept ties so at most floor(n * fraction) validation examples go to review."""
    if not 0 <= review_fraction < 1 or len(confidence) == 0:
        raise ValueError("Require scores and a budget in [0, 1)")
    return float(np.sort(confidence)[int(len(confidence) * review_fraction)])


def predict(model, images):
    scores = model.predict_proba(images.reshape(len(images), -1))
    return model.classes_[scores.argmax(axis=1)], scores.max(axis=1)


def run(out, budget=.15):
    images, y = load_digits(return_X_y=True)
    images = images.reshape(-1, 8, 8)
    train, val, test = split(y)
    models = {
        "Logistic": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1500)),
        "Forest": RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=1)
    }
    rows = []
    for name, model in models.items():
        model.fit(images[train].reshape(len(train), -1), y[train])
        _, scores = predict(model, images[val])
        cutoff = threshold_for_budget(scores, budget)
        for batch, x in [("clean", images[test]), ("shifted", shift_right(images[test]))]:
            labels, confidence = predict(model, x)
            rows.append(pd.DataFrame(dict(model=name, batch=batch, sample=test, truth=y[test],
                                          prediction=labels, confidence=confidence, cutoff=cutoff,
                                          review=(confidence < cutoff).astype(int))))
    frame = pd.concat(rows, ignore_index=True)
    out.mkdir(exist_ok=True, parents=True)
    db = sqlite3.connect(out / "audit.sqlite")
    try:
        frame.to_sql("predictions", db, if_exists="replace", index=False)
        db.execute("CREATE UNIQUE INDEX row_id ON predictions(model,batch,sample)")
        db.commit()
        report = pd.read_sql_query((ROOT / "audit.sql").read_text(), db)
    finally:
        db.close()
    frame.to_csv(out / "predictions.csv", index=False, float_format="%.17g")
    report.to_csv(out / "summary.csv", index=False)
    print("Train / validation / test:", len(train), len(val), len(test))
    print(report.to_string(index=False))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--budget", type=float, default=.15)
    parser.add_argument("--out", type=Path, default=ROOT / "output")
    args = parser.parse_args()
    run(args.out, args.budget)
