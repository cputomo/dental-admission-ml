"""Models, splits and metrics for predicting dental students' grades.

One place for the analysis steps of the original eight notebooks, shared by
scripts/evaluate.py and the report. Settings come from config/config.yaml.
"""

import warnings

import numpy as np
import pandas as pd
import yaml
from imblearn.over_sampling import SMOTE
from scipy import stats
from sklearn.calibration import CalibratedClassifierCV
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, log_loss, precision_recall_fscore_support
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

MODEL_NAMES = {
    "lr": "Logistic regression",
    "dt": "Decision tree",
    "rf": "Random forest",
    "svm": "Support vector machine",
    "majority": "Majority grade (baseline)",
}


def load_config(path="config/config.yaml"):
    with open(path) as fh:
        return yaml.safe_load(fh)


def load_students(path):
    return pd.read_csv(path, sep="\t", dtype={"student": str})


def subject_data(students, subject, features):
    """Input variables and grades of the students with complete records, in table order."""
    rows = students.dropna(subset=features + [f"grade_{subject}"])
    return rows[features].to_numpy(dtype=float), rows[f"grade_{subject}"].to_numpy(dtype=str)


def make_model(name, params, seed):
    if name == "lr":
        return LogisticRegression(**params["lr"])
    if name == "dt":
        return DecisionTreeClassifier(random_state=seed, **params["dt"])
    if name == "rf":
        return RandomForestClassifier(random_state=seed, **params["rf"])
    if name == "svm":
        return make_pipeline(StandardScaler(), SVC(**params["svm"]))
    if name == "majority":
        return DummyClassifier(strategy="prior")
    raise ValueError(f"unknown model {name}")


def metrics(y_true, y_pred, proba, classes):
    """Test-set metrics as in the paper: macro averages over the grades, and a
    precision (or recall) of 0 for a grade that is never predicted (or absent)."""
    precision, recall, f1, _ = precision_recall_fscore_support(y_true, y_pred, average="macro", zero_division=0)
    cm = confusion_matrix(y_true, y_pred)
    fp = cm.sum(axis=0) - np.diag(cm)
    tn = cm.sum() - (cm.sum(axis=0) + cm.sum(axis=1) - np.diag(cm))
    return {
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "fpr": float(np.mean(fp / (fp + tn))),
        "log_loss": log_loss(y_true, proba, labels=classes),
    }


def fit_and_score(x_train, y_train, x_test, y_test, config, subject, seed):
    """Fit every model on one training set and score it on the test set."""
    k = config["smote_k_neighbors"][subject]
    if k is None:
        x_smote, y_smote = x_train, y_train
    else:
        x_smote, y_smote = SMOTE(random_state=seed, k_neighbors=k).fit_resample(x_train, y_train)
    rows = []
    for name in config["models"]:
        model = make_model(name, config["model_params"], seed)
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            if name == "majority":  # the most common grade before oversampling
                model.fit(x_train, y_train)
            else:
                model.fit(x_smote, y_smote)
            if name == "svm":  # SVC has no probabilities: calibrate as the notebooks did
                proba = CalibratedClassifierCV(model, method="sigmoid").fit(x_smote, y_smote).predict_proba(x_test)
            else:
                proba = model.predict_proba(x_test)
        converged = not any(issubclass(w.category, ConvergenceWarning) for w in caught)
        row = {"subject": subject, "model": name, "seed": seed, "n_train": len(y_train), "n_test": len(y_test)}
        row |= metrics(y_test, model.predict(x_test), proba, model.classes_)
        row["converged"] = converged
        rows.append(row)
    return rows


def split(x, y, test_size, seed, stratify):
    return train_test_split(x, y, test_size=test_size, random_state=seed, stratify=y if stratify else None)


def paper_protocol(students, config, subject):
    """The paper: one 60/40 split, seed 2022 for the split, SMOTE and the models."""
    p = config["paper_protocol"]
    x, y = subject_data(students, subject, config["features"])
    parts = split(x, y, p["test_size"], p["seed"], p["stratify"])
    return pd.DataFrame(fit_and_score(parts[0], parts[2], parts[1], parts[3], config, subject, p["seed"]))


def repeated_splits(students, config, subject):
    """The same models on many stratified 60/40 splits, one seed per split."""
    p = config["repeated_splits"]
    x, y = subject_data(students, subject, config["features"])
    rows = []
    for seed in range(p["first_seed"], p["first_seed"] + p["n_repeats"]):
        x_train, x_test, y_train, y_test = split(x, y, p["test_size"], seed, p["stratify"])
        rows += fit_and_score(x_train, y_train, x_test, y_test, config, subject, seed)
    return pd.DataFrame(rows)


def correlations(students, config, subject):
    """Pearson correlation between each CGPA and the subject's mark."""
    rows = students.dropna(subset=config["features"] + [f"mark_{subject}"])
    out = []
    for cgpa in ["final_cgpa", "average_cgpa"]:
        r, p = stats.pearsonr(rows[cgpa], rows[f"mark_{subject}"])
        out.append({"subject": subject, "cgpa": cgpa, "n": len(rows), "r": r, "p_value": p})
    return pd.DataFrame(out)


PROTOCOLS = {"paper": paper_protocol, "repeated": repeated_splits, "correlations": correlations}