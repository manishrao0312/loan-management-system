from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    model_path: str = "/app/model_artifacts/model.pkl"
    scaler_path: str = "/app/model_artifacts/scaler.pkl"
    train_data_path: str = "/app/data/application_train.csv"

    class Config:
        env_prefix = ""
        extra = "ignore"


settings = Settings()
