import joblib
from pathlib import Path
from .config import settings


def load_model_and_scaler():
    model_path = Path(settings.model_path)
    scaler_path = Path(settings.scaler_path)
    if not model_path.exists() or not scaler_path.exists():
        raise RuntimeError("Model or scaler not found. Run training first.")
    model = joblib.load(model_path)
    scaler = joblib.load(scaler_path)
    return model, scaler
