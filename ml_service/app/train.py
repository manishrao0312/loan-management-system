import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import roc_auc_score
import joblib

from .config import settings


def main():
    data_path = Path(settings.train_data_path)
    if not data_path.exists():
        raise FileNotFoundError(f"Cannot find training data at {data_path}")

    df = pd.read_csv(data_path)

    # Home Credit columns used (some examples):
    # 'TARGET' (0-good,1-bad), 'DAYS_BIRTH', 'AMT_INCOME_TOTAL',
    # 'AMT_CREDIT', 'AMT_ANNUITY', 'CNT_FAM_MEMBERS', 'DAYS_EMPLOYED', etc.

    # Filter obvious NaNs
    df = df[
    [
        "TARGET",
        "DAYS_BIRTH",
        "AMT_INCOME_TOTAL",
        "AMT_CREDIT",
        "AMT_ANNUITY",
        "CNT_FAM_MEMBERS",
        "DAYS_EMPLOYED",
        "DAYS_ID_PUBLISH",  # ✅ corrected column
    ]
].dropna()


    # Convert to something similar to our backend features
    # Age in years
    df["age"] = (-df["DAYS_BIRTH"] / 365.25).astype(int)

    # Income
    df["monthly_income"] = df["AMT_INCOME_TOTAL"] / 12.0

    # Requested loan ~ credit amount
    df["requested_loan_amount"] = df["AMT_CREDIT"]

    # Existing EMI ~ annuity (rough estimation)
    df["existing_emi"] = df["AMT_ANNUITY"]

    # Dependents ~ family members - 1
    df["dependents"] = np.clip(df["CNT_FAM_MEMBERS"] - 1, 0, None)

    # Residence years
    # Residence stability proxy
    df["residence_years"] = -df["DAYS_ID_PUBLISH"] / 365.25


    # Work experience years (negative days)
    df["work_experience_years"] = np.where(
        df["DAYS_EMPLOYED"] < 0,
        -df["DAYS_EMPLOYED"] / 365.25,
        0,
    )

    features = [
        "age",
        "monthly_income",
        "requested_loan_amount",
        "existing_emi",
        "dependents",
        "residence_years",
        "work_experience_years",
    ]

    X = df[features].values
    y = df["TARGET"].values  # 1 = default, 0 = non-default

    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_val_scaled = scaler.transform(X_val)

    model = GradientBoostingClassifier(random_state=42)
    model.fit(X_train_scaled, y_train)

    y_val_proba = model.predict_proba(X_val_scaled)[:, 1]  # prob default
    auc = roc_auc_score(y_val, y_val_proba)
    print(f"Validation AUC: {auc:.4f}")

    model_path = Path(settings.model_path)
    scaler_path = Path(settings.scaler_path)
    model_path.parent.mkdir(parents=True, exist_ok=True)

    joblib.dump(model, model_path)
    joblib.dump(scaler, scaler_path)
    print(f"Saved model to {model_path}")
    print(f"Saved scaler to {scaler_path}")


if __name__ == "__main__":
    main()
