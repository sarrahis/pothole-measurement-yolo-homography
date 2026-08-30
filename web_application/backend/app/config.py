from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Pothole Homography API"
    debug: bool = True
    model_path: str = "best.pt"
    uploads_dir: str = "uploads"
    outputs_dir: str = "outputs"

    a4_width_cm: float = 21.0
    a4_height_cm: float = 29.7
    a4_class: int = 0
    gt_class: int = 1
    yolo_class: int = 0

    min_confidence: float = 0.4
    max_reference_overlap: float = 0.7
    max_area_cm2: float = 5000.0

    cors_origins: list[str] = ["*"]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
