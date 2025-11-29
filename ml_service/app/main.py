from fastapi import FastAPI, HTTPException
import numpy as np

from .schemas import AnalyzeRequest, AnalyzeResponse
from .model import load_model_and_scaler

app = FastAPI(
    title="ML Credit Scoring Service",
    description="Trained on Home Credit Default Risk dataset. Outputs pseudo-CIBIL and risk label.",
    version="1.0.0",
)

model = None
scaler = None


@app.on_event("startup")
def load_artifacts():
    global model, scaler
    model, scaler = load_model_and_scaler()


def prob_to_cibil(p_default: float) -> float:
    """
    Map default probability to fake CIBIL-like score [300, 900].
    Lower default probability => higher score.
    """
    p_default = float(np.clip(p_default, 0.0, 1.0))
    score = 300 + (1.0 - p_default) * 600.0
    return score


def prob_to_risk_label(p_default: float) -> str:
    if p_default < 0.2:
        return "LOW"
    elif p_default < 0.5:
        return "MEDIUM"
    return "HIGH"


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(req: AnalyzeRequest):
    if model is None or scaler is None:
        raise HTTPException(status_code=500, detail="Model not loaded")

    X = np.array(
        [
            [
                req.age,
                req.monthly_income,
                req.requested_loan_amount,
                req.existing_emi,
                req.dependents,
                req.residence_years,
                req.work_experience_years,
            ]
        ]
    )

    X_scaled = scaler.transform(X)
    proba_default = float(model.predict_proba(X_scaled)[0][1])

    cibil = prob_to_cibil(proba_default)
    risk_label = prob_to_risk_label(proba_default)

    return AnalyzeResponse(
        cibil_score=round(cibil, 2),
        risk_label=risk_label,
        default_probability=round(proba_default, 4),
    )
